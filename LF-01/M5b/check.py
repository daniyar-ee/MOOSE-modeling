import csv,gzip,math,sys
from pathlib import Path
from itertools import zip_longest
def check(path):
    p=Path(path)
    g,k=p.stem.split('_')
    ref=Path(__file__).parent/'results'/f"Gmh_{dict(trial='0.11938',full='0.5')[g]}_Gfm_{k.replace('p','.')}.csv.gz"
    err=[0.]*6
    with gzip.open(ref,'rt') as a,p.open() as b:
        for i,(x,y) in enumerate(zip_longest(csv.DictReader(a),csv.DictReader(b)),1):
            if not x or not y: raise ValueError('Length mismatch')
            for j,(key,scale) in enumerate(zip(['time','demand','power','dTf','dTm','dTh'],[1,3,30,1,1,1])):
                e=abs(float(list(x.values())[j])-scale*float(y[key]))
                if not math.isfinite(e) or e>1e-6: raise ValueError((p,i,key,e))
                err[j]=max(err[j],e)
    if i!=36001: raise ValueError(i)
    print('PASS',p,i,'samples. Max errors in time, removal, power, dTf, dTm, dTh:',err)
if __name__=='__main__':
    for p in sys.argv[1:]: check(p)
