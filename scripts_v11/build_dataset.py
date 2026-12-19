"""Join the v10.1 codes with the decisions made on the new records -> ../data/studies_v11.csv, screening_v11.csv, flow_v11.json
Mechanism of new studies: coded from title/abstract by the AI assistant. Domain, contribution type and evaluation of new
studies: predicted by a classifier trained on the 681 earlier codes; its cross-validated agreement is written to coder_agreement.json."""
import json,csv,re,collections,os,numpy as np
from sklearn.pipeline import make_pipeline,make_union
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict,StratifiedKFold
from sklearn.metrics import cohen_kappa_score
from screen_titles import TITLE; from screen_abstracts import ABS
os.makedirs('../data',exist_ok=True)
W={w['work']:w for w in json.load(open('works.json',encoding='utf-8'))}; P=json.load(open('prescreen.json'))
REINSTATE={2475:'A3',2084:'A3',951:'A3',2099:'A3',2117:'A3'}   # v10.1 title-stage exclusions without a valid reason, found by scripts/recheck_v10_exclusions.py
VERSIONS={4483:4490,4406:4397,5172:981,5618:2635,5666:3340,5750:2286,5757:1361,5825:4051,5886:5885,5963:4204,5974:2669}   # other version of a study already counted (same authors, same abstract or method)
REMOVE={**{k:'DUP' for k in VERSIONS},4674:'E1',4511:'E1',4902:'E3b',5495:'E3b',5738:'E3b',5739:'E3b',5743:'E3b',5747:'E3b',5758:'E3b',5764:'E3b',5775:'E3b',5776:'E3b',5972:'E3b',6004:'E3b',5755:'E3b',5989:'E3a',3918:'E3b',4505:'E3b',4765:'E3b',4797:'E3b',4812:'E3b',4832:'E3b',4840:'E3b',4860:'E3a',5781:'E3a',4882:'E4',3735:'E1',3738:'E1',3739:'E1',3742:'E1',3894:'E5',4037:'E5'}      # second look: no decision-dependent missingness / sequential RL
ADD={3430:'A3',3554:'A3',4222:'A5'}                                      # already accepted through the citation route in v10.1
# Second look, 19 Dec 2026: all title- and abstract-stage exclusions (and classifier exclusions) whose abstract names a selective-observation
# term were read again against the written rules (scripts/scan_excluded.py). AI-assisted, not human-checked. These 22 had been excluded in error.
SECOND={3232:'A1',3009:'A1',3841:'A2',3851:'A2',4171:'A2',3642:'A2',5687:'A2',3941:'A2',3919:'A2',3654:'A2',5642:'A2',5646:'A2',3951:'A2',3963:'A2',3862:'A2',3493:'A3',5711:'A3',5830:'A3',3462:'A3',3662:'A3',5854:'A4',5477:'A4'}
D={**TITLE,**ABS,**ADD,**SECOND}; D={i:m for i,m in D.items() if i not in REMOVE}; D.update(REINSTATE)
FULL={'A1':'A1 one-sided censoring','A2':'A2 partial (bandit) feedback','A3':'A3 exposure/self-selection MNAR','A4':'A4 treatment-masked outcomes','A5':'A5 dynamic feedback loops'}
ex={int(r['sid']):r for r in csv.DictReader(open('../review_data/extraction_v8.csv',encoding='utf-8'))}
rows=[]; used=set()
for w in W.values():
    if w['v10']=='included':
        s=next(s for s in w['sids'] if s in ex); used|=set(w['sids'])&set(ex); r=ex[s]
        rows.append(dict(work=w['work'],origin='v10.1',mechanism=r['mechanism'],contribution_type=r['contribution_type'],domain=r['domain'],evaluation=r['evaluation'],method=r['method_primary'],assumption=r['assumption'],fairness=r['fairness']))
