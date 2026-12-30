import matplotlib.pyplot as plt
import numpy as np
fig,axes=plt.subplots(2,2,figsize=(12,7))
for k,color,ls in [(0.5,'#bd4c15','--'),(1.,'#194f88','-'),(2.,'#008479','-.')]:
    a=np.loadtxt(f'results/Gmh_0.11938_Gfm_{k}.csv.gz',delimiter=',',skiprows=1,max_rows=12001).T
    for ax,i in zip(axes.flat,[3,4,6,2]):
        ax.plot(a[0],a[i],ls,color=color,lw=2,label=f'{k} MW/K'+(' (M5a)' if k==1 else ''))
for ax,title in zip(axes.flat,['Fuel temperature change (K)','Graphite temperature change (K)','Stored energy change (MJ)','Thermal power (MW)']):
    ax.set_title(title,loc='left',weight='bold')
    ax.set_xlim(0,1200)
    for l,r in [(60,300),(600,840)]: ax.axvspan(l,r,color='#edf1f6',zorder=-1)
    ax.grid(axis='y',alpha=.22)
    ax.spines[['right','top']].set_visible(False)
for ax in axes[1]: ax.set_xlabel('Time (s)')
fig.suptitle('LF-01   |   Fuel–graphite conductance sensitivity',fontsize=18,weight='bold',y=.98)
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.94),ncol=3,frameon=False)
fig.subplots_adjust(top=.82,hspace=.38,bottom=.14)
fig.text(.1,.025,'Python backward Euler  /  0.1 s step  /  First 1,200 of 3,600 s  /  Shading marks load ramps. Each case uses its own initial state.')
fig.savefig('results/M5b.png',dpi=160)
