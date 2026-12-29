# Independent scientific simulation. Analytic angles only, no hardware data.
import time, json, math
import torch
assert torch.cuda.is_available()
device='cuda:0'
torch.set_default_dtype(torch.float64)
torch.manual_seed(261229)
torch.cuda.manual_seed_all(261229)
def tensor(a):
    return torch.tensor(a,dtype=torch.float64,device=device)
theta=tensor([[(7-4*i+16*(h//2)-16*(h%2))*math.pi/32 for h in range(8)] for i in range(10)])
step=math.pi/36
tick=theta/step
low=tick.floor()*step
high=low+step
nearest=tick.round()*step
angles=torch.stack((nearest,low,high,nearest),dim=1).reshape(-1,8)
# Tensor product of 8 single-qubit Ry gates applied to |00000000>.
state=torch.ones((40,1),device=device)
for a in angles.T:
    state=torch.cat((state*(a/2).cos().unsqueeze(1),state*(a/2).sin().unsqueeze(1)),dim=1)
p=state.square()
assert float((p.sum(-1)-1).abs().max())<1e-12
z=(1-2*((torch.arange(256,device=device)[:,None]>>torch.arange(8,device=device))&1)).double()
assert float((p @ z-angles.cos()).abs().max())<1e-12
cdf=p.cumsum(1).contiguous()
cdf[:,-1]=1
torch.cuda.synchronize()
start=time.perf_counter()
samples=torch.searchsorted(cdf,torch.rand(40,100000,device=device),right=True)
rows=samples+256*torch.arange(40,device=device)[:,None]
counts=torch.bincount(rows.flatten(),minlength=40*256).reshape(40,256)
assert bool((counts.sum(-1)==100000).all())
read=(counts.double()@z/100000).view(10,4,8)
torch.cuda.synchronize()
seconds=time.perf_counter()-start
truth=theta.cos()
a=(high-theta).sin()/math.sin(step)
b=(theta-low).sin()/math.sin(step)
def score(x):
    diff=x-truth
    return dict(rmse=float(diff.square().mean().sqrt()),mae=float(diff.abs().mean()),
                max_abs=float(diff.abs().max()),radius_rmse=diff.square().mean(-1).sqrt().tolist())
out=dict(kind='Private GPU simulation of a noiseless grid. No QPU data.',seed=261229,
         shots=int(counts.sum()),backend=torch.cuda.get_device_name(0),torch=str(torch.__version__),
         seconds=seconds,ideal_nearest=score(nearest.cos()),ideal_bracket=score(a*low.cos()+b*high.cos()),
         sampled_nearest=score((read[:,0]+read[:,3])/2),sampled_bracket=score(a*read[:,1]+b*read[:,2]),
         expected_nearest_rmse=float(((nearest.cos()-truth).square()+nearest.sin().square()/200000).mean().sqrt()),
         expected_bracket_rmse=float(((a.square()*low.sin().square()+b.square()*high.sin().square())/100000).mean().sqrt()))
assert out['ideal_bracket']['max_abs']<1e-12
print(json.dumps(out))
out['histograms']=counts.cpu().tolist()
with open('grid-results.json','w') as f:json.dump(out,f)
