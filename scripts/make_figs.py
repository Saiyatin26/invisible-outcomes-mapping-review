# Data figures for the manuscript (matplotlib -> PDF + EPS). Usage: python make_figs.py <data_dir> <out_dir>
import csv, sys, collections, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
data, out = sys.argv[1], sys.argv[2]
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Arial","Helvetica","DejaVu Sans"],"font.size":8,
  "axes.edgecolor":"#c2c2c2","axes.labelcolor":"#191919","xtick.color":"#666666","ytick.color":"#666666","axes.spines.top":False,"axes.spines.right":False,
  "hatch.linewidth":0.6,"pdf.fonttype":42,"ps.fonttype":42})
COL=["#257de0","#f47230","#00b894","#f2a600","#ee7fac"]; HATCH=["","////","....","\\\\\\\\","xxx"]
_f=[f for f in ("extraction_v8.csv","extraction_v5.csv","extraction_v3.csv","extraction_v2.csv","extraction.csv") if os.path.exists(os.path.join(data,f))][0]
rows=list(csv.DictReader(open(os.path.join(data,_f),encoding="utf-8")))
MECH=["A1 one-sided censoring","A2 partial (bandit) feedback","A3 exposure/self-selection MNAR","A4 treatment-masked outcomes","A5 dynamic feedback loops"]
ML=["One-sided censoring","Partial (bandit) feedback","Exposure/self-selection MNAR","Treatment-masked outcomes","Dynamic feedback loops"]
def save(fig,name):
    fig.savefig(os.path.join(out,name+".pdf"),bbox_inches="tight"); fig.savefig(os.path.join(out,name+".eps"),bbox_inches="tight"); fig.savefig(os.path.join(out,"_preview_"+name+".png"),dpi=110,bbox_inches="tight"); plt.close(fig)
# Fig 2: per-year stacked bars
years=list(range(2010,2027)); cnt={m:collections.Counter() for m in MECH}
for r in rows:
    y=int(r["year"]); y=min(max(y,2010),2026); cnt[r["mechanism"]][y]+=1
fig,ax=plt.subplots(figsize=(6.3,2.6)); bottom=np.zeros(len(years))
for i,m in enumerate(MECH):
    v=np.array([cnt[m][y] for y in years])
    ax.bar(years,v,bottom=bottom,color=COL[i],hatch=HATCH[i],edgecolor="white",linewidth=0.8,width=0.8,label=ML[i]); bottom+=v
for x,t in zip(years,bottom): ax.text(x,t+0.4,str(int(t)),ha="center",va="bottom",fontsize=6.5,color="#666666")
ax.set_xticks(years); ax.set_xticklabels([str(y) for y in years],rotation=0,fontsize=6.5)
ax.set_ylabel("Included studies (database search)"); ax.yaxis.grid(True,color="#e7e7e7",linewidth=0.5); ax.set_axisbelow(True)
ax.legend(frameon=False,fontsize=6.8,ncol=3,loc="upper left",bbox_to_anchor=(0,1.18)); save(fig,"Fig4")
# Fig 4: heatmap method family x mechanism
METH=sorted({r["method_primary"] for r in rows if not r["method_primary"].startswith("R ")},key=lambda s:int(s.split()[0][1:]))
M=np.array([[sum(1 for r in rows if r["method_primary"]==mf and r["mechanism"]==mc) for mc in MECH] for mf in METH])
fig,ax=plt.subplots(figsize=(6.0,3.6)); 
from matplotlib.colors import LinearSegmentedColormap
cmap=LinearSegmentedColormap.from_list("b",["#f7fbff","#cce3fd","#84b9f3","#338ced","#1b64be","#0e3d7e"])
im=ax.imshow(M,cmap=cmap,aspect="auto")
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        # v3: white text only on dark cells (contrast >= 4.5:1), dark text elsewhere
        if M[i,j]: ax.text(j,i,str(M[i,j]),ha="center",va="center",fontsize=7.5,color="white" if M[i,j]>=0.6*M.max() else "#191919")
