"""Complete the state-by-edge grid without replacing the earlier tests."""
from design import *
def extend():
    orig=json.loads(Path('manifest.json').read_text())
    extra=[]
    for name,r in orig.items():
        if name[0] not in 'cde': continue
        label=dict(c='g',d='h',e='j')[name[0]]+name[1]
        states=[s[0]+('-' if s[1]=='+' else '+') for s in r['state']]
        extra.append((label,r['arms'],r['edges'],states,r['shots']))
    build(extra)
    full=json.loads(Path('manifest.json').read_text())
    for lane in range(4):
        for method in ('wall','pair','direct','peak+'):
            assert sorted(r['state'][lane] for name,r in full.items() if name[0] in 'cdeghj' and r['arms'][lane]==method)==['x+','x-','y+','y-','z+','z-']
    print("All four prepared-state grids are balanced on each edge.")
if __name__=='__main__':extend()
