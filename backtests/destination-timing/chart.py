#!/usr/bin/env python3
import pickle, json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__))
paths=pickle.load(open("/tmp/dt_paths.pkl","rb")); R=json.load(open(f"{HERE}/results.json"))
fig,ax=plt.subplots(2,1,figsize=(12,8.5),height_ratios=[1.5,1])
show=[("A","A VOO DCA (benchmark)","black","-"),("MAG7:EW","Mag-7 EW DCA (no timing)","#9467bd","--"),
("MAG7:B","Mag-7 dip-routed B","#9467bd","-"),("SP100:EW","Current SP100 EW DCA","#2ca02c","--"),
("SP100:B","Current SP100 dip-routed B","#2ca02c","-"),("G2010:EW","2010 giants EW DCA","#d62728","--"),
("G2010:B","2010 giants dip-routed B","#d62728","-"),("G2010:D","2010 giants knife D (deepest)","#ff7f0e","-")]
for k,lab,c,ls in show:
    v=paths[k][1]; ax[0].plot(v.index,v.values,label=f"{lab}  end {v.iloc[-1]:.0f}",color=c,ls=ls,lw=1.6)
ax[0].set_yscale("log"); ax[0].axvline(pd.Timestamp("2022-01-01"),color="gray",ls=":")
ax[0].text(pd.Timestamp("2022-02-01"),300,"OOS →",color="gray")
ax[0].set_ylabel("portfolio value (units, log; 16.25 contributed)")
ax[0].set_title("Destination timing: dip-routing (solid) vs same-universe EW DCA (dashed)\n"
 "Mag-7/SP100 wins are the universe, not the routing; in 2010 giants routing ≈ VOO")
ax[0].legend(fontsize=8,ncol=2,loc="upper left"); ax[0].grid(alpha=.25)
ba=R["beta_alpha"]
ax[0].text(.01,.03,"Beta/alpha vs VOO rf=0: MAG7:B 1.38/+10.0% full, 1.85/-1.2% OOS | "
 "G2010:B 1.03/+0.0%, 1.02/+0.2% OOS | SP100:B 1.23/+4.1%, 1.51/+1.5% OOS",
 transform=ax[0].transAxes,fontsize=8,bbox=dict(fc="white",alpha=.85,ec="none"))
# OOS cohort medians vs A and vs EW
oos=R["OOS 3Y starts>=2022"]; keys=["MAG7:B","MAG7:BNG","MAG7:C","MAG7:D","G2010:B","G2010:BNG","G2010:C","G2010:D","SP100:B","SP100:BNG","SP100:C","SP100:D"]
x=range(len(keys))
ax[1].bar([i-.2 for i in x],[oos[k]["vsA"]*100 for k in keys],width=.4,label="median vs VOO DCA %",color="#1f77b4")
ax[1].bar([i+.2 for i in x],[oos[k]["vsEW"]*100 for k in keys],width=.4,label="median vs same-universe EW DCA %",color="#d62728")
ax[1].axhline(0,color="black",lw=.8); ax[1].set_xticks(list(x)); ax[1].set_xticklabels(keys,rotation=30,ha="right",fontsize=8)
ax[1].set_title("OOS 3y cohorts (n=24, starts ≥2022): B loses to VOO outside Mag-7, loses to EW everywhere. D knife = survivor lottery (100% one name, DD -31 to -42%)",fontsize=10)
ax[1].legend(fontsize=8); ax[1].grid(alpha=.25,axis="y")
plt.tight_layout(); plt.savefig(f"{HERE}/img/chart.webp",dpi=150); print("chart done")