import textwrap
ax.set_xticks(range(len(MECH))); ax.set_xticklabels([m.split()[0]+"\n"+textwrap.fill(l,14) for m,l in zip(MECH,ML)],fontsize=7)
ax.set_yticks(range(len(METH))); ax.set_yticklabels([m.split(" ",1)[0]+"  "+(lambda t: t[0].upper()+t[1:])(m.split(" ",1)[1]).replace("ips/ipw","IPS/IPW") for m in METH],fontsize=7)
ax.set_xticks(np.arange(-.5,len(MECH)),minor=True); ax.set_yticks(np.arange(-.5,len(METH)),minor=True)
ax.grid(which="minor",color="white",linewidth=1.5); ax.tick_params(which="minor",length=0)
for s in ax.spines.values(): s.set_visible(False)
cb=fig.colorbar(im,ax=ax,fraction=0.03,pad=0.02); cb.ax.tick_params(labelsize=6.5); cb.set_label("Number of studies",fontsize=7); cb.outline.set_visible(False)
save(fig,"Fig5")
# Fig 6: identifying assumption by mechanism (100% stacked horizontal), excl. reviews/not determinable
ASS=["B1 ignorability given covariates","B2 known/logged propensities","B3 parametric MNAR/selection model","B4 unobserved confounding allowed","B5 auxiliary data/exploration"]
AL=["B1 Ignorability given covariates","B2 Known/logged propensities","B3 Parametric MNAR/selection model","B4 Unobserved confounding allowed","B5 Auxiliary data/exploration"]
fig,ax=plt.subplots(figsize=(6.3,2.4)); 
for j,mc in enumerate(MECH):
    sub=[r for r in rows if r["mechanism"]==mc and r["assumption"] in ASS]; n=len(sub); left=0
    for i,a in enumerate(ASS):
        v=sum(1 for r in sub if r["assumption"]==a)/n*100 if n else 0
        ax.barh(j,v,left=left,color=COL[i],hatch=HATCH[i],edgecolor="white",linewidth=0.8,height=0.7,label=AL[i] if j==0 else None)
        if v>=9: ax.text(left+v/2,j,f"{v:.0f}%",ha="center",va="center",fontsize=6.3,color="#0b0b0b",bbox=dict(boxstyle="round,pad=0.15",fc="white",ec="none",alpha=0.9))
        left+=v
    ax.text(101,j,f"n={n}",va="center",fontsize=6.5,color="#666666")
ax.set_yticks(range(len(MECH))); ax.set_yticklabels(ML,fontsize=7); ax.invert_yaxis(); ax.set_xlim(0,100); ax.set_xlabel("Share of coded studies (%)")
ax.legend(frameon=False,fontsize=6.5,ncol=3,loc="upper left",bbox_to_anchor=(-0.32,1.32)); save(fig,"Fig6")
# Fig 7: evaluation evidence by mechanism
EV=["real selection, real outcomes (randomized/experimental)","simulated selection on real data","observational only"]
EL=["Randomised/experimental ground truth","Simulated selection on real data","No ground-truth protocol reported in abstract"]
fig,ax=plt.subplots(figsize=(6.3,2.2))
for j,mc in enumerate(MECH):
    sub=[r for r in rows if r["mechanism"]==mc and r["evaluation"] in EV and r["contribution_type"] in ("Meth","Eval","App")]; n=len(sub); left=0
    for i,e in enumerate(EV):
        v=sum(1 for r in sub if r["evaluation"]==e)/n*100 if n else 0
        ax.barh(j,v,left=left,color=COL[i],hatch=HATCH[i],edgecolor="white",linewidth=0.8,height=0.7,label=EL[i] if j==0 else None)
        if v>=9: ax.text(left+v/2,j,f"{v:.0f}%",ha="center",va="center",fontsize=6.3,color="#0b0b0b",bbox=dict(boxstyle="round,pad=0.15",fc="white",ec="none",alpha=0.9))
        left+=v
    ax.text(101,j,f"n={n}",va="center",fontsize=6.5,color="#666666")
ax.set_yticks(range(len(MECH))); ax.set_yticklabels(ML,fontsize=7); ax.invert_yaxis(); ax.set_xlim(0,100); ax.set_xlabel("Share of empirical studies (%)")
ax.legend(frameon=False,fontsize=6.5,ncol=3,loc="upper left",bbox_to_anchor=(-0.32,1.25)); save(fig,"Fig7")

