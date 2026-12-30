"""Recompute M5b, check M5a against the archived MOOSE run and check summary metrics."""
import csv
from pathlib import Path
import numpy as np
from solver import solve,cf,cm,ch
root=Path(__file__).resolve().parent
out=root/'results'
out.mkdir(exist_ok=True)
dt=.1
t=np.arange(36001)*dt
q=np.interp(t,[0,60,300,600,840,3600],[30,30,24,24,30,30])
ref=np.loadtxt(root.parent/'M5a/LF01_histories.csv.xz',delimiter=',',skiprows=1)
rows=[]
for k in [.5,1.,2.]:
    p,x,y,z=np.array(list(solve(k,dt,q,.11938))).T
    U=cf*x+cm*y+ch*z
    h=np.column_stack([t,q,p,x,y,z,U,-6.8*x+.4*y])
    if not np.isfinite(h).all() or max(abs(np.diff(U)-dt*(p[1:]-q[1:])))>1e-8:
        raise ValueError('Invalid history or energy imbalance')
    if k==1.:
        np.testing.assert_allclose(h,ref[:,[0,1,8,9,10,11,12,13]],atol=1e-6,rtol=0)
    np.savetxt(out/f'Gmh_0.11938_Gfm_{k}.csv.gz',h,delimiter=',',fmt='%.12g',header='time_s,removal_MW,power_MW,dTf_K,dTm_K,dTh_K,deltaE_MJ,rho_pcm',comments='')
    outside=np.flatnonzero((t>=840)&(abs(p-30)>.1))
    settle=t[outside[-1]+1]-840 if outside.size else 0
    rows.append([k,p.min(),p.max(),x.max(),y.max(),z.max(),U.max(),settle])
np.testing.assert_allclose(rows,np.loadtxt(root/'metrics.csv',delimiter=',',skiprows=1),rtol=0,atol=1e-6)
print('PASS M5a reference and three Python summaries. Run bash run.sh for M5b MOOSE checks.')
