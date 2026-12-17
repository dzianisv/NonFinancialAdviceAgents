import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=json.load(open('results.json')); z=np.load('paths.npz')
fig,ax=plt.subplots(1,3,figsize=(15,4.8))
# Q1 mean + p10
strats=['HOLD','SELLNOW','LAD_HIGH','LAD_CLUSTER','HALF40','WEIN_RE']
labels=['Hold\nall','Sell now\nto VOO','Ladder\n-25/-15/-5%','Cluster\n+37/41/44%','Sell half\n+40%','Weinstein\nexit+reclaim']
x=np.arange(len(strats))
for j,(k,lab) in enumerate([('Q1_Pool30_30_OOS','Pool30 OOS mean (n=38)'),('Q1_G2010_30_OOS','G2010 honest OOS mean (n=37)')]):
 ax[0].bar(x+(j-.5)*.38,[r[k][s]['mean'] for s in strats],.38,label=lab)
ax[0].plot(x,[r['Q1_G2010_30_OOS'][s]['p10'] for s in strats],'k_',ms=18,label='G2010 p10 (tail)')
ax[0].axhline(1,color='k',lw=.8); ax[0].set_xticks(x,labels,fontsize=8)
ax[0].set_ylabel('$1 at 252d'); ax[0].set_title('Q1 -30% holding: high rungs cap mean,\ncluster tail = hold tail',fontsize=10)
ax[0].legend(fontsize=7.5); ax[0].set_ylim(.65,1.35)
# median paths Pool30 OOS
m=z['q1__oos'].astype(bool)
for s,l in zip(['HOLD','SELLNOW','LAD_HIGH','LAD_CLUSTER','WEIN_RE','VOO'],['Hold','Sell now','Ladder high','Cluster +37-44','Weinstein re','VOO']):
 ax[1].plot(np.mean(z['q1_'+s][m],axis=0),label=l,lw=2 if s!='VOO' else 1,ls='--' if s=='VOO' else '-')
ax[1].axhline(1,color='k',lw=.8); ax[1].set_xlabel('Trading days after -30% setup'); ax[1].set_ylabel('Mean $1')
ax[1].set_title('Q1 mean paths, Pool30 OOS (n=38)',fontsize=10); ax[1].legend(fontsize=8)
# Q2
s2=['NOW','LIM5_63','LIM10_63','WAIT63','HOLD']
l2=['Sell\nnow','Limit +5%\n63d forced','Limit +10%\n63d forced','Wait\n63d','Hold\n(context)']
x=np.arange(len(s2))
for j,(k,lab) in enumerate([('Q2_Pool30_notS4_OOS','Pool30 OOS (n=69)'),('Q2_G2010_notS4_OOS','G2010 honest OOS (n=67)')]):
 ax[2].bar(x+(j-.5)*.38,[(r[k][s]['mean']-r[k]['NOW']['mean'])*100 for s in s2],.38,label=lab)
ax[2].axhline(0,color='k',lw=.8); ax[2].set_xticks(x,l2,fontsize=8)
ax[2].set_ylabel('Mean pp vs sell-now, 252d')
ax[2].set_title('Q2 exit execution: delay "edge" vanishes\nwhere names do not beat VOO',fontsize=10); ax[2].legend(fontsize=8)
fig.suptitle("Sell rules  |  Q1 HOLD beta vs VOO 1.15 full / 1.57 OOS, alpha +0.122/+0.014 per 252d (rf=0); LAD_HIGH beta 1.08/1.07",fontsize=11)
fig.tight_layout(); fig.savefig('img/chart.webp',dpi=160); print('ok')
