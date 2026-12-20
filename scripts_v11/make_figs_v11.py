"""Data figures of version 11 (Fig2 database overlap, Fig5 years, Fig6 sensitivity). Reads data/*.json|csv, writes manuscript/Fig*.pdf|eps and data/derived_v11.json."""
import json,csv,os,collections,numpy as np,matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=lambda *a:os.path.join(R,*a); out=p('manuscript')
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Arial","Helvetica","DejaVu Sans"],"font.size":8,"axes.edgecolor":"#c2c2c2","axes.labelcolor":"#191919","xtick.color":"#444444","ytick.color":"#444444","axes.spines.top":False,"axes.spines.right":False,"hatch.linewidth":0.6,"pdf.fonttype":42,"ps.fonttype":42})
COL=["#257de0","#f47230","#00b894","#f2a600","#ee7fac"]; HATCH=["","////","....","\\\\\\\\","xxx"]; M=['A1','A2','A3','A4','A5']
ML=["A1 One-sided censoring","A2 Partial (bandit) feedback","A3 Exposure/self-selection MNAR","A4 Treatment-masked outcomes","A5 Dynamic feedback loops"]
O=json.load(open(p('data/analysis_v11.json'))); S=list(csv.DictReader(open(p('data/studies_v11.csv'),encoding='utf-8')))
def save(f,n):
    f.savefig(os.path.join(out,n+'.pdf'),bbox_inches='tight'); f.savefig(os.path.join(out,n+'.eps'),bbox_inches='tight'); f.savefig(p('data','_preview_'+n+'.png'),dpi=110,bbox_inches='tight'); plt.close(f)
# Fig 2: overlap. Left: the one query run in all three databases. Right: all queries, two databases run in full.
f,ax=plt.subplots(1,2,figsize=(6.3,2.9)); V=O['P2_venn']; E=O['P2_venn_eligible']; a=ax[0]
for (x,y),c in zip([(-.5,.35),(.5,.35),(0,-.5)],COL): a.add_patch(Circle((x,y),.95,fc=c,ec='#333333',alpha=.18,lw=0)); a.add_patch(Circle((x,y),.95,fill=False,ec='#444444',lw=.8))
for k,(x,y) in {'OpenAlex':(-.95,.6),'Semantic Scholar':(.95,.6),'Scopus':(0,-1.1),'OpenAlex+Semantic Scholar':(0,.78),'OpenAlex+Scopus':(-.62,-.3),'Semantic Scholar+Scopus':(.62,-.3),'OpenAlex+Semantic Scholar+Scopus':(0,.08)}.items(): a.text(x,y,f"{V[k]}\n({E[k]})",ha='center',va='center',fontsize=7.5)
T=O['P2_totals']; a.text(-.95,1.42,f"OpenAlex\n{T['OpenAlex'][0]} ({T['OpenAlex'][1]})",ha='center',fontsize=7.5); a.text(.95,1.42,f"Semantic Scholar\n{T['Semantic Scholar'][0]} ({T['Semantic Scholar'][1]})",ha='center',fontsize=7.5); a.text(0,-1.82,f"Scopus {T['Scopus'][0]} ({T['Scopus'][1]})",ha='center',fontsize=7.5)
a.set_title('(a) Reject-inference query, all three databases',fontsize=8,pad=12)
a=ax[1]; A=O['overlap_all']; B=O['overlap_eligible']
g=lambda D,has,no:sum(v for k,v in D.items() if all(h in k for h in has) and not any(h in k for h in no))
for x,c in [(-.5,COL[0]),(.5,COL[1])]: a.add_patch(Circle((x,0),1.05,fc=c,alpha=.18,lw=0)); a.add_patch(Circle((x,0),1.05,fill=False,ec='#444444',lw=.8))
for x,h,n in [(-1,['OpenAlex'],['Semantic']),(0,['OpenAlex','Semantic'],[]),(1,['Semantic'],['OpenAlex'])]: a.text(x,0,f"{g(A,h,n)}\n({g(B,h,n)})",ha='center',va='center',fontsize=7.5)
a.text(-.8,1.2,f"OpenAlex\n{O['db_OpenAlex']['works']} ({O['db_OpenAlex']['eligible']})",ha='center',fontsize=7.5); a.text(.8,1.2,f"Semantic Scholar\n{O['db_Semantic Scholar']['works']} ({O['db_Semantic Scholar']['eligible']})",ha='center',fontsize=7.5)
a.set_title('(b) All queries, two databases',fontsize=8,pad=12)
for a in ax: a.set_xlim(-1.75,1.75); a.set_ylim(-1.9,1.85); a.set_aspect('equal'); a.axis('off')
save(f,'Fig2')
# Fig 5: years
yrs=list(range(2010,2027)); cnt={m:collections.Counter(int(r['year']) for r in S if r['mechanism'][:2]==m) for m in M}; bot=np.zeros(len(yrs)); f,a=plt.subplots(figsize=(6.3,2.7))
for i,m in enumerate(M): v=np.array([cnt[m][y] for y in yrs]); a.bar(yrs,v,bottom=bot,color=COL[i],hatch=HATCH[i],edgecolor='white',lw=.8,width=.8,label=ML[i]); bot+=v
for x,t in zip(yrs,bot): a.text(x,t+1,str(int(t)),ha='center',fontsize=6.5,color='#444444')
a.set_xticks(yrs); a.set_xticklabels(yrs,fontsize=6.5); a.set_ylabel('Coded studies'); a.yaxis.grid(True,color='#e7e7e7',lw=.5); a.set_axisbelow(True); a.legend(frameon=False,fontsize=6.8,ncol=2,loc='upper left'); save(f,'Fig5')
# Fig 6: mechanism shares under different corpus definitions
X=O['sensitivity']; rows=['All databases','v10.1 studies only','OpenAlex','Semantic Scholar','Without preprints','Journal articles','Original seven-group queries','Expansion queries only','Without G3','Without G4','Each concept group weighted equally']
lab={'All databases':'All coded studies','v10.1 studies only':'Studies of the first search only','OpenAlex':'Found in OpenAlex','Semantic Scholar':'Found in Semantic Scholar','Journal articles':'Journal articles only','Original seven-group queries':'Original queries (G1–G7)','Expansion queries only':'Expansion queries only','Without G3':'Without recommender queries (G3)','Without G4':'Without off-policy queries (G4)','Each concept group weighted equally':'Every concept group weighted equally'}
f,a=plt.subplots(figsize=(6.3,3.4)); 
for j,r in enumerate(rows):
    left=0
    for i,m in enumerate(M):
        v=X[r][m][1]; a.barh(j,v,left=left,color=COL[i],hatch=HATCH[i],edgecolor='white',lw=.6,height=.74,label=ML[i] if j==0 else None)
        if v>=5: a.text(left+v/2,j,f'{v:.0f}',ha='center',va='center',fontsize=6.8,bbox=dict(fc='white',ec='none',pad=.8,alpha=.85))
        left+=v
