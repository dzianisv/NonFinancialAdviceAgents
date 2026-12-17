import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
z=np.load('paths.npz'); df=pd.read_csv('events.csv')
fig,ax=plt.subplots(1,2,figsize=(13,5),gridspec_kw={'width_ratios':[1.5,1]})
for k,c in [('NOW','#111'),('SPLIT15','#2563eb'),('WEIN','#059669'),('L15_126F','#d97706'),('L15_126','#dc2626')]:
    ax[0].plot(z[k].mean(0),label=k,color=c,lw=2)
ax[0].axhline(1,color='gray',lw=.8); ax[0].legend(); ax[0].grid(alpha=.25)
ax[0].set_title('Mean $1 path, Pool30 first -20% (n=213, unfilled included)')
ax[0].set_xlabel('Trading days from setup'); ax[0].set_ylabel('Value')
s=df[(df.universe=='Pool30')&(df.tier==20)&df.oos]
labs=['-5%/63d','-10%/126d','-15%/126d','-20%/126d']; cols=['L5_63','L10_126','L15_126','L20_126']
ax[1].bar(labs,[s[c+'_fill'].mean()*100 for c in cols],color='#2563eb')
ax[1].set_ylabel('Fill rate % (OOS)'); ax[1].set_title('Deeper limits mostly never fill'); ax[1].grid(alpha=.25,axis='y')
for i,c in enumerate(cols): ax[1].text(i,s[c+'_fill'].mean()*100+1,f"{s[c+'_fill'].mean()*100:.0f}%",ha='center')
fig.tight_layout(); fig.savefig('img/chart.webp',dpi=160)
