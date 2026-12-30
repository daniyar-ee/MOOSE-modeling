"""LF-01 M5b exploratory sensitivity. Run with Python 3 and NumPy."""
import numpy as np
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
cf,cm,ch=4.45,9.600977,1.335124
G=.11938
def solve(K,dt,q,G):
    # Backward Euler. Invert the 3-node heat balance once per case.
    C=np.array([cf,cm,ch])
    L=np.array([[K,-K,0],[-K,K+G,-G],[0,-G,G]])
    H=np.linalg.inv(np.diag(C/dt)+L)
    r=30*H[:,0]
    f=1/(1+dt*np.array([.0124,.0305,.111,.301,1.14,3.01]))
    b=1e-6*f*np.array([215,1424,1274,2568,748,273])
    c=np.ones(6)
    n=1.
    T=np.zeros(3)
    def feedback(a):
        return 1e-5*(6.8*a[0]-.4*a[1])
    A=feedback(r)
    lag=1e-4/dt
    yield 30.,*T
    for removal in q[1:]:
        o=H@(C/dt*T+[-30,0,30-removal])
        B=lag+b.sum()+feedback(o)
        D=lag*n+b@c
        n=2*D/(B+np.sqrt(B*B+4*A*D))
        c=f*c+(1-f)*n
        T=o+r*n
        yield 30*n,*T
