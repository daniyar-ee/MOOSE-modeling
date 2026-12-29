"""From coupled_model run python3 LF01_sweep.py (numpy, matplotlib).
Use --reference only for independent backward Euler calculations.
"""
import argparse
from pathlib import Path
import csv
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

cases = ['M4c', 'M4d Full', 'M4d Active']
paths = ['M4c/M4c_graphite.csv','M4d_full/M4d_full.csv','M4d_active/M4d_active.csv']
caps = [10.,1.335124,0.534049]
t = np.arange(36001)/10
q = np.interp(t,[0,60,300,600,840,3600],[30,30,24,24,30,30])
cf,cm=4.45,9.600977

def reference(ch):
    # Eliminate precursors and temperature increments in the implicit step.
    u,w,v=.1/cf,.1/cm,.05/ch
    def heat(a,b,c):
        m=(b+w*a/(1+u)+.5*w*c/(1+v))/(1+1.5*w-w*u/(1+u)-.5*w*v/(1+v))
        return (a+u*m)/(1+u),m,(c+v*m)/(1+v)
    f=[1/(1+.1*z) for z in (.0124,.0305,.111,.301,1.14,3.01)]
    b=[k*z*1e-6 for k,z in zip((215,1424,1274,2568,748,273),f)]
    def neg_rho(x):
        return (6.8*x[0]-.4*x[1])*1e-5
    r=heat(30*u,0,0)
    A=neg_rho(r)
    p=[1.]*6
    n=1.
    x=y=z=0.
    yield 30.,x,y,z
    for removal in q[1:].tolist():
        o=heat(x-30*u,y,z+(.1/ch)*(30-removal))
        B=.001+sum(b)+neg_rho(o)
        D=.001*n+sum(a*c for a,c in zip(b,p))
        n=2*D/(B+math.sqrt(B*B+4*A*D))
        p=[a*c+(1-a)*n for a,c in zip(f,p)]
        x,y,z=[a+n*h for a,h in zip(o,r)]
        yield 30*n,x,y,z

def read(path):
    data=np.genfromtxt(path,delimiter=',',names=True)
    if len(data)!=len(t) or not np.isfinite(data.view(float)).all():
        raise ValueError(f'{path}: incomplete or nonfinite data')
    if max(abs(data['time']-t))>1e-6 or max(abs(3*data['demand']-q))>1e-6:
        raise ValueError(f'{path}: check time grid and demand')
    return 30*data['power'],data['dTf'],data['dTm'],data['dTh']

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--reference',action='store_true')
ref=parser.parse_args().reference
source='Independent Python calculation' if ref else 'MOOSE CSV'
out=Path('results')/('LF01_reference' if ref else 'LF01_MOOSE')
out.mkdir(exist_ok=True,parents=True)
powers=[]
for name,path,ch in zip(cases,paths,caps):
    p,x,y,z=np.array(list(reference(ch))).T if ref else read(path)
    U=cf*x+cm*y+ch*z
    err=max(abs(np.diff(U)-.1*(p[1:]-q[1:])))
    print(f'{name}: U600={U[6000]:.6f} MJ, peak step residual={err:.3g} MJ')
    if err>1e-6:
        raise ValueError('Check capacities and energy balance')
    powers.append(p[8400:]-30)
# The suffix maximum is nonincreasing. Search for first value <= band.
env=[np.maximum.accumulate(abs(p[::-1]))[::-1] for p in powers]
def settling(bands):
    ix=np.array([np.searchsorted(-e,-bands,side='left') for e in env]).T
    if ix.max()>=len(env[0]):
        raise ValueError('A case has not settled by the final time')
    return ix/10
bands=np.arange(10,501)/1000
s=settling(bands)
anchors=[90,140,190,290]
print('Tolerance |',cases)
for i in anchors:
    print(bands[i],s[i])
if ref:
    np.testing.assert_allclose(s[anchors],[[143.3,90.7,84.8],[41.7,77.8,72.5],[38.1,65.1,60.5],[31.7,2.1,0]])
np.savetxt(out/'sweep.csv',np.column_stack([bands,s]),fmt=['%.3f']+['%.1f']*3,delimiter=',',header='half_width_MW,M4c_s,M4d_full_s,M4d_active_s',comments='')
edges=np.unique(np.r_[.01,.5,*env])
edges=edges[(edges>=.01)&(edges<=.5)]
exact=settling(edges)
labels=[' + '.join(n for n,v in zip(cases,row) if v==min(row)) for row in exact]
idx=[0]+[i for i in range(1,len(edges)) if labels[i]!=labels[i-1]]
with open(out/'fastest.csv','w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['from_inclusive_MW','to_MW','upper_inclusive','shortest_settling'])
    for i,j in zip(idx,idx[1:]+[len(edges)]):
        writer.writerow([edges[i],edges[min(j,len(edges)-1)],j==len(edges),labels[i]])
        print(round(edges[i],7),labels[i])

plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':'#183047','axes.labelcolor':'#183047','xtick.color':'#405466','ytick.color':'#405466','pdf.fonttype':42})
colors=['#255990','#C14E15','#008273']
fig=plt.figure(figsize=(12,6.8))
fig.text(.064,.93,'Power recovery depends on the tolerance band',weight='bold',fontsize=19)
fig.text(.065,.878,f'LF-01   /   {source}   /   0.1 s time step   /   30 MW thermal target',color='#506780',fontsize=11)
ax=fig.add_axes([.065,.22,.535,.53])
zoom=fig.add_axes([.69,.22,.28,.53])
for a in (ax,zoom):
    a.grid(axis='y',color='#dfe6ea')
    a.set_axisbelow(True)
    a.tick_params(length=0,pad=6)
    a.set_xlabel('Tolerance half-width (MW)',labelpad=9)
    for k,(name,c) in enumerate(zip(cases,colors)):
        a.step(edges,exact[:,k],where='post',lw=2.1,color=c,label=name)
    a.set_title('A    Full sweep' if a is ax else 'B    Two adjacent thresholds',loc='left',pad=13,weight='bold')
ax.set_ylabel('Settling time after ramp (s)',labelpad=6)
ax.set_xlim(.01,.5)
ax.set_ylim(-6,exact.max()*1.06)
ax.set_xticks([.01,.1,.15,.2,.25,.3,.4,.5])
ax.axvspan(.238,.245,color='#637d93',alpha=.15)
for k,c in enumerate(colors):
    ax.scatter(bands[anchors],s[anchors,k],color=c,edgecolors='white',s=38,zorder=5)
zoom.set_xlim(.238,.245)
zoom.set_xticks([.238,.24,.242,.244])
zoom.set_ylim(-2,55)
zoom.axvspan(max(powers[1]),max(powers[2]),color=colors[1],alpha=.09)
fig.legend(*ax.get_legend_handles_labels(),ncol=3,frameon=False,loc='upper right',bbox_to_anchor=(.98,.963))
fig.text(.065,.073,'Settling begins at the first sample that stays within the band through 3,600 s. Time is measured from 840 s.',fontsize=10)
fig.text(.065,.039,'Dots mark the four audited tolerances. Shading in A marks the range shown in B.',color='#506780',fontsize=10)
for ext in ('pdf','png'):
    fig.savefig(out/('LF01_tolerance.'+ext),dpi=300)
print(out.resolve())