assert used==set(ex),set(ex)-used
txt=lambda i:W[i]['title']+' . '+W[i]['title']+' . '+W[i]['abstract']
old=[r['work'] for r in rows]; X=[txt(i) for i in old]; new=sorted(D); agree={}; pred={}
def model(): return make_pipeline(make_union(TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True,stop_words='english'),TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=3,sublinear_tf=True)),LogisticRegression(C=8,max_iter=3000,class_weight='balanced'))
CV=json.load(open('../data/cv_cache.json')) if os.path.exists('../data/cv_cache.json') else {}
for f in ['mechanism','domain','contribution_type','evaluation','fairness']:
    y=np.array([r[f] for r in rows])
    if f not in CV: CV[f]=list(map(str,cross_val_predict(model(),X,y,cv=StratifiedKFold(5,shuffle=True,random_state=1))))
    p=np.array(CV[f])
    m=model().fit(X,y); pred[f]=dict(zip(new,m.predict([txt(i) for i in new]))); agree[f]=dict(n=len(y),agreement=round(float((p==y).mean()),3),kappa=round(cohen_kappa_score(y,p),3))
json.dump(CV,open('../data/cv_cache.json','w')); man=[FULL[D[i]] for i in new]; pm=[pred['mechanism'][i] for i in new]
agree['new_mechanism_vs_classifier']=dict(n=len(new),agreement=round(float(np.mean([a==b for a,b in zip(man,pm)])),3),kappa=round(cohen_kappa_score(man,pm),3),disagree=[(i,D[i],pred['mechanism'][i][:2]) for i,a,b in zip(new,man,pm) if a!=b])
for i in new: rows.append(dict(work=i,origin='v10.1 exclusion corrected' if i in REINSTATE else 'v11 search',mechanism=FULL[D[i]],contribution_type=pred['contribution_type'][i],domain=pred['domain'][i],evaluation=pred['evaluation'][i] if W[i]['abstract'] else 'not determinable (no abstract)',method='not coded',assumption='not coded',fairness=pred['fairness'][i]))
for r in rows:
    w=W[r['work']]; r.update(year=w['year'],type=w['type'],title=w['title'],venue=w['venue'],doi=w['doi'],databases='; '.join(w['dbs']),queries='; '.join(w['queries']),layers='; '.join(w['layers']),citation_route='yes' if w['cite'] else 'no',v10_sid=';'.join(map(str,w['sids'])),authors='; '.join(w['authors'] or []))
with open('../data/studies_v11.csv','w',newline='',encoding='utf-8') as f: c=csv.DictWriter(f,rows[0]); c.writeheader(); c.writerows(rows)
read={r['work']:r for r in P['records']}; Q=set(json.load(open('abs_queue.json'))); aud=set(P['audit_sample']); seq=re.compile(r'markov decision|\bMDPs?\b|reinforcement learning|dynamic treatment',re.I); flow=collections.Counter(); S=[]
for i,r in read.items():
    w=W[i]
    if i in D: st,re_='included',''
    elif not r['read']: st,re_='ineligible by classifier',''
    elif i in REMOVE or i in Q:
        st='excluded on abstract'; re_=REMOVE.get(i) or ('E4' if not w['abstract'] else 'E5' if seq.search(txt(i)) and re.search('off-policy|offline|policy eval',txt(i),re.I) else 'E1')
    else: st,re_='excluded on title',''
    if i in aud and i in D and not r['read']: st='included (audit sample)'
    if i in SECOND: st='included (second look)'
    flow[st]+=1; flow[st+re_]+=re_!=''; S.append([i,w['title'],w['year'],'; '.join(w['dbs']),r['score'],st,re_])
csv.writer(open('../data/screening_v11.csv','w',newline='',encoding='utf-8')).writerows([['work','title','year','databases','classifier_score','decision','reason']]+S)
json.dump(agree,open('../data/coder_agreement.json','w'),indent=1); flow['reinstated from v10.1 exclusions']=len(REINSTATE); json.dump(flow,open('../data/flow_v11.json','w'),indent=1)
print(len(rows),flow); print({k:(v if k[:3]!='new' else {a:b for a,b in v.items() if a!='disagree'}) for k,v in agree.items()}); print(collections.Counter(r['mechanism'][:2] for r in rows)); 
for i,a,b in agree['new_mechanism_vs_classifier']['disagree']: print(i,a,b,W[i]['title'][:75])