a.set_yticks(range(len(rows))); a.set_yticklabels([lab.get(r,r)+('' if 'equally' in r else f" (n={X[r]['n']})") for r in rows],fontsize=7); a.invert_yaxis(); a.set_xlim(0,100.5); a.set_xlabel('Share of coded studies (%)'); a.legend(frameon=False,fontsize=6.6,ncol=3,loc='lower center',bbox_to_anchor=(.3,1.0)); save(f,'Fig6')
tot=json.load(open(p('data/openalex_year_totals.json')))['ai_ml']; n=len(S); o_=sum(a['in_database_set']=='no' for a in csv.DictReader(open(p('data/all_studies_v11.csv'),encoding='utf-8-sig'))); D=dict(n=n,citation_only=o_,total=n+o_,years={str(y):int(t) for y,t in zip(yrs,bot)},per10k={str(y):round(1e4*t/tot[str(y)],1) for y,t in zip(yrs,bot)},mech={m:sum(cnt[m].values()) for m in M})
D['recent']=sum(D['years'][y] for y in('2024','2025','2026')); D['early']=sum(D['years'][str(y)] for y in range(2010,2018)); D['types']=O['types']
import re
rk=sum(1 for r in S if r['mechanism'][:2]=='A2' and re.search('rank|click',r['title'],re.I)); D['a2_ranking']=rk; D['recoded']=[round(100*(D['mech']['A2']-rk)/n,1),round(100*(D['mech']['A3']+rk)/n,1)]
el=[s for s in O['seeds'] if s['key'] and (s['year'] or 0)>=2010 and s['origin']!='background']; D['seeds']=dict(n=len(el),first=sum(s['v10'] for s in el),openalex=sum(s['OpenAlex'] for s in el),s2=sum(s['Semantic Scholar'] for s in el),missing=[s['key'] for s in el if not s['OpenAlex'] and not s['Semantic Scholar']])
D['title_only']=sum(1 for r in S if r['evaluation'].startswith('not determinable')); json.dump(D,open(p('data/derived_v11.json'),'w'),indent=1); print(json.dumps(D))
