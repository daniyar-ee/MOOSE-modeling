"""Verify the packaged MOOSE histories and optionally plot them with --plot."""
from pathlib import Path
import argparse
import numpy as np

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--plot",action="store_true",help="Write PNG and PDF to results/")
plot=parser.parse_args().plot
root=Path("results")
source="MOOSE CSV histories"
data=np.loadtxt(Path(__file__).with_name("LF01_histories.csv.xz"),delimiter=",",skiprows=1)
if data.shape!=(36001,14) or not np.isfinite(data).all():
    raise ValueError("Unexpected CSV shape or nonfinite value")
dt=.1
t=np.arange(36001)/10
q=np.interp(t,[0,60,300,600,840,3600],[30,30,24,24,30,30])
cf,cm,ch=4.45,9.600977,1.335124
names=['M4d Full','M5a']
np.testing.assert_allclose(data[:,0],t,rtol=0,atol=1e-8)
np.testing.assert_allclose(data[:,1],q,rtol=0,atol=1e-8)
def solve(G):
    # Eliminate the thermal system and six precursor equations at each step.
    u,w,v=dt/cf,dt/cm,G*dt/ch
    def heat(a,b,c):
        m=(b+w*a/(1+u)+G*w*c/(1+v))/(1+(1+G)*w-w*u/(1+u)-G*w*v/(1+v))
        return (a+u*m)/(1+u),m,(c+v*m)/(1+v)
    f=1/(1+dt*np.array([.0124,.0305,.111,.301,1.14,3.01]))
    b=1e-6*f*np.array([215,1424,1274,2568,748,273])
    c=np.ones(6)
    n=1.
    x=y=z=0.
    r=np.array(heat(30*u,0,0))
    def feedback(a):
        return 1e-5*(6.8*a[0]-.4*a[1])
    A=feedback(r)
    lag=1e-4/dt
    yield 30.,x,y,z
    for removal in q[1:]:
        o=heat(x-30*u,y,z+dt/ch*(30-removal))
        B=lag+b.sum()+feedback(o)
        D=lag*n+b@c
        n=2*D/(B+np.sqrt(B*B+4*A*D))
        c=f*c+(1-f)*n
        x,y,z=o+r*n
        yield 30*n,x,y,z

# Rounded values from the original terminal audits, in the order below.
targets=[[23.712294,30.240815,-1.08328,1.70736,-.97797,7.60741,-.97336,19.60277,-15.1422,106.46527,87.531774,-8.62467,8.21012,2.1,65.1,77.8,90.7],
[23.744039,30.207404,-1.07857,1.68998,-.90411,7.53023,-.79126,57.6774,-13.66056,156.03233,138.635015,-8.56735,8.09677,10.8,65.7,83.8,99.]]
hist=[]
for i,G in enumerate([.5,.11938]):
    h=data[:,2+6*i:8+6*i].T
    p,x,y,z,U,rho=h
    rp,rx,ry,rz=np.array(list(solve(G))).T
    expected=np.array([rp,rx,ry,rz,cf*rx+cm*ry+ch*rz,-6.8*rx+.4*ry])
    np.testing.assert_allclose(h,expected,rtol=0,atol=1e-6)
    print(names[i],"Max absolute differences by column:",np.max(abs(h-expected),axis=1))
    err=np.max(abs(np.diff(U)-dt*(p[1:]-q[1:])))
    if err>1e-6: raise ValueError(f'Check balance and capacities: {err} MJ')
    times=[]
    for band in [.3,.2,.15,.1]:
        outside=np.flatnonzero(abs(p[8400:]-30)>band+1e-12)
        if len(outside) and outside[-1]==len(p)-8401: raise ValueError('Unsettled')
        times.append((outside[-1]+1)*dt if len(outside) else 0)
    values=[v for a in h[:5] for v in (a.min(),a.max())]+[U[6000],rho.min(),rho.max(),*times]
    np.testing.assert_allclose(values,targets[i],rtol=0,atol=5.01e-6)
    hist.append(h)
    print(names[i],'17 checks passed. Peak step residual (MJ)',err)
    print('Peak times',t[h.argmax(axis=1)],'Peak values',h.max(axis=1))
a,b=hist
delta=b[0]-a[0]
k=np.argmax(abs(delta))
print('Largest absolute power difference (MW), time (s)',abs(delta[k]),t[k])
for name,h in zip(names,hist):
    print(name, "IAE (MJ)",dt*np.sum(abs(h[0,1:]-q[1:])))
