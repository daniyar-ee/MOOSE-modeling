"""Run in coupled_model. CSV inputs are read only. Requires NumPy and Matplotlib."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

t=np.arange(36001)/10
demand=np.interp(t,[0,60,300,600,840,3600],[10,10,8,8,10,10])
cases=[('M3 Mean','M3_extended/M3_mean.csv','#166791'),
       ('M3 Fuel','M3_extended/M3_fuel.csv','#c65318'),
       ('M4a','M4/M4a_feedback.csv','#008066')]
out=Path('results/LF01_hour')
out.mkdir(parents=True,exist_ok=True)
rows=[]
fig,ax=plt.subplots(3,2,figsize=(14,11),layout='constrained')
a,b,c,d,e,g=ax.flat
def settling(p):
    bad=np.flatnonzero((t>=840)&(abs(p-30)>0.3+1e-12))
    if not bad.size:return 0.
    if bad[-1]==len(t)-1:return 'unsettled'
    return round(t[bad[-1]+1]-840,1)
for name,path,color in cases:
    print('\n'+name)
    data=np.genfromtxt(path,delimiter=',',names=True,encoding='utf-8-sig')
    if len(data) not in (36001,36002) or not all(np.isfinite(data[k]).all() for k in data.dtype.names):
        raise ValueError(path+' incomplete or invalid')
    raw=data['time']
    if np.any(np.diff(raw)<=0) or max(abs(raw[:36001]-t))>1e-6:
        raise ValueError(path+' unexpected time grid')
    f,m,h=(data[k] for k in ('dTf','dTm','dTh'))
    p=30*data['power']
    q=3*data['demand']
    if max(abs(q[:36001]-3*demand))>1e-6:raise ValueError(path+' unexpected removal')
    u=10*(f+m+h)
    # Backward Euler. MW times seconds gives MJ.
    res=np.diff(u)-np.diff(raw)*(p[1:]-q[1:])
    if len(data)==36002:
        if abs(raw[-1]-3600)>1e-9 or raw[-1]-raw[-2]>1e-6:
            raise ValueError(path+' unexpected extra step')
        print(f'Extra step {raw[-1]-raw[-2]:.4g} s, residual {res[-1]:.3g} MJ')
        for key in data.dtype.names:
            if key!='time' and not np.isclose(data[key][-1],data[key][-2],rtol=1e-9,atol=1e-9):
                raise ValueError('Inspect final change in '+key)
    p,q,u,f,m,h=[v[:36001] for v in (p,q,u,f,m,h)]
    rho={'M3 Mean':-u/30,'M3 Fuel':-f,'M4a':-6.8*f+0.4*m}[name]
    r=res[:36000]
    s=settling(p)
    print(f'P min/max/end MWth: {min(p):.6f} / {max(p):.6f} / {p[-1]:.6f}')
    print(f'Settling after 840 s: {s} s | peak step residual {max(abs(r)):.3e} MJ | summed {sum(r):.3e} MJ')
    row=dict(model=name,states_raw=len(data),states_common=len(t),settling_s=s,
             max_abs_residual_MJ=max(abs(r)),sum_residual_MJ=sum(r),U600_MJ=u[6000])
    for key,v in zip(['P_MWth','rho_pcm','U_MJ','dTf_K','dTm_K','dTh_K'],[p,rho,u,f,m,h]):
        row.update({key+'_min':min(v),key+'_max':max(v),key+'_end':v[-1]})
    rows.append(row)
    for panel,y in zip(ax.flat,[p,p-30,rho,u,f,h]):
        panel.plot(t,y,color=color,label=name,lw=1.7)
with (out/'metrics.csv').open('w',newline='') as stream:
    w=csv.DictWriter(stream,fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
a.plot(t,q,'--',color='#303640',label='Removal')
b.axhspan(-.3,.3,color='#a4cdb4',alpha=.42)
for panel,title,unit in zip(ax.flat,['Thermal power','Recovery after the ramp (±0.3 MW)','Feedback reactivity','Stored energy change','Fuel temperature change','Heat-pipe temperature change'],['MWth','MWth from nominal','pcm','MJ','K','K']):
    panel.set(xlim=(840,2200) if panel is b else (0,3600),xlabel='Time (s)',ylabel=unit)
    panel.set_title(title,loc='left',weight='bold')
    panel.grid(alpha=.2)
    panel.spines[['right','top']].set_visible(False)
    if panel is not b:
        for lo,hi in [(60,300),(600,840)]:panel.axvspan(lo,hi,color='#eef2f6',zorder=-1)
a.legend(ncol=2,fontsize=9)
fig.suptitle('LF-01   |   Common 0.1 s grid   •   36,001 states',fontsize=16)
for ext in ['pdf','png']:fig.savefig(out/('comparison.'+ext),dpi=180)
print('Saved:',out,'| CSV checks do not establish solver exit status.')
