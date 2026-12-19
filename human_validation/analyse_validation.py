"""Agreement and error rates from the two completed validation files. Usage: python analyse_validation.py <folder>. Prints PENDING while answers are missing; never fills gaps."""
import sys,csv,os,random,collections
from openpyxl import load_workbook
D=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__)); K=list(csv.DictReader(open(os.path.join(D,'KEY_do_not_open_before_both_are_finished.csv'),encoding='utf-8')))
def load(w): s=load_workbook(os.path.join(D,f'Validation_Reviewer_{w}.xlsx'),data_only=True)['Papers']; return [((r[5] or '').strip().lower(),(r[6] or '').strip(),(r[7] or '').strip()) for r in s.iter_rows(min_row=2,values_only=True)]
A,B=load('A'),load('B'); n=len(K); miss={w:sum(not x[0] for x in X) for w,X in(('A',A),('B',B))}
A=[(a.lower(),b.upper(),c.upper()) for a,b,c in A]; B=[(a.lower(),b.upper(),c.upper()) for a,b,c in B]
if any(miss.values()): print('PENDING: unanswered papers',miss,'of',n,'- no result is reported.'); sys.exit()
def kap(p):
    m=len(p); po=sum(a==b for a,b in p)/m; ca,cb=collections.Counter(a for a,_ in p),collections.Counter(b for _,b in p); pe=sum(ca[k]*cb[k] for k in ca)/m/m; return po,(po-pe)/(1-pe) if pe<1 else float('nan')
def rep(t,p):
    r=random.Random(1); po,k=kap(p); b=sorted(x for x in (kap([r.choice(p) for _ in p])[1] for _ in range(2000)) if x==x); print(f'{t}: n={len(p)} agreement {100*po:.0f}% kappa {k:.2f} (bootstrap 95% CI {b[int(.025*len(b))]:.2f} to {b[int(.975*len(b))]:.2f})')
rep('Include, reviewer A vs B',[(a[0],b[0]) for a,b in zip(A,B)])
for w,X in(('A',A),('B',B)):
    rep(f'Include, reviewer {w} vs AI (unsure counted as disagreement)',[(x[0],k['ai_include']) for x,k in zip(X,K)]); q=[(x[2],k['ai_mechanism']) for x,k in zip(X,K) if x[0]=='yes' and k['ai_include']=='yes' and x[2]]; rep(f'Mechanism, reviewer {w} vs AI',q) if q else None
q=[(a[2],b[2]) for a,b in zip(A,B) if a[2] and b[2]]; rep('Mechanism, A vs B',q) if q else None
# weighted error rates: each stratum counts by its real size
for name,pre,bad in(('Included studies that both reviewers reject','inc','no'),('Excluded works that both reviewers would include','exc','yes')):
    S=collections.defaultdict(list)
    for a,b,k in zip(A,B,K):
        if k['stratum'].startswith(pre): S[k['stratum'],int(k['stratum_size'])].append(a[0]==bad and b[0]==bad)
    N=sum(s[1] for s in S); e=sum(s[1]*sum(v)/len(v) for s,v in S.items()); q=lambda v:(sum(v)+1)/(len(v)+2); se=sum((s[1]**2)*q(v)*(1-q(v))/len(v)*(1-len(v)/s[1]) for s,v in S.items())**.5  # +1/+2: no zero-width interval when no error was seen
    print(f'{name}: {e:.0f} of {N} ({100*e/N:.1f}%), approx. 95% interval {max(0,e-1.96*se):.0f} to {e+1.96*se:.0f}',{s[0]:f'{sum(v)}/{len(v)}' for s,v in S.items()})
print('Next: resolve every disagreement with a written reason before changing the data.')