parts=(b[1:4,6000]-a[1:4,6000])*[cf,cm,ch]
print("Energy contributions at 600 s (MJ)",parts)
print("Total (MJ)",parts.sum(),"Heat-pipe share (%)",100*parts[2]/parts.sum())
print("PASS: 36,001 samples per case and 34 summary checks")
if not plot:
    raise SystemExit(0)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
root.mkdir(exist_ok=True)
blue,red,ink,muted='#185687','#be4819','#142f42','#41596a'
plt.rcParams.update({'font.size':10.5,'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':ink,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted,'path.simplify':False})
fig,axs=plt.subplots(3,2,figsize=(13,11.4))
fig.subplots_adjust(left=.081,right=.974,top=.81,bottom=.113,hspace=.49,wspace=.22)
fig.text(.027,.95,'Thermal response to reduced graphite–heat pipe conductance',weight='bold',fontsize=19)
fig.text(.028,.916,'LF-01    /    '+source+'    /    30 MW thermal target    /    0.1 s time step',color=muted,fontsize=11)
legend=[Line2D([],[],color=blue,lw=2.4,label='M4d Full   0.500 MW/K'),Line2D([],[],color=red,lw=2.2,ls=(0,(5,2.5)),label='M5a   0.11938 MW/K'),Line2D([],[],color='#535961',ls=':',lw=2,label='Prescribed heat removal'),plt.Rectangle((0,0),1,1,color='#e7eef3',label='Load ramp')]
fig.legend(handles=legend,loc='upper left',bbox_to_anchor=(.018,.902),frameon=False,ncol=4,handlelength=3,columnspacing=2.7)
titles=['Thermal power','Heat-pipe temperature change','Fuel temperature change','Graphite temperature change','Change in stored energy','Feedback reactivity']
units=['MWth','K','K','K','MJ','pcm']
limits=[(22.8,31.2),(-5,67),(-1.4,2.12),(-1.6,9),(-30,185),(-10.5,10.5)]
for j,(ax,i) in enumerate(zip(axs.flat,[0,3,1,2,4,5])):
    ax.set_title('ABCDEF'[j]+'    '+titles[j],loc='left',weight='bold',pad=10,fontsize=12)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#d9e2e8',linewidth=.7)
    for left,right in [(60,300),(600,840)]: ax.axvspan(left,right,facecolor='#e7eef3',zorder=-2)
    ax.set_xlim(0,1200)
    ax.set_ylim(*limits[j])
    ax.set_xticks(np.arange(0,1201,200))
    ax.set_ylabel(units[j],labelpad=7)
    ax.tick_params(length=0,pad=5)
    if j>=4: ax.set_xlabel('Time (s)',labelpad=6)
    if not i: ax.plot(t[:12001],q[:12001],color='#535961',lw=1.7,ls=':')
    for arr,color,style in [(a,blue,'-'),(b,red,(0,(5,2.5)))]:
        ax.plot(t[:12001],arr[i,:12001],color=color,lw=2 if color==blue else 1.85,ls=style)
        if j in [1,4]:
            m=arr[i].argmax()
            ax.scatter(t[m],arr[i,m],s=26,color=color,zorder=4,edgecolor='white',linewidth=.7)
            ax.annotate(f'{arr[i,m]:.2f}',(t[m],arr[i,m]),xytext=(8,5),textcoords='offset points',color=color,weight='bold')
    if j==0:
        ax.annotate(f'Max. separation\n{abs(delta[k])*1000:.1f} kW at {t[k]:.1f} s',(t[k],max(a[i,k],b[i,k])),xytext=(395,28.4),fontsize=9.5,color=ink,arrowprops=dict(arrowstyle='->',color=muted,connectionstyle='arc3,rad=-0.15'))
fig.text(.028,.049,'The panels show the first 1,200 s of a 3,600 s run. Temperature changes are relative to each component’s own initial state.',color=muted)
fig.text(.028,.025,'M5a uses the helium-gap estimate as a proxy for the full thermal link. Heat removal is prescribed in both cases.',color=muted)
for ext in ['pdf','png']:
    fig.savefig(root/('LF01_M5a.'+ext),dpi=300)
print(root.resolve())
