"""Use the original evaluation code with a separate copy of TalkToAi Code and local weights."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda: f.read(2**20), b''):
            h.update(part)
    return h.hexdigest()


def main():
    hashes = json.loads((ROOT / 'model-hashes.json').read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tools', type=Path, help='Directory containing the two pinned tool validator files')
    parser.add_argument('--engine', type=Path, help='Run local inference with llama-server b12969')
    parser.add_argument('--weights', type=Path, help='Path to a complete listed GGUF')
    parser.add_argument('--out', type=Path, help='New directory for this run')
    args = parser.parse_args()
    if any((args.engine,args.weights,args.out)) and not all((args.engine,args.weights,args.out)):
        parser.error('Provide --engine, --weights and --out together or omit all three.')
    sealed = json.loads((ROOT / 'evaluation-inputs.json').read_bytes())
    for path in (args.tools/'agent_workflow.py', args.tools/'tool_protocol.py',
                 ROOT/'score_cases.py', ROOT/'paired_runtime.py', ROOT/'fresh-evaluation.json'):
        if file_hash(path) != sealed[path.name]:
            raise ValueError('Input changed: ' + path.name)
    sys.path.insert(0, str(args.tools.resolve()))
    from paired_runtime import load_protocol, evaluate
    from score_cases import score_step
    spec = load_protocol(ROOT/'fresh-evaluation.json')
    if args.engine:
        version = subprocess.run([str(args.engine.resolve()), '--version'], check=True, capture_output=True, text=True)
        if '12969' not in version.stdout + version.stderr:
            raise ValueError('Expected llama.cpp build 12969')
        digest = file_hash(args.weights)
        label = next((k for k,v in hashes.items() if v == digest), None)
        if not label:
            raise ValueError('Unexpected GGUF hash')
        args.out.mkdir(parents=True, exist_ok=False)
        result = evaluate(label, digest, args.engine.resolve(), args.weights.resolve(), os.environ.copy(),
                          spec, args.out, args.out)
        print(label, sum(r['passed'] for r in result['rows']), 'of 36')
        return
    for host in ('windows', 'kaggle'):
        for label, digest in hashes.items():
            report = json.loads((ROOT/f'{host}-{label}.json').read_bytes())
            if report['model_sha256'] != digest or report['protocol_sha256'] != sealed['fresh-evaluation.json']:
                raise ValueError('Run has inconsistent identity')
            passed = 0
            for case, row in zip(spec['cases'],report['rows'],strict=True):
                if case['id'] != row['id'] or not 1 <= len(row['turns']) <= len(case['steps']):
                    raise ValueError('Case count or order changed')
                matches = [score_step(case, step, turn['message'], turn['finish'])[0]
                           for step, turn in zip(case['steps'], row['turns'])]
                success = len(matches) == len(case['steps']) and all(matches)
                if success != row['passed'] or matches != [t['passed'] for t in row['turns']]:
                    raise ValueError('Failed replay for ' + case['id'])
                passed += success
            print(host,label,passed,'of 36')


if __name__ == '__main__':
    main()
