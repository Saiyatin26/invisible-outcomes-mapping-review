"""Rebuilds data/all_studies_v11.csv (database studies + studies found by other methods) and data/group_contribution_v11.json
(per concept group: OpenAlex works, Semantic Scholar works, union, coded, coded studies found by this group only)."""
import csv,json,os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=lambda *a:os.path.join(R,*a); rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
S=rd(p('data/studies_v11.csv')); old=rd(p('data/all_studies_v11.csv')); rows=[dict(id=s['work'],route='database',in_database_set='yes',authors=s['authors'],year=s['year'],title=s['title'],venue=s['venue'],doi=s['doi'],type=s['type'],mechanism=s['mechanism']) for s in S]+[r for r in old if r['in_database_set']=='no']
with open(p('data/all_studies_v11.csv'),'w',newline='',encoding='utf-8') as f: w=csv.DictWriter(f,old[0].keys()); w.writeheader(); w.writerows(rows)
W=json.load(open(p('search/works.json'),encoding='utf-8')); inc={int(s['work']) for s in S}; g=lambda w:{(q[:2],re.search(r'G\d|P2',q)[0]) for q in w['queries'] if re.search(r'G\d|P2',q)}; G={w['work']:g(w) for w in W}; out={}
for k in [f'G{i}' for i in range(1,9)]:
    oa={i for i,x in G.items() if ('Op',k) in x}; s2={i for i,x in G.items() if ('Se',k) in x}; u=oa|s2; c={i for i,x in G.items() if any(b==k for _,b in x)}&inc
    out[k]=[len(oa),len(s2),len(u),len(c),sum({b for _,b in G[i]}=={k} for i in c)]
json.dump(out,open(p('data/group_contribution_v11.json'),'w')); print(len(rows),out)
