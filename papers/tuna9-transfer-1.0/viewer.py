"""Create a self-contained offline explorer from the hardware tables."""
import csv,json
from pathlib import Path
d=Path(__file__).resolve().parent
def rows(name):
    with (d/'tables'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
grid=json.loads((d/'ideal.json').read_text())
data={'blocks':rows('blocks'),'probes':rows('probes'),'rows':[r for r in rows('edges') if r['round'] in ('a','b')],
      'axis':{r['method']:r for r in rows('axis')},
      'grid':{k:grid['fixed+' if k=='fixed' else k]['grid_probabilities'] for k in ['pair','wall','direct','fixed']}}
assert len(data['rows'])==32 and len(data['axis'])==4
(d/'Tuna-9-explorer.html').write_text((d/'viewer.template').read_text(encoding='utf8').replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf8')
