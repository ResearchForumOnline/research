"""Check the classification and all 45 maps, with no network or dependencies."""
import sys,subprocess,tempfile,shutil,json
from pathlib import Path
from verify_v14 import V,orbit
if not __debug__:raise SystemExit("Run without -O")
base=Path(__file__).resolve().parent
rows=[int(x,2) for x in ('001110001011','011100010110','011000101101','010001011011','000010110111','000101101110','001011011100','010110111000','001101110001','011011100010')]
p=int('010111000101',2)
groups=[set(orbit(4*x+1)+orbit(4*(x^p)+2)) for x in rows]
assert set(V)==set.union(*groups[:8])
with tempfile.TemporaryDirectory() as td:
    wd=Path(td)
    for f in base.glob('*.py'):shutil.copyfile(f,wd/f.name)
    for f in ('short_proof','all_subsets','v14_symmetry'):
        subprocess.run([sys.executable,'-B',f+'.py'],cwd=wd,check=True)
    def read(file):return json.loads((wd/file).read_text())
    maps=read('permutations.json')
    assert [set(int(s,2) for s in g) for g in maps['groups']]==groups
    assert maps==json.loads((base/'permutations.json').read_text())
    winners=read('all_winners.json')
    targets={frozenset(int(s,2) for s in x['words']) for x in winners}
    assert len(targets)==45 and all(e['orders']==92160 for e in winners)
    for rec in maps['images']:
        seq=rec['image']
        assert sorted(seq)==list(range(14)) and rec['num_maps']==8
        result=frozenset(sum(((w>>i)&1)<<seq[i] for i in range(14)) for w in V)
        remaining=[g for i,g in enumerate(groups,1) if i not in rec['omitted_groups']]
        assert len(remaining)==8 and result==set.union(*remaining)
        targets.remove(result)
    assert not targets
print('PASS: all sets, orders and orbit certificates checked.')
