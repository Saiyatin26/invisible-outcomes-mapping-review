"""Diagnostic only: mechanism (Axis A) by coded identifying assumption (Axis B), first search round, studies with a determinable assumption.
The assumption codes agreed only moderately with the second reviewer (kappa 0.41), so the paper does not use this table as a finding."""
import csv,math,os
import numpy as np
from scipy.stats import chi2_contingency
R0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); S=next(p for p in('data/studies_v11.csv','data_v11/studies_v11.csv') if os.path.exists(os.path.join(R0,p)))
R=[(s['mechanism'][:2],s['assumption'][:2]) for s in csv.DictReader(open(os.path.join(R0,S),encoding='utf-8-sig')) if s['origin']=='v10.1' and s['assumption'][:2] in('B1','B2','B3','B4','B5')]
A=sorted({a for a,_ in R}); B=sorted({b for _,b in R}); a=np.array([A.index(x) for x,_ in R]); b=np.array([B.index(x) for _,x in R])
def V(a,b):
    t=np.zeros((len(A),len(B))); np.add.at(t,(a,b),1); t=t[t.sum(1)>0][:,t.sum(0)>0]; c=chi2_contingency(t,correction=False)[0]; return t,c,math.sqrt(c/t.sum()/(min(t.shape)-1))
t,c,v=V(a,b); g=np.random.default_rng(1); bs=[]; pm=0
for _ in range(2000):
    i=g.integers(0,len(a),len(a)); bs.append(V(a[i],b[i])[2]); pm+=V(a,g.permutation(b))[1]>=c
print('n',len(R)); print('    '+'  '.join(f'{x:>4}' for x in B)); [print(x,'  '.join(f'{int(q):4d}' for q in r)) for x,r in zip(A,t)]
lo,hi=np.percentile(bs,[2.5,97.5]); print(f"Cramer's V {v:.2f} (bootstrap 95% {lo:.2f}-{hi:.2f}); permutation p {(pm+1)/2001:.4f}")
