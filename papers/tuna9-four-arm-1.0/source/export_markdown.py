"""Generate a plain editable Markdown reading copy of the tables, formulas and narrative."""
from pathlib import Path
import sys,runpy
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import layout as z
s=[]
def add(t):s.append(str(t))
def page(n,section,title=None):
    if n==1:
        add('# Four-arm readout on a five-degree rotation grid')
        add('An equal-shot comparison of two direction estimators on Tuna-9')
        add('**Shafaet Brady Hussain** · Independent research · 29 December 2026')
        add('Preprint 1.0 · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) · Not peer reviewed. The PDF contains the vector figures.')
    else:add('## '+title)
def label(y,t,*args,**kwargs):add('**'+t.replace('     /     ',' / ')+'**')
def text(x,y,t,*args,**kwargs):
    if isinstance(t,str) and t in ['All ten settings','Without setting 5','Nearest RMSE minus weighted RMSE']:add(t)
    if t in ['0.020612','0.000431']:s[-1]+='  '+t
def para(y,t,*args,**kwargs):add(t);return y
def table(y,cols,values,*args,**kwargs):
    allvals=[cols,['---']*len(cols)]+values
    add('\n'.join('| '+' | '.join(map(str,row))+' |' for row in allvals))
def link(x,y,t,url,*args):add(t.split('  ',1)[0]+' ['+t.split('  ',1)[1].strip()+']('+url+')')
def finish():
    (root/'Manuscript.md').write_text('\n\n'.join(s)+'\n',encoding='utf8')
def null(*args,**kwargs):pass
for k in ['page','label','text','para','table','link','finish']:setattr(z,k,globals()[k])
for k in ['dot','rule','rect','spiral']:setattr(z,k,null)
z.head=lambda y,title,*a,**k:add('### '+title)
z.caption=lambda y,t,*a,**k:add('_'+t+'_')
z.box=lambda y,h,t,*a,**k:add('> '+t)
z.equation=lambda y,eq,*a,**k:add('~~~text\n'+'\n'.join(eq)+'\n~~~')
runpy.run_path(str(root/'manuscript.py'),run_name='__main__')
