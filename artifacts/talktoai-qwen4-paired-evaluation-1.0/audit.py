"""Recompute the six published runs from recorded outputs, using only Python 3.10+."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
PROTOCOL = "494f9fa7f0477b1aa80334e33562d9a4553792fed177e146342d4b35eae29993"
GROUPS = ('reasoning', 'tools')
MODELS = ('base', 'research', 'candidate')
HOSTS = ('windows', 'kaggle')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    return json.loads((ROOT / name).read_bytes())


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), 'duplicate key')
    return out


def reject(_):
    raise ValueError('non-JSON number')


def parse(text):
    return json.loads(text, object_pairs_hook=unique, parse_constant=reject)


def equal(a, b, allow_numbers=False):
    if allow_numbers and type(a) in (int, float) and type(b) in (int, float):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(b, dict):
        return a.keys() == b.keys() and all(equal(a[k], v, allow_numbers) for k, v in b.items())
    if isinstance(b, list):
        return len(a) == len(b) and all(equal(x, y, allow_numbers) for x, y in zip(a, b))
    return a == b


def embedded(text):
    """Select one distinct JSON value from fences or lines, before seeing the key."""
    fence = chr(96) * 3
    blocks = re.findall(r'^[ \t]*' + fence + r'(?:json)?[ \t]*\n(.*?)^[ \t]*' + fence +
                        r'[ \t]*$', text, re.I | re.M | re.S)
    choices = blocks + [line.strip().strip(chr(96)) for line in text.splitlines()]
    values = set()
    for snippet in choices:
        try:
            values.add(json.dumps(parse(snippet), sort_keys=True))
        except ValueError:
            continue
    return values.pop() if len(values) == 1 else ''


def check(case, gold, turn, *, flexible=False):
    msg = turn['message']
    calls = msg['tool_calls']
    if turn['finish'] == 'length':
        return False
    try:
        if 'json' in gold:
            if calls:
                return False
            text = embedded(msg['content']) if flexible else msg['content']
            integer = type(gold['json']) is int and 'json integer' in case['messages'][-1]['content'].lower()
            return equal(parse(text), gold['json'], not integer)
        if len(calls) != 1:
            return False
        fn = calls[0]['function']
        if fn['name'] != gold['call']:
            return False
        args = parse(fn['arguments']) if isinstance(fn['arguments'], str) else fn['arguments']
        schema = next(t['function']['parameters'] for t in case['tools'] if t['function']['name'] == fn['name'])
        required = set(schema.get('required', []))
        if not required <= args.keys() <= schema['properties'].keys():
            return False
        if 'question_keywords' in gold:
            q = args['question'].casefold()
            words = set(re.findall('[a-z]+', q))
            return bool(words.intersection(gold['question_keywords']) and
                        ('?' in q or words.intersection({'what','which','provide','specify','share','give','tell'})))

        def normalized(values):
            return {k: parse(v) if k == 'requests' else v
                    for k, v in values.items() if v != '' or k in required}
        return equal(normalized(args), normalized(gold['args']))
    except (KeyError, ValueError, TypeError, StopIteration):
        return False


def audit():
    require(sha256((ROOT / 'fresh-evaluation.json').read_bytes()).hexdigest() == PROTOCOL,
            'Protocol file changed')
    for line in (ROOT / 'SHA256SUMS.txt').read_text().splitlines():
        expected, name = line.split('  ')
        require(sha256((ROOT / name).read_bytes()).hexdigest() == expected, name + ' changed')
    cases = read('fresh-evaluation.json')['cases']
    require(Counter(c['group'] for c in cases) == {'reasoning':16,'tools':20}, 'case counts')
    require(len({c['id'] for c in cases}) == 36, 'duplicate cases')
    prompts = read('question-hashes.json')
    for k, count in [('train',353),('dev',35)]:
        require(len(prompts[k]) == count, k + ' count')
        for c in cases:
            text = ' '.join(c['messages'][-1]['content'].casefold().split())
            require(sha256(text.encode()).hexdigest() not in prompts[k], 'question overlap')
    hashes, passes = read('model-hashes.json'), {}
    groups = {g: {c['id'] for c in cases if c['group'] == g} for g in GROUPS}
    print('Host      Model      Reasoning  Tools  Total  Flexible reasoning')
    for host in HOSTS:
        for model in MODELS:
            run = read(f'{host}-{model}.json')
            require(run['label'] == model and run['model_sha256'] == hashes[model], 'model mismatch')
            require(run['protocol_sha256'] == PROTOCOL and len(run['rows']) == len(cases), 'protocol mismatch')
            passed = passes[host,model] = set()
            extra = set()
            for c, row in zip(cases, run['rows']):
                name = c['id']
                require(all(row[k] == c[k] for k in ('id','group','effort')), name)
                turns, steps = row['turns'], c['steps']
                require(1 <= len(turns) <= len(steps), name)
                decisions = [check(c,g,t) for g,t in zip(steps,turns)]
                require(decisions == [t['passed'] for t in turns], 'turn mismatch ' + name)
                success = all(decisions) and len(steps) == len(turns)
                require(success == row['passed'], 'case mismatch ' + name)
                if success:
                    passed.add(name)
                elif c['group'] == 'reasoning' and check(c,steps[0],turns[0],flexible=True):
                    extra.add(name)
            r, t = [len(passed & groups[g]) for g in GROUPS]
            print(f'{host:10}{model:11}{r:2}/16     {t:2}/20  {r+t:2}/36   {r+len(extra):2}/16')
            tools = [c for c in cases if c['group'] == 'tools']
            split = Counter(('chain' if len(c['steps']) > 1 else
                             'clarify' if 'question_keywords' in c['steps'][0] else
                             'direct' if 'json' in c['steps'][0] else 'call')
                            for c in tools if c['id'] in passed)
            print('  tools by type:',dict(split))
        for ref in MODELS[:2]:
            a,b = passes[host,'candidate'], passes[host,ref]
            print(f'  v2 vs {ref}: {len(a-b)} gains, {len(b-a)} losses, {36-len(a^b)} ties')
    for m in MODELS:
        w,k = (passes[h,m] for h in HOSTS)
        print(f'{m}: both {len(w&k)}, Windows only {len(w-k)}, Kaggle only {len(k-w)}, neither {36-len(w|k)}')
        print('  verdict changes:', ', '.join(sorted(w^k)))
    for g in GROUPS:
        both = set.intersection(*(passes[h,'candidate'] for h in HOSTS))
        refs = set.union(*(passes[h,m] for h in HOSTS for m in MODELS[:2]))
        print(f'{g} passed twice by v2 and never by references:', ', '.join(sorted((both-refs)&groups[g])))
    return passes


if __name__ == '__main__':
    audit()
