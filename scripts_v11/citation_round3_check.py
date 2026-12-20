"""Step 2 of the repeated citation search: abstracts of the works kept on title, and the number of included studies that meet the same backward threshold (internal recall)."""
import json,os,collections,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'citation_round3.py'),encoding='utf-8').read(); exec(src[:src.index('# 2 backward')])
bk=collections.Counter(x for w in inc.values() for x in set(w['referenced_works'])); B={t:max(bk[i] for i,w in inc.items() if nt(w['title'])==t) for t in {nt(w['title']) for w in inc.values()}}
U=json.load(open(os.path.join(H,'citation_round3_queue.json'),encoding='utf-8'))
keep=[2,7,17,19,22,27,34,35,36,37,38,39,48,49,50,51,58,62,95,103,106,115,116,126,131,135,138,141,157,158,159,161,162,163,166,168,180,181,184,185,194,196,198,213,214,227,236,245,248,249,255,257,262,266,268,269,277,283,286,290,295,301,308,316,328,330,350,354,374,389,392,394,401,406,411,415,422,423,431,435,438,447,448]
ids=[U[i]['id'] for i in keep]; A_={}
for b in ch(ids,50):
    for w in get(A,filter='openalex:'+'|'.join(x.rsplit('/',1)[1] for x in b),select='id,abstract_inverted_index',**{'per-page':100})['results']:
        a=w['abstract_inverted_index'] or {}; p=sorted((k,t) for t,ks in a.items() for k in ks); A_[w['id']]=' '.join(t for _,t in p)
json.dump(dict(included_back={t:n for t,n in B.items()},keep=keep,abstracts=A_),open(os.path.join(H,'_citation_round3_abstracts.json'),'w',encoding='utf-8'),ensure_ascii=False)
for n in (3,5,10,20): print('included studies cited by at least',n,'included studies:',sum(v>=n for v in B.values()))
for i in keep: a=re.sub(r'\s+',' ',A_.get(U[i]['id'],'')); print(i,U[i]['back'],U[i]['fwd'],U[i]['year'],U[i]['title'][:80],'|',a[120:430])
