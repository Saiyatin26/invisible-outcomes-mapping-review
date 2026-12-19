"""Second look at records excluded on title or abstract: print the sentences that mention selective observation."""
import csv,json,re,html,sys
W={w['work']:w for w in json.load(open('search/works.json',encoding='utf-8'))}
R=list(csv.DictReader(open('data/screening_v11.csv',encoding='utf-8')))
K=r'not.at.random|MNAR|propensity|\bIPS\b|\bIPW\b|selection bias|exposure bias|position bias|unexposed|unobserved (item|rating|feedback|outcome|interaction|confound)|doubly robust|logged|logging policy|reject inference|rejected appl|off.policy|observational|counterfactual (outcome|risk|estimat|evaluat)|selective(ly)? (label|observ)|self.select|confound|feedback loop|unbiased estimat|verification bias|partial feedback|missing (label|outcome|feedback)|only observe'
stage=sys.argv[1]; n=0
for r in R:
    if r['decision']!=stage or r['reason'] in('E5','DUP','E3a','E3b','E4'): continue
    w=W[int(r['work'])]; a=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',w['abstract'] or '')))
    s=[x for x in re.split(r'(?<=[.!?]) ',a) if re.search(K,x,re.I)]
    if s: n+=1; print(f"[{r['work']}] {w['title'][:110]} ({w['year']}) :: {' / '.join(s)[:int(sys.argv[2])]}")
print(n)
