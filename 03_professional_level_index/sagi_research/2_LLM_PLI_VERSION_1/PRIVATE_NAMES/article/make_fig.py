import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
l=pd.read_parquet("PL_LLM_DEVELOPMENT_STEP/PLI_LLM.parquet")
l=l[l.component.astype(str).str.contains("core")] if "core" in set(l.component.astype(str)) or l.component.astype(str).str.contains("core").any() else l
c=pd.read_parquet("PL_CLASSICAL_DEVELOPMENT_STEP/2.7/PLI_CLASSICAL.parquet",columns=["pid","season","score"])
m=l.merge(c,on=["pid","season"],suffixes=("_llm","_cl"))
print(len(l),len(m), l.component.unique())
plt.rcParams.update({"font.family":"serif","font.size":8,"axes.edgecolor":"#c2c2c2","axes.linewidth":0.8})
fig,ax=plt.subplots(figsize=(7.0,2.3),dpi=300)
B,O="#257de0","#f47230"
for t in range(1,9):
    s=m[m.tier==t]
    for k,(col,clr,off) in enumerate([("score_cl",B,-0.19),("score_llm",O,0.19)]):
        bp=ax.boxplot(s[col].dropna(),positions=[t+off],widths=0.32,patch_artist=True,showfliers=False,
            medianprops=dict(color="#0b0b0b",lw=1.2),whiskerprops=dict(color=clr,lw=1),capprops=dict(color=clr,lw=1),
            boxprops=dict(facecolor=clr,edgecolor="white",lw=0.8,alpha=0.85),whis=(5,95))
ax.set_xticks(range(1,9)); ax.set_xticklabels([f"Tier {t}" for t in range(1,9)])
ax.set_ylabel("Professional level (0–100)"); ax.set_ylim(15,95)
ax.yaxis.grid(True,color="#e7e7e7",lw=0.6); ax.set_axisbelow(True)
for sp in ["top","right"]: ax.spines[sp].set_visible(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=B,label="Classical index"),Patch(color=O,label="LLM index (baseline, Haiku 5.5)")],frameon=False,loc="upper right",ncol=2)
fig.tight_layout(); fig.savefig("PLI_ARTICLE/fig_tiers.png")
print(m.groupby("tier")[["score_cl","score_llm"]].median())
