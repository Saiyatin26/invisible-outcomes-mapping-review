"""How often the abstracts of the coded studies name a concept, by observation mechanism. Counts words, not codes: a study can use a method without naming it.
Studies found only by the two queries that contain 'inverse propensity', 'importance weighting' or 'doubly robust' (G3x, G4x) are left out, because the search would otherwise create the result.
Input: studies_v11.csv and the local abstracts (not released). Output: data/term_mentions.json (counts only)."""
import csv,json,re,os,collections
H=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(H,'..')
S=list(csv.DictReader(open(os.path.join(V,'data/studies_v11.csv'),encoding='utf-8-sig'))); W={str(w['work']):w for w in json.load(open(os.path.join(V,'search/works.json'),encoding='utf-8'))}
T={'Propensity or inverse weighting':r'propensit|inverse[- ]probabilit|importance[- ](?:weight|sampl)|\bips\b|\bipw\b|\bsnips\b|reweigh|re-weigh',
'Doubly robust or double machine learning':r'doubly[- ]robust|double[- ]robust|doubly-robust|debiased machine learning|double machine learning|double/debiased',
'Unobserved confounding or ignorability':r'(?:un(?:observed|measured|recorded)|hidden|latent|omitted)[\w ,-]{0,25}confound|confounding[\w ,-]{0,20}unobserved|unconfounded|ignorab|selection on unobservables|no unmeasured',
'Bounds, partial identification or sensitivity analysis':r'partial(?:ly)?[- ]identif|sensitivity analys|sharp bounds?|identified set|worst[- ]case bound',
'Randomised data or online test':r'randomi[sz]ed (?:controlled |control |clinical )?(?:trial|experiment|data|dataset|exposure|logging|traffic)|random(?:ly)?[- ](?:exposed|logged|exposure|logging)|a/b[- ]test|online (?:experiment|test|a/b)|uniform (?:data|logging|exposure)|unbiased (?:data(?! repr)|test|sample)|yahoo|\bcoat\b|kuairand|open bandit|field experiment|quasi-random',
'Simulated or synthetic data':r'simulat|synthetic'}
qid=lambda s:{re.split(r'[^A-Za-z0-9]',q.split(':')[-1].strip())[-1] for q in s['queries'].split('; ')}; drop=[s for s in S if qid(s)<={'G3x','G4x'}]; print('queries',sorted({q for s in S for q in qid(s)}),'left out',len(drop)); S=[s for s in S if s not in drop]
n=collections.Counter(); hits=collections.defaultdict(collections.Counter)
for s in S:
    a=W[s['work']]['abstract'] or ''
    if len(a)<200: continue
    m=s['mechanism'][:2]; n[m]+=1; t=(s['title']+' '+a).lower()
    for k,p in T.items():
        if re.search(p,t): hits[k][m]+=1
out=dict(note='number of coded studies with a usable abstract (200 characters or more) whose title or abstract names the concept',patterns=T,n=dict(n),counts={k:dict(v) for k,v in hits.items()})
json.dump(out,open(os.path.join(V,'data/term_mentions.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(dict(n),sum(n.values()))
for k in T: print(k.ljust(58),*[f"{m} {hits[k][m]} ({100*hits[k][m]/n[m]:.0f}%)" for m in ('A1','A2','A3','A4','A5')],'all',f"{sum(hits[k].values())} ({100*sum(hits[k].values())/sum(n.values()):.0f}%)")