# Fig 8 (v5): evaluation design in abstracts vs full texts for the full-text validation sample
_ft=list(csv.DictReader(open(os.path.join(data,"fulltext_validation_v5.csv"),encoding="utf-8")))
CAT=[("randomised","Randomised/experimental"),("simulated","Simulated selection"),("none","No ground-truth protocol")]
ab=[sum(1 for r in _ft if r["eval_abstract_code"].startswith(c)) for c,_ in CAT]; fu=[sum(1 for r in _ft if r["eval_fulltext"].startswith(c)) for c,_ in CAT]
fig,ax=plt.subplots(figsize=(5.2,2.3)); x=np.arange(len(CAT)); w=0.36
b1=ax.bar(x-w/2,ab,w,color=COL[0],edgecolor="white",label="Coded from abstract"); b2=ax.bar(x+w/2,fu,w,color=COL[1],hatch="////",edgecolor="white",label="Judged from full text")
for bars in (b1,b2):
    for bb in bars: ax.text(bb.get_x()+bb.get_width()/2,bb.get_height()+0.4,str(int(bb.get_height())),ha="center",va="bottom",fontsize=7,color="#333333")
ax.set_xticks(x); ax.set_xticklabels([l for _,l in CAT],fontsize=7); ax.set_ylabel(f"Studies (n={len(_ft)})"); ax.yaxis.grid(True,color="#e7e7e7",linewidth=0.5); ax.set_axisbelow(True)
ax.legend(frameon=False,fontsize=7,loc="upper right"); save(fig,"Fig8")
# Fig 9 (v5): application domain x method category heatmap (row shares, counts annotated)
DOMS=["Credit and lending","Criminal justice and policing","Healthcare and medicine","Hiring, education and social services","LLM and language technology","Advertising and e-commerce","Recommendation and search","General / methodological (no domain)"]
DL=["Credit","Criminal justice","Healthcare","Hiring/educ./social","LLM/language","Advertising","Recommendation","General"]
MC=["M0","M1","M2","M3","M4","M5","M6","M7","M8","M9","M10"]
H=np.array([[sum(1 for r in rows if r.get("domain")==d and r["method_primary"].split()[0]==m) for m in MC] for d in DOMS])
S=H/np.maximum(H.sum(1,keepdims=True),1)
fig,ax=plt.subplots(figsize=(6.0,3.0)); im=ax.imshow(S,cmap=cmap,aspect="auto",vmin=0,vmax=S.max())
for i in range(H.shape[0]):
    for j in range(H.shape[1]):
        if H[i,j]: ax.text(j,i,str(H[i,j]),ha="center",va="center",fontsize=7,color="white" if S[i,j]>=0.6*S.max() else "#191919")
ax.set_xticks(range(len(MC))); ax.set_xticklabels(MC,fontsize=7); ax.set_yticks(range(len(DOMS))); ax.set_yticklabels([f"{l} (n={int(H[i].sum())})" for i,l in enumerate(DL)],fontsize=7)
ax.set_xticks(np.arange(-.5,len(MC)),minor=True); ax.set_yticks(np.arange(-.5,len(DOMS)),minor=True); ax.grid(which="minor",color="white",linewidth=1.5); ax.tick_params(which="minor",length=0)
for sp in ax.spines.values(): sp.set_visible(False)
cb=fig.colorbar(im,ax=ax,fraction=0.03,pad=0.02); cb.ax.tick_params(labelsize=6.5); cb.set_label("Share of domain's studies",fontsize=7); cb.outline.set_visible(False)
save(fig,"Fig9")
# summary tables for text
with open(os.path.join(out,"fig_data_summary.txt"),"w") as f:
    f.write("YEAR x MECH\n"); [f.write(f"{m}: {dict(sorted(cnt[m].items()))}\n") for m in MECH]
    f.write("\nMETHOD x MECH\n"); [f.write(f"{mf}: {list(M[i])}\n") for i,mf in enumerate(METH)]
    for mc in MECH:
        sub=[r for r in rows if r["mechanism"]==mc]
        f.write(f"\n{mc} n={len(sub)} assumptions={dict(collections.Counter(r['assumption'] for r in sub))} eval={dict(collections.Counter(r['evaluation'] for r in sub))} types={dict(collections.Counter(r['contribution_type'] for r in sub))}\n")
print("ok")
