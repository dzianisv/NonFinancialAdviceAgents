import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=json.load(open('results.json')); z=np.load('paths.npz')
fig,ax=plt.subplots(1,3,figsize=(15,4.8))
strats=['NOW','RET126','RET63F','NEXT','HALF','WEIN']
labels=['Buy now\n(rallied)','Wait retest\n126d','Retest 63d\nthen forced','Next dip\nalert','Half now /\nhalf retest','Weinstein']
cells=[('Pool30_pooled_rally5_OOS_widen','OOS widening, +5% rally (n=29)'),('Pool30_20_rally5_widen','All widening -20% (n=60)')]
x=np.arange(len(strats))
for j,(k,lab) in enumerate(cells):
 ax[0].bar(x+(j-.5)*.38,[r[k][s]['mean'] for s in strats],.38,label=lab)
ax[0].axhline(1,color='k',lw=.8); ax[0].set_xticks(x,labels,fontsize=8); ax[0].set_ylabel('Mean $1 at 252d (unfilled counted)')
ax[0].set_title('Waiting loses on average'); ax[0].legend(fontsize=8); ax[0].set_ylim(.9,1.6)
# fill and uw
k=cells[0][0]
ax[1].bar(x-.2,[ (r[k][s].get('fillrate') or 1)*100 for s in strats],.4,label='Retest/trigger fills %')
ax[1].bar(x+.2,[r[k][s]['uw12']*100 for s in strats],.4,label='Underwater 12m %')
ax[1].set_xticks(x,labels,fontsize=8); ax[1].set_title('Retest came only 45% (OOS widening)'); ax[1].legend(fontsize=8)
# median paths widening
m=z['_widen'].astype(bool)
for s,l in zip(['NOW','RET126','RET126F','NEXT','HALF'],['Buy now','Wait retest','Retest+forced','Next alert','Half/half']):
 if s in z: ax[2].plot(np.median(z[s][m],axis=0),label=l,lw=2)
ax[2].axhline(1,color='k',lw=.8); ax[2].set_xlabel('Trading days after decision'); ax[2].set_ylabel('Median $1')
ax[2].set_title('Median paths, -20% +5% rally, widening'); ax[2].legend(fontsize=8)
fig.suptitle("Missed dip tranche: 'don't chase / next alert' fails  |  NOW beta vs VOO 0.74 full / 1.36 OOS, alpha +0.171/+0.125 per 252d (rf=0)",fontsize=11)
fig.tight_layout(); fig.savefig('img/chart.webp',dpi=160)
print('ok')
