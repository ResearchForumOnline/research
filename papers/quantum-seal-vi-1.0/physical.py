"""Physical circuit equivalence and resampling sensitivity study. Offline only."""
import math,csv,json,itertools as it
from pathlib import Path
import numpy as np
from scipy.stats import t,nct
from scipy.optimize import brentq
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector,DensityMatrix,Operator
from qiskit_aer.noise import depolarizing_error,thermal_relaxation_error
from cqasm.v3x import Analyzer
from response import score
P=494659/600000;ref=score(P)
def source(x,y,mode='graph',cz=True):
 # The y=1 outcome is inverted locally in graph mode. No additional communication.
 a,b=4,1
 lines=['version 3.0','// Quantum Seal VI offline test '+mode,'qubit[9] q','bit[9] b','X q[2]','H q[4]','H q[1]']
 if cz:lines+=['CZ q[4], q[1]']
 if mode=='V':lines+=['H q[1]']
 lines+=['barrier q']
 if x:lines+=['H q[4]']
 lines+=['Ry('+str((2*y-1)*math.pi/4)+') q[1]','barrier q','b = measure q']
 return '\n'.join(lines)+'\n'
def circ(x,y,mode,cz):
 q=QuantumCircuit(9);q.x(2);q.h(4);q.h(1)
 if cz:q.cz(4,1)
 if mode=='V':q.h(1)
 if x:q.h(4)
 q.ry((2*y-1)*math.pi/4,1)
 prob=Statevector.from_instruction(q).probabilities()
 f=np.zeros((2,2))
 for i,w in enumerate(prob):
  if w>1e-10:assert (i>>2)&1 and not (i>>6)&1
  f[(i>>4)&1,((i>>1)&1)^(y if mode=='graph' else 0)]+=w
 return f
def check():
 Path('circuits').mkdir(exist_ok=True)
 out=[]
 for cz,x,y in it.product(range(2),repeat=3):
  unc=circ(x,y,'V',cz);alt=circ(x,y,'graph',cz)
  for name in ['graph','V']:
   s=source(x,y,name,cz)
   assert not isinstance(Analyzer().analyze_string(s),list)
   Path('circuits',f'{name}-{cz}{x}{y}.cq').write_text(s,encoding='ascii',newline='\n')
  assert np.allclose(unc,alt,rtol=0,atol=1e-13)
  # Independent matrix check of equal observables including the sign frame.
  H=np.array([[1.,1.],[1.,-1.]])/math.sqrt(2);Z=np.diag([1.,-1.])
  z=(2*y-1)*math.pi/8
  Ry=np.array([[math.cos(z),-math.sin(z)],[math.sin(z),math.cos(z)]])
  assert np.allclose(H@Ry.T@Z@Ry@H,(-1)**y*Ry.T@Z@Ry,rtol=0,atol=1e-14)
  good=sum(alt[a,a^(x*y)]for a in [0,1])
  if cz:assert abs(good-(.5+2**-1.5))<1e-13
  out.append([int(cz),x,y,good,float(np.max(np.abs(unc-alt)))])
 assert abs(np.mean([z[3]for z in out[:4]])-.5)<1e-12
 return out
def sample(arm):
 A=np.empty((6,4))
 for r in csv.DictReader(open('prior.csv')):
  if r['arm']==arm:A[int(r['block']),int(r['cell'])]=int(r['wins'])/int(r['n'])
 return A
B=sample('b');ctrl=sample('c')
assert abs(B.mean()-P)<1e-14
angle=math.pi/180
def axes(a):
 a=np.array(a)*angle;return np.stack([np.cos(a),np.sin(a)],axis=-1)
VV=axes([45,-45]);assert np.allclose(VV@VV.T,np.eye(2))
sgn=np.array([[1.,1.],[1.,-1.]])
def tensor(u):return ((2*u.mean(0).reshape(2,2)-1)*sgn)@VV
def parity(T,a,b):return .5+np.sum((axes(a)@T@axes(b).T)*sgn)/8
def tilted(fit,test):
 # Fit a planar correlation tensor from four settings. Hypothetical interpolation only.
 T=tensor(fit);TT=tensor(test)
 grid=np.arange(-180,180,5);A=axes(grid)
 V=A@T@A.T;U=V[:,None,:]+V[None,:,:];W=V[:,None,:]-V[None,:,:]
 # A0 and A1 are free. B0 and B1 can each be maximized independently.
 val=U.max(2)+W.max(2)
 i,j=np.unravel_index(val.argmax(),val.shape)
 a=grid[[i,j]];b=grid[[U[i,j].argmax(),W[i,j].argmax()]]
 base=np.array([0,90]);standard=np.array([45,-45])
 train=parity(T,a,b);hold=parity(TT,a,b)
 assert abs(parity(T,base,standard)-fit.mean())<1e-12
 assert abs(train-(.5+val.max()/8))<1e-12 and train>=fit.mean()-1e-12
 # Horodecki planar optimum in this fitted, state-only model.
 return dict(a=a.tolist(),b=b.tolist(),fit=fit.mean(),fit_new=train,test=test.mean(),test_new=hold,
             continuous_fit=.5+np.linalg.norm(T)/4,grid_combinations=len(grid)**4)
