"""Source for the twelve-page preprint. Build with python -I -B manuscript.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import *
results=load('scores')
hw=results['hardware']
audit=load('audit')
diag=load('phase-diagnostics')
controls=load('matched-controls')
secondary=load('secondary')
geometry=load('geometry')
sr=load('synthetic-controls')
def f(x):return f'{x:.6f}'
def bounds(x):return f'{x[0]:.6f} to {x[1]:.6f}'
def value(method,group='combined',metric='raw'):
    return controls[group][method][metric]['observed']
def raw(k):return hw['complete_blocks'][k]
def effect(group):
    d=diag['groups'][group]
    return d['nearest']['raw']-d['bracket']['raw']
assert abs(effect('all')-audit['shot_gap']['combined']['raw'][0])<1e-12
assert audit['unique_circuits']==20 and audit['first_variable_ones']==33071
page(1,'Preprint   /   29 December 2026')
text(L,104,'Four-arm readout on a','Bold',33)
text(L,144,'five-degree rotation grid','Bold',33)
text(L,175,'An equal-shot comparison of two direction estimators on Tuna-9','S',15.4,muted)
text(L,205,'Shafaet Brady Hussain','B',13.7,teal)
text(R,205,'Independent research    |    Preprint 1.0','S',11.35,muted,'r')
rule(L,222,R,222)
head(250,'Abstract')
para(273,'On a discrete rotation grid, interpolation can remove angular bias at the cost of increased sampling variance. We compared nearest-angle rounding with sine-weighted interpolation on Quantum Inspire’s Tuna-9. Forty jobs yielded 4,000,000 physical shots, with 200,000 per estimator at each of ten settings. Across 80 components, root mean squared error (RMSE) was 0.333097 for rounding and 0.312485 for interpolation.',limit=359)
para(378,'A single component accounted for 97.96% of the net reduction in summed squared error. Its wire returned only ones in the first 15 jobs, then changed within the fourth block collected (setting 5). Omitting that block reduced the RMSE difference from 0.020612 to 0.000431. The design cannot isolate the effect of interpolation from the readout change.',limit=449)
para(467,'After inspecting the first block, we specified an exploratory reconstruction using four known quarter turns and a unit-length constraint. On the nine subsequent settings, the normalized median gave RMSEs of 0.021489 for rounding and 0.008291 for interpolation. This inference is confined to the prepared family of directions.',limit=533)
rule(L,550,R,550)
label(571,'FIGURE 1     /     CHANGE IN RAW COMPONENT ERROR')
text(L,592,'Nearest RMSE minus weighted RMSE','B',13.2)
for y,title,group,col in [(622,'All ten settings','all',teal),(651,'Without setting 5','excluding_mixed',copper)]:
    d=effect(group)
    text(L,y,title,'B',11.5,ink)
    rect(L+121,y-10,292,10,gray)
    rect(L+121,y-10,292*d/.022,10,col)
    text(R,y,f(d),'B',12.3,col,'r')
caption(676,'Both bars start at zero and share the same scale. The first row is the planned comparison. The second is an outcome-dependent sensitivity check. Setting IDs start at zero.',708)
box(720,52,'The hardware analysis excludes all simulated outcomes. Three classical simulations used four million draws each. The experiment assessed estimation error. It did not test computational speed or quantum advantage.')
page(2,'Research value   /   Interpretation','Practical value for readout experiments')
para(121,'A laboratory can use the rotation grid to predict when interpolation should reduce mean squared error under ideal sampling. The measured improvement poses a separate question. How much of it survives a change in the observed readout on a single wire?',size=11.45,lead=15.35,limit=175)
head(199,'Shot allocation and readout stability')
para(221,'For offsets of 0.625° and 1.875° from the nearest grid point, the ideal crossover occurs at 2,368 and 31 shots per job, respectively (page 8). Both are well below the 100,000 shots used here. Yet the observed raw RMSE reduction fell from 6.19% to 0.14% on omission of setting 5. Additional shots cannot resolve this confounding.',size=11.15,lead=14.7,limit=279)
head(304,'Sensitivity to the allocation of repeated circuits')
para(326,'At each setting, three jobs used an identical circuit. We assigned one of these jobs to interpolation and the other two to rounding, keeping the opposite endpoint fixed. Reassigning entire jobs preserves the joint nine-bit outcomes and gives 3¹⁰ = 59,049 equal-budget comparisons. The original allocation defines the primary estimate.',size=11.1,lead=14.6,limit=382)
label(407,'RETROSPECTIVE CHECK     /     NEAREST RMSE MINUS WEIGHTED RMSE')
alloc=load('allocation')
rows=[]
for label_,key in [('Raw, all settings','primary'),('Raw, omit setting 5','omit_transition'),('Normalized median, later nine','later'),('Same median, also omit setting 5','later_no_transition')]:
    d=alloc[key]
    assert d['minimum']>0 and d['weighted_lower']==d['count']==3**len(d['ids'])
    rows.append([label_,f"{d['count']:,}",f(d['gap']),bounds([d['minimum'],d['maximum']])])
table(418,['Comparison','Choices','Original gap','Range across choices'],rows,[173,68,83,177],fs=10.4,heights=21.0,high=[3])
caption(543,'Positive values favor weighting. These ranges cover all listed assignments of the same observations. They are neither confidence intervals nor independent replications. The change at the fixed endpoint in setting 5 cannot be removed by swapping repeats.',582)
head(609,'What the symmetry constraint contributes')
para(632,'Excluding the first block and the readout transition left eight settings. With identical median reconstruction, the RMSE was 0.020157 for rounding and 0.008353 for interpolation. The ordering persisted across all 6,561 assignments. An independent session would test whether it persists under new readout conditions.',size=11.1,lead=14.7,limit=691)
box(713,57,'Projection onto the unit circle discards amplitude information. A common angular offset preserves the relative orientation of all four arms. Detecting such an offset requires an external reference.',side=True,size=10.75)
page(3,'Design   /   Geometry','Geometric construction of the four arms')
para(120,'The 1,200 × 1,200 pixel source image contains two luminous rings, a square and a spiral texture. We estimated the radial and angular structure separately. These measurements motivated the following parameterization. Other circuit families could be consistent with the same image.',limit=171)
spiral(L+102,284,96)
label(202,'MEASURED GEOMETRY',L+227)
para(223,'The outer circle had radius 502.76 pixels and center (599.53, 599.63). The inner circle had radius 260.05 pixels and center (600.06, 600.02).',x=L+227,w=D-227,size=11.15,lead=14.55,limit=281)
para(301,'The horizontal and vertical spans of the square were 705.12 and 707.79 pixels. For a square inscribed in the outer circle, the predicted side is √2 times the radius, or 711.01 pixels.',x=L+227,w=D-227,size=11.15,lead=14.55,limit=369)
caption(403,'Figure 2. An analytic schematic. The circle ratio follows the measured radii. Dots mark the four-arm phases at ten display radii. The drawing extends the rule beyond the fitted texture region.',437)
head(464,'Estimating a radial twist')
para(485,'Using luminance weights (0.2126, 0.7152, 0.0722), we bilinearly sampled 1,440 azimuths per ring with positive y upward. Three small-offset least-squares updates fitted each circle. We averaged profiles across the square edges and localized each peak by a three-pixel weighted mean.',size=11.1,lead=14.4,limit=545)
para(550,'For integer radii 17 through 215 pixels, let zₘ(r) be the angular Fourier coefficient of order m. For each order from 1 to 6, we maximized the coherence below over 2,401 rates from -30 to 30, using either normalized inner radius u or its logarithm.',size=11.1,lead=14.4,limit=600)
equation(601,['C(k) = |Σ zₘ(r) exp(i k u)| / Σ |zₘ(r)|       slope = k / m       phase = -arg[Σ zₘ(r) exp(i k u)] / m'],size=11.7)
para(656,'The linear fourth harmonic gave C = 0.9247, slope -3.89375 and phase 0.6890 rad. The fourth logarithmic fit gave 0.8923. A onefold logarithmic fit scored 0.9819. We chose fourfold symmetry for the square and its redundancy, although it did not maximize coherence overall.',size=11.1,lead=14.4,limit=705)
box(720,53,'We set the starting phase to the square diagonal π/4 and the slope to -5π/4 (about -3.927). The dimensionless design radius ρ runs from 0 to 1. The phase offset and slope are deliberate approximations.')

page(4,'Methods   /   Design and estimators','Forty jobs at equal shot budgets')
head(125,'The rotation rule')
para(147,'Let i run from 0 to 9 and j from 0 to 3. The radius offset places every target on an odd multiple of π/32. Substituting the selected radius into the linear four-arm rule gives',limit=182)
equation(188,['ρ = (2i + 0.5) / 20        θ(i,j) = π/4 - (5π/4)ρ + jπ/2 = (7 - 4i + 16j)π/32.'])
para(244,'Increasing i by four and j by one leaves θ unchanged. The ten settings therefore sample four orientations modulo arm labels. V14 can index each logical direction using the rank (19 - 2i + 8j) mod 32 and the angle (2 rank - 31)π/32, modulo 2π. This index encodes a classical target.',size=11.3,lead=15,limit=300)
head(317,'Two measurements per arm')
para(338,'For each arm, two distinct qubits start in the zero state. We apply a Y rotation of t = θ for the Z component and t = θ - π/2 for the X component. With output bit b, the signed readout is 1 - 2b. Its ideal expectation cos(t) gives cos(θ) and sin(θ), respectively [4-6]. The circuit contains no entangling gate. Wire 7 is idle. All nine bits were recorded, with wire 0 on the right.',size=11.3,lead=15,limit=412)
para(424,'Assign logical component h = 2j + a, with a = 0 for Z and 1 for X, to element (i + h) mod 8 of the zero-indexed list (0, 1, 2, 3, 4, 5, 6, 8). This rotates the role of a physical wire across settings.',size=11.3,lead=15,limit=463)
head(487,'Rounding and interpolation')
para(508,'The rotation grid spacing is d = π/36 [4]. Let l = d floor(t/d), u = l + d and g be the nearest tick. Two jobs N0 and N1 used g. Two others L and U used l and u. Write Y for the mean signed bit in a 100,000-shot job. Both estimators use two full jobs per setting.',size=11.3,lead=15,limit=563)
equation(571,['N = (Y(N0) + Y(N1)) / 2                       B = α Y(L) + β Y(U)',
              'α = sin(u - t) / sin(d)                              β = sin(t - l) / sin(d)'])
para(648,'To derive the coefficients, express the unit vector v(t) = (cos t, sin t) in the basis v(l), v(u). The determinant is sin(d). Taking determinants against v(u) and v(l) gives α and β. Hence interpolation is exact for ideal expectations. The weights do not have to sum to one, so the raw estimate may slightly exceed the physical range. We did not clip it.',size=11.3,lead=15,limit=710)
box(723,50,'The target angle is known at design time. Computing its cosine directly is possible. This experiment measures how the executed preparations reproduce that target under a coarse grid.')
page(5,'Physical data   /   Primary endpoint','The raw hardware comparison')
para(122,'The primary endpoint is the square root of the mean squared difference from the known target over ten settings, four arms and two components. Every observed shot contributes. We kept every active wire, including those that produced a constant output.',limit=167)
equation(179,['RMSE(M) = √{ Σᵢ Σₕ [ M(i,h) - cos t(i,h) ]² / 80 }               M = N or B'],size=13)
label(244,'TABLE 1     /     ALL 4,000,000 PHYSICAL SHOTS')
table(255,['Method','RMSE','Mean abs. error','Largest abs. error','Signed mean'],
      [[title,*[f(raw(k)[v]) for v in ['rmse','mae','max_abs','mean_signed']]] for title,k in [('Nearest','nearest'),('Weighted','bracket')]],
      [96,82,106,120,97],heights=22,high=[1],fs=11.0)
para(347,'Weighting lowered RMSE by 0.020612 (6.19%). It gave a smaller absolute error in 47 of 80 components and lower RMSE in six of ten settings. The largest absolute error increased slightly. The two nearest-angle repeats differed by 0.006414 RMS across components.',limit=399)
label(419,'TABLE 2     /     PHYSICAL RESULTS IN COLLECTION ORDER')
order=[4,0,9,5,8,1,6,2,7,3]
matrix=[]
for i in order:
    d=hw['breakdown']['radius'][str(i)]
    n,b=d['nearest']['rmse'],d['bracket']['rmse']
    sat=4 if i in (4,0,9) else 3 if i==5 else 0
    matrix.append([str(i),f'{(2*i+.5)/20:.3f}',f'{(7-4*i)*180/32:.3f}°',f'{sat} of 4',f(n),f(b),f'{n-b:+.6f}'])
table(430,['ID','Radius','Arm 0','q0 all ones','Nearest','Weighted','N minus B'],matrix,
      [41,60,74,79,82,81,84],heights=20.0,warning=[3],fs=10.75,hs=9.9)
caption(669,'Positive differences favor weighting. Radius denotes the dimensionless design coordinate. The q0 column counts jobs in which all 100,000 outcomes on wire 0 were ones. Highlighting the mixed setting is retrospective.',709)
box(720,53,'The planned comparison includes setting 5. The lower weighted RMSE is an observation about this run. Its interpretation depends on what happened during the four jobs at that setting.',side=True)

page(6,'Physical data   /   Sensitivity','Sensitivity to a single readout transition')
para(121,'Wire 0 produced 100,000 ones in each of the first 15 jobs. In job 16 it produced 33,071. The transition occurred in setting 5, in which the same wire measured the X component of arm 1. No other active wire was constant in any job.',limit=166)
label(189,'FIGURE 3     /     OBSERVED FRACTION OF ONES ON WIRE 0')
shots=load('observations')['jobs']
xs=L+39;xe=R-7;dx=(xe-xs)/40
rect(xs+12*dx,209,4*dx,106,rust)
for q in [1,.5,0]:
    y=304-87*q
    rule(xs,y,xe,y)
    text(xs-7,y+3,str(q),'S',9.4,muted,'r')
for j,job in enumerate(shots):
    x=xs+(j+.5)*dx
    y=304-87*sum(v for s,v in job['hist'].items() if s[-1]=='1')/100000
    dot(x,y,2.65,copper if j in range(12,16) else teal)
for j,key in enumerate(order):
    x=xs+4*j*dx
    if j:rule(x,209,x,312,line,.5)
    text(x+2*dx,327,str(key),'B',10.5,copper if key==5 else ink,'c')
text(xs-8,327,'ID','B',9.5,muted,'r')
caption(348,'Four dots per setting in receipt order. Shading marks the only setting containing both constant and variable outputs on wire 0. These are different rotations and wire assignments, so this is not a fixed-input drift trace.',383)
head(407,'Contribution to the squared-error contrast')
para(428,'In setting 5 the target was cos(-13π/32) = 0.290285. The lower job and both nearest repeats yielded signed means of -1. The upper job yielded +0.33858. The two estimates were consequently -1.000000 and -0.498378. The weighted value remained far from the intended direction.',size=11.1,lead=14.4,limit=490)
para(493,'For this component alone, the difference in squared errors was 1.042846. Summing the same signed difference over all 80 components gives 1.064536. Their ratio, 97.96%, describes a contribution to the net squared-error difference. It is not a decomposition of RMSE.',size=11.1,lead=14.4,limit=547)
label(565,'TABLE 3     /     POST HOC GROUPS DEFINED BY WIRE 0')
rows=[]
for title,g in [('Always constant','q0_constant_all'),('Mixed','q0_constant_some'),('Never constant','q0_never_constant'),('All except mixed','excluding_mixed')]:
    rec=diag['groups'][g]
    rows.append([title,', '.join(map(str,rec['radius_ids'])),f(rec['nearest']['raw']),f(rec['bracket']['raw'])])
table(575,['Group','Setting IDs','Nearest','Weighted'],rows,[128,159,107,107],al=['l','l','r','r'],high=[3],warning=[1],heights=20.2)
caption(696,'The last row overlaps the first and third groups. Without setting 5, nine settings give a difference of 0.000431. Selection, target angle, hardware state and time are confounded.',728)
para(747,'A calibration interval was observed around the transition. Receipt times are not precise gate times. These records cannot establish a cause for the change.',size=11,lead=14.5,limit=773)
page(7,'Physical data   /   Component errors','Errors by wire and measurement axis')
para(121,'Each active wire supplied ten target components. Wire 0 accounted for 98.97% of the summed squared error for N and 99.11% for B. Its readout dominated the pooled result even though it accounted for only one eighth of the coordinates. All components remain in the calculation.',limit=175)
label(192,'TABLE 4     /     ERROR ON EACH ACTIVE WIRE')
def slices(field,order,prefix):
    data=hw['breakdown'][field]
    vals=[]
    for tag in order:
        rec=data[str(tag)]
        n,w=rec['nearest'],rec['bracket']
        vals.append([prefix+str(tag),str(n['n']),f(n['rmse']),f(w['rmse']),f(n['mae']),f(w['mae']),f(rec['nearest_repeat_rmse'])])
    return vals
span=[70,40,79,79,78,78,77]
names=['Group','n','N RMSE','B RMSE','N MAE','B MAE','Repeat']
table(205,names,slices('wire',[0,1,2,3,4,5,6,8],'Wire '),span,heights=20.35,warning=[0],fs=10.8)
caption(406,'N denotes the nearest tick and B the weighted bracket. MAE is mean absolute error. Repeat is the root mean squared discrepancy between N0 and N1. Wire 7 was idle by design. Each row contains ten coordinates.',446)
label(465,'TABLE 5     /     THE SAME DATA GROUPED BY LOGICAL AXIS OR ARM')
table(478,names,slices('axis',['Z','X'],'Axis ')+slices('arm',range(4),'Arm '),span,heights=20.35,fs=10.8)
caption(641,'The two axis rows partition the same 80 components as the four arm rows. The counts refer to components, not independent samples. Setting 5 assigned wire 0 to the X component of arm 1.',681)
head(710,'Repeatability under saturation')
para(733,'Two identical, constant readouts can agree perfectly and both be wrong. The small discrepancy between the nearest repeats cannot establish accurate preparation or stable readout across all four jobs.',size=11.2,lead=14.5,limit=772)
page(8,'Computational controls   /   Sampling','Exact expectations and finite samples')
para(121,'The ideal circuit is separable. At angle t the probabilities of a zero and a one are cos²(t/2) and sin²(t/2). Their difference is cos(t). This yields an analytic reference without random draws. Using floating-point arithmetic, the weighted identity missed its target by at most 4.0 × 10⁻¹⁵.',limit=172)
head(197,'Bias and variance under independent sampling')
para(218,'For m independent shots, the variance of a signed mean at t is sin²(t)/m. With n = 100,000 per job, independent ideal samples give the following mean squared errors for a single component.',size=11.3,lead=14.8,limit=262)
equation(270,['MSE(N) = [cos(g) - cos(t)]² + sin²(g)/(2n)',
              'MSE(B) = [α² sin²(l) + β² sin²(u)]/n.'])
para(347,'Let ε be the absolute distance from t to the nearest grid angle, in radians. Averaging over a pair of orthogonal components gives mean squared bias 1 − cos ε for N and zero for B. Each pair has the same grid offset because 90° is an integer multiple of the grid spacing.',size=11.15,lead=14.8,limit=390)
label(408,'TABLE 6     /     NUMERICAL CONTROLS FOR THE 80 COMPONENTS')
rows=[['Exact grid expectations','0',f(raw('ideal_nearest')['rmse']),'0 by identity'],
      ['Root of expected MSE','Analytic',f(audit['root_expected_mse']['nearest']),f(audit['root_expected_mse']['bracket'])]]
for title,key in [('Local CPU','cpu'),('Local RTX 3050','rtx'),('Private Kaggle Tesla T4','gpu')]:
    rows.append([title,'4,000,000',f(audit[key]['nearest']),f(audit[key]['bracket'])])
table(420,['Reference or sampler','Classical draws','Nearest','Weighted'],rows,[191,112,99,99],heights=21,high=[1])
caption(565,'The analytic row gives the square root of expected MSE. The sampled rows use separate classical histograms. The GPU runs share an algorithm and seed. No physical outcomes enter these controls.',606)
head(612,'Minimum shots per job under the ideal model')
para(634,'Write S = α² + β². The orthogonal pair averages sin² to 1/2. Thus the risks per component are 1 − cos ε + 1/(4n) for N and S/(2n) for B. For ε > 0, interpolation has lower risk precisely when',size=11.15,lead=14.4,limit=663)
equation(665,['n > (2S − 1) / [4(1 − cos ε)].'],size=12.6)
para(722,'The smallest qualifying integer is 2,368 at ε = 0.625° and 31 at ε = 1.875°. Each estimator uses two jobs of n shots. These thresholds describe the ideal model. They make no allowance for readout errors, temporal dependence or imperfect state preparation.',size=11.05,lead=14.45,limit=772)

page(9,'Exploratory analysis   /   Symmetry','Reconstruction by rotational symmetry')
para(120,'Setting 4 was the first block observed. Wire 0 returned only ones in its four jobs. At 10:38 UTC, before the other nine settings arrived, we recorded a secondary protocol for a robust estimate of direction. We report the motivating observation separately.',limit=175)
head(199,'Alignment and unit projection')
para(221,'Represent the two estimated components on arm j by a complex number. Let ι denote the imaginary unit. Align each pair back to arm 0, take the midpoint median separately on each axis and project the resulting center to the unit circle.',size=11.25,lead=14.7,limit=273)
equation(282,['z(j) = [Z(j) + ι X(j)] (−ι)ʲ             c = median Re z(j) + ι median Im z(j)',
              'v = c / |c|   when |c| > 10⁻¹², otherwise 0.      Reconstructed arm j = v ιʲ.'],size=12.9)
para(358,'For four values, the midpoint median averages the second and third after sorting. We applied the same rule to N and B. The reconstruction uses the arm index and known unit length. The prior interpolation step uses the target angle. A normalized vector can conceal loss of amplitude.',size=11.2,lead=14.7,limit=413)
label(435,'TABLE 7     /     MATCHED CONTROLS ON THE NINE LATER SETTINGS')
rows=[]
for title,k in [('Raw','raw'),('Each arm normalized','each_unit'),('Aligned mean','mean'),('Normalized mean','unit_mean'),('Aligned median','median'),('Normalized median','unit_median')]:
    x=controls['remaining']
    rows.append([title,f(x['nearest'][k]['observed']),f(x['bracket'][k]['observed']),bounds(x['bracket'][k]['shot_resample_95'])])
table(446,['Estimator','Nearest','Weighted','Weighted shot range'],rows,[155,80,87,179],fs=10.65,heights=20.3,high=[5])
caption(605,'Each row uses the same observations. The range covers the middle 95% of whole-histogram resamples. Pooling and unit projection are separate operations. Angle and timing caveats are discussed on page 10.',639)
para(657,'Setting 4 alone gave raw RMSEs 0.131314 and 0.130793, then 0.010041 and 0.000420 after normalized medians, in nearest and weighted order. Its favorable result is excluded from Table 7. The first setting did not supply a numerical correction for later blocks.',size=11.1,lead=14.5,limit=705)
box(721,53,'Interpolation lowered normalized-median RMSE in eight of the nine subsequent settings. In setting 2, RMSE increased from 0.001388 to 0.010775. For this prepared family the aggregate reduction was 61.4%.')
page(10,'Uncertainty   /   Scope of inference','Shot noise and setting sensitivity')
head(125,'Conditional resampling of joint outcomes')
para(147,'For each job, we drew 100,000 nine-bit outcomes with replacement from its empirical histogram. Resampling whole bit strings retains the observed dependence among wires. We recomputed both estimators and their paired RMSE difference in 2,500 bootstrap replicates (seed 2912033) [7].',size=11.15,lead=14.7,limit=216)
label(233,'TABLE 8     /     CONDITIONAL 95% PERCENTILE RANGES')
rows=[]
for title,k,v in [('All ten, raw','combined','raw'),('Later nine, normalized median','remaining','unit_median')]:
    delta=audit['shot_gap'][k][v]
    for name,m in [('Nearest','nearest'),('Weighted','bracket'),('Difference','gap')]:
        point=delta[0] if m=='gap' else value(m,k,v)
        ci=delta[1:] if m=='gap' else controls[k][m][v]['shot_resample_95']
        rows.append([title if m=='nearest' else '',name,f(point),bounds(ci)])
table(243,['Set and reconstruction','Quantity','Observed','Shot range'],rows,[157,88,79,177],al=['l','l','r','r'],high=[2,5],heights=20.3,fs=10.4)
para(412,'These ranges condition on the observed histograms and assume independent shots within each job. Every resample preserves a constant wire. The ranges therefore exclude uncertainty about unseen outcomes, changes in hardware state and the choice of settings.',size=11.2,lead=14.7,limit=462)
head(489,'Sensitivity to the choice of settings')
para(511,'Omitting one complete setting in turn gave raw RMSE ranges of 0.264524 to 0.350943 for N and 0.234907 to 0.329273 for B. For normalized medians on the nine later settings, the corresponding ranges were 0.020157 to 0.022787 and 0.006943 to 0.008793. These are sensitivity ranges, with no probability interpretation.',size=11.1,lead=14.6,limit=575)
para(591,'Removing each of the four orientation classes in turn from the nine later settings also preserved the direction of the normalized-median difference. N ranged from 0.019778 to 0.022869 and B from 0.006205 to 0.009562. We grouped IDs by remainder on division by four. This additional check was retrospective.',size=11.1,lead=14.6,limit=653)
head(675,'Angular error')
para(697,'For the nine later settings, mean absolute wrapped angle error after normalized median recovery was 1.574° for N and 0.512° for B. The respective maxima were 2.438° and 1.237°. We measured the absolute principal argument of the estimate times the conjugate of the target, assigning 180° to a zero vector.',size=11.1,lead=14.6,limit=769)

page(11,'Controls   /   Discussion','Limits of symmetry-based reconstruction')
head(125,'A bounded guarantee for one corrupted coordinate')
para(147,'After alignment, each coordinate has four copies. If one is arbitrary and the other three lie in an interval, the two middle readings must lie inside that interval. Their midpoint also lies inside it. With three perfect copies this recovers the ideal coordinate exactly. Two corruptions can defeat that argument.',size=11.2,lead=14.85,limit=211)
label(233,'TABLE 9     /     EXACT SYNTHETIC SATURATIONS')
rows=[]
for k in range(4):
    v=sr['exact'][str(k)]['unit_median']
    rows.append([str(k),f"{v['scenarios']:,}",f"{v['recovered']:,}",f"{v['worst']:.6f}"])
table(244,['Stuck axes','Cases','Exact recovery','Worst RMSE'],rows,[101,118,148,134],heights=20.5,warning=[2,3])
caption(366,'Each of 32 phases was tested at every choice of affected axes and every replacement by +1 or -1. The recovery threshold was RMSE below 10⁻¹². The table tests normalized medians without sampling noise.',401)
para(419,'The count at k stuck axes is 32 times the number of k-element subsets of eight axes times 2 to the power k. For two axes, 768 of 3,584 cases failed exact recovery. These counts describe constructed inputs and do not estimate physical fault rates.',size=11.2,lead=14.85,limit=472)
head(500,'A shared phase error is invisible')
para(522,'If all four arms rotate by an extra angle δ, undoing the quarter turns aligns all of them to the same wrong vector. Unit projection cannot detect the common rotation. The coordinate RMSE is √2 |sin(δ/2)|. A 7° common shift predicts about 0.08634. With independent binomial noise, the weighted normalized median gave 0.086335 across 256 synthetic repetitions at each phase.',size=11.15,lead=14.7,limit=602)
head(627,'Design of a prospective replication')
para(649,'Proctor et al. [10] study temporal instability using repeated circuits. Here the input angle and wire assignment vary with collection order. A replication should interleave fixed reference circuits, randomize job order, vary wire assignments independently of angle and repeat across sessions. The estimator and treatment of constant wires should be specified in advance.',size=11.1,lead=14.5,limit=714)
box(727,48,'These results concern classical reconstruction of prepared directions. They establish neither quantum error correction nor a speed record or computational advantage.',size=10.8)
page(12,'Reporting   /   Reproduction and sources','How to reproduce the comparison')
para(120,'All 40 planned hardware jobs returned 100,000 shots each. Receipt records span 10:33 to 12:03 UTC on 29 December 2026. The study files [9] contain the submitted design, histograms, allocation checks and analysis code. Reanalysis requires no device access.',size=11.1,lead=14.65,limit=171)
para(180,'Jobs at even setting IDs ran in order N0, L, U, N1 and odd IDs in order L, N0, N1, U. Within any setting, N0 and N1 match U at even IDs and L at odd IDs. Because all eight rotations differ by multiples of 90°, their grid offsets agree. The 40 submissions have 20 distinct circuit digests. Histograms were collected separately for every job.',size=11.1,lead=14.65,limit=245)
label(265,'OFFLINE CHECKS     /     RUN FROM THE SOURCE DIRECTORY')
equation(275,['python -I -B data/reconstruct.py               python -I -B analysis.py'],size=12.0)
caption(332,'The first command rebuilds circuit digests and the main physical scores with Python 3.10 or later. The second replays the sampled results and bootstrap percentiles with NumPy 2.5.5. The separate ZMath arithmetic agreed within 1.3 × 10⁻¹⁵ in the per-setting normalized median RMSEs. The source guide lists versions and hashes.',380)
head(403,'Prior work and primary sources')
para(424,'Hussain previously studied two-angle readout on a five-degree grid [1], wire-level variation in direction comparisons [2] and the separation of physical sampling from classical decoding [3]. The present study adds a measured geometry, four redundant directions and a matched analysis of readout changes. The interpolation itself is prior work.',size=10.95,lead=14.45,limit=489)
refs=[
 ('[1]  S. B. Hussain (2026). ZChip and One Trillion Simulated Shots. Working paper.', 'https://www.academia.edu/184886102/ZChip_and_One_Trillion_Simulated_Shots'),
 ('[2]  S. B. Hussain (2026). Six labels suffice for exact direction scores from V14 differences. Preprint.', 'https://www.academia.edu/184746683/Six_labels_suffice_for_exact_direction_scores_from_V14_differences'),
 ('[3]  S. B. Hussain (2026). All 32 ranks. V14 on Tuna-9 and the cost of decoding. Working paper.', 'https://www.academia.edu/184560770/All_32_ranks_V14_on_Tuna_9_and_the_cost_of_decoding'),
 ('[4]  Quantum Inspire. Tuna backends: Operational specifics. Rotation grid and device conventions.', 'https://www.quantum-inspire.com/kbase/tuna-operational-specifics/'),
 ('[5]  Quantum Inspire. Bit register. Measurement order and rightmost bit convention.', 'https://www.quantum-inspire.com/kbase/binary-register/'),
 ('[6]  Quantum Inspire. Ry Gate. Rotation about the Y axis.', 'https://www.quantum-inspire.com/kbase/ry-gate/'),
 ('[7]  B. Efron (1979). Bootstrap Methods: Another Look at the Jackknife. Annals of Statistics 7, 1-26.', 'https://doi.org/10.1214/aos/1176344552'),
 ('[8]  QuTech (2025). Quantum Inspire Home. Retrieved from Quantum Inspire.', 'https://www.quantum-inspire.com/'),
 ('[9]  S. B. Hussain (2026). Four-arm readout. Study files, histograms and offline checks. GitHub.', 'https://github.com/ResearchForumOnline/research/tree/main/papers/tuna9-four-arm-1.0'),
 ('[10]  T. Proctor et al. (2020). Detecting and tracking drift in quantum information processors. Nat. Commun.', 'https://doi.org/10.1038/s41467-020-19074-4')]
for j,(title,url) in enumerate(refs):
    link(L,497+16.2*j,title,url,10.25)
head(665,'Acknowledgment and disclosure')
para(686,'Shafaet Brady Hussain supplied the image and research direction. OpenAI Codex assisted with mathematical modeling, implementation, verification, analysis, figures and drafting. We acknowledge Quantum Inspire [8], developed by QuTech (TU Delft) and TNO, for access to Tuna-9. The conclusions are independent. This preprint has not been peer reviewed.',size=10.8,lead=14.1,limit=750)
label(771,'CC BY-NC 4.0     /     PAPER AND ORIGINAL STUDY DATA     /     NO PROVIDER ENDORSEMENT')

finish()
