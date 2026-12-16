"""Exploratory value extraction, added after seeing responses. No change to audit.py.

This script estimates how much the reported contrast depends on answer format.
It checks values only. It neither proves that an explanation is sound nor tries
to interpret unrestricted prose. Use Python 3.11+ with assertions enabled.
"""
from fractions import Fraction
from pathlib import Path
import json
import re
import sys
from audit import contrast,score
BASE=Path(__file__).resolve().parent
def clean(text):
    return text.strip().strip(' *' + chr(96)).strip().replace('−','-').removesuffix('.').strip().casefold()
def number(s):
    if len(s)>80 or not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[0-9]+)',s):
        return None
    try:
        return Fraction(s)
    except (ZeroDivisionError,ValueError):
        return None
def value(row,reference):
    if row['finish']!='stop' or row['trace_withheld']:return False
    if score(row,reference)['relaxed']:return True
    lines=[x.strip()for x in row['answer'].splitlines()if x.strip()]
    if not lines:return False
    expected=clean(reference)
    numeric=number(expected) if not re.fullmatch(r'[+-]0|0[0-9]+',expected) else None
    if numeric is None:
        # A short text answer before an explanation can be sufficient.
        # Retain signed zero and leading zeros in bit strings.
        return expected in (clean(lines[0]),clean(lines[-1]))
    # Only a bare final number, or a final right-hand side. No expression evaluation.
    ending=clean(lines[-1].rsplit('=',1)[-1])
    return number(ending)==numeric
def review(folder):
    cases=json.loads((folder/'questions.json').read_bytes())
    assert len(cases)==64 and len({c['id']for c in cases})==64
    rows={}
    for arm in ('SS','QS','SQ','QQ'):
        rows[arm]={}
        with (folder/'results'/(arm+'.jsonl')).open(encoding='utf8')as stream:
            for q,line in zip(cases,stream,strict=True):
                x=json.loads(line)
                assert (x['id'],x['arm'],x['prompt_sha256'])==(q['id'],arm,q['prompt_sha256'])
                rows[arm][q['id']]={**score(x,q['answer']),'value':value(x,q['answer'])}
    output={}
    for group in ('all','R','Q','L','G'):
        items={a:{i:v for i,v in rr.items()if group=='all'or i.startswith(group)}for a,rr in rows.items()}
        totals={}
        for arm,run in items.items():
            assert all(not val['relaxed'] or val['value'] for val in run.values())
            totals[arm]={'n':len(run),'matches':sum(val['value']for val in run.values()),
                'additional_vs_exact':sorted(i for i,val in run.items()if val['value']and not val['exact'])}
        c=contrast(items['SS'],items['QQ'],'value')
        output[group]=dict(totals=totals,native={k:c[k]for k in ('gain','loss','net')})
    return output
if __name__=='__main__':
    assert __debug__
    data=review(BASE)
    report=BASE/'value-review.json'
    if sys.argv[1:]==['--write']:
        report.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8',newline='\n')
    else:
        assert json.loads(report.read_bytes())==data
    print('Exploratory value check, added after inference. Original scores unchanged.')
    print({a:v['matches']for a,v in data['all']['totals'].items()})