def channel(x,y,old,pauli,idleT1,idleT2,cz=True):
 # An explicit two-qubit channel for the extra layer. The rest is fit later by
 # per-setting visibility, so these rates are never claimed as device calibrations.
 c=QuantumCircuit(2);c.h(0);c.h(1)
 if cz:c.cz(0,1)
 if old:c.h(1)
 rho=DensityMatrix.from_instruction(c)
 if old:
  if pauli:rho=rho.evolve(depolarizing_error(pauli,1).to_quantumchannel(),qargs=[1])
  if idleT1:rho=rho.evolve(thermal_relaxation_error(idleT1*1000,idleT2*1000,20).to_quantumchannel(),qargs=[0])
 c=QuantumCircuit(2)
 if x:c.h(0)
 c.ry((2*y-1)*math.pi/4,1)
 v=rho.evolve(c).probabilities()
 return sum(w for i,w in enumerate(v) if (i.bit_count()&1)==((x*y)^(0 if old else y)))
def forecast(pauli,t1,t2):
 # Assume a common visibility loss on the remaining gates, matched to each V cell.
 old,new=[np.array([channel(x,y,flag,pauli,t1,t2)for x,y in it.product(range(2),repeat=2)])for flag in [True,False]]
 lam=(B-.5)/(old-.5)
 assert np.all(lam<=1.000001) and np.all(lam>0)
 return .5+lam*(new-.5)
R=50000
def power(label,base,new,drift,rng,ctrl_rates=ctrl):
 # Conditional independent shots, fully paired historical block profile.
 # Positive threshold is a paired, one-sided 95% Student t lower limit.
 sh=(R,6,4)
 def draw(M,N):
  prob=M+rng.normal(0,drift,size=(R,6,1))
  return rng.binomial(N,prob).mean(2)/N
 a=draw(base,40000);b=draw(new,40000);c=draw(ctrl_rates,20000)
 d=b-a
 pos=d.mean(1)-t.ppf(.95,5)*d.std(1,ddof=1)/math.sqrt(6)>0
 above=b.mean(1)>P; ok=(score(c)<=53/64).all(1)
 n_pass=(above&pos&ok)
 return dict(model=label,drift=drift,parity=new.mean(),expected=score(new.mean()),delta_pp=100*(score(new.mean())-ref),
             paired_positive=pos.mean(),above_v=above.mean(),all_six_above_v=(b>P).all(1).mean(),
             controls_pass=ok.mean(),combined=n_pass.mean(),combined_mc_se=np.sqrt(n_pass.mean()*(1-n_pass.mean())/R))
def main():
 ideal=check()
 angles={'early_to_late':tilted(B[:3],B[3:]),'late_to_early':tilted(B[3:],B[:3]),'all_descriptive':tilted(B,B)}
 print('statevectors and parser pass',angles,flush=True)
 # The conservative limit allows all observed attenuation to arise elsewhere.
 # Central and optimistic cases are design sensitivities, not estimates from a calibration.
 cases=[('unchanged',0,0,0),('idle_only',0,40,30),('small',.0005,40,30),('central_sensitivity',.002,30,25),('moderate',.004,25,20),('large',.006,20,15),('very_large',.01,20,15),('extreme',.02,20,15)]
 rng=np.random.default_rng(206681)
 rows=[]
 for tag,d,t1,t2 in cases:
  pred=forecast(d,t1,t2)
  for drift in (0,.0015):
   row=power(tag,B,pred,drift,rng)
   row.update(depolarizing=d,idle_T1_us=t1,idle_T2_us=t2)
   rows.append(row);print(tag,drift,round(row['expected']*100,6),round(row['combined'],5),flush=True)
 with open('power.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
 # Exact under a constant known per-block Gaussian variance, for planning only.
 def threshold(sd):
  def f(delta):
   sigma=np.sqrt((P*(1-P)+(P+delta)*(1-P-delta))/160000+2*sd**2)
   return nct.sf(t.ppf(.95,5),5,delta*np.sqrt(6)/sigma)-.8
  delta=brentq(f,0,.03)
  return dict(drift=sd,min_parity_gain=delta,min_pp=100*delta*14/128,nominal_parity=P+delta,extra_layer_contraction=1-(P-.5)/(P+delta-.5))
 gate=all(row['combined']>=.8 and row['delta_pp']>0 for row in rows if row['model']in ('unchanged','central_sensitivity'))
 assert not gate and max(row['paired_positive'] for row in rows if row['model']=='unchanged')<.06
 Path('physical.json').write_text(json.dumps(dict(reference=ref,parity=P,shots_if_run=2400000,studies_per_scenario=R,scenarios=len(rows),ideal=ideal,grid=angles,power_thresholds=[threshold(sd)for sd in (0,.0015)],circuit_gate=gate),indent=2)+'\n')
if __name__=='__main__':main()
