"""Blinded human-validation package for the second screening round. Seed 20261218. Writes human_validation/ (workbooks contain abstracts: team only)."""
import csv,json,random,os,re,html
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.datavalidation import DataValidation
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=lambda *a:os.path.join(R,*a); rng=random.Random(20261218)
W={w['work']:w for w in json.load(open(p('search/works.json'),encoding='utf-8'))}; ST={int(r['work']):r for r in csv.DictReader(open(p('data/studies_v11.csv'),encoding='utf-8'))}; SC=list(csv.DictReader(open(p('data/screening_v11.csv'),encoding='utf-8')))
pool={}
for r in SC:
    i=int(r['work']); d=r['decision']
    s='inc-'+ST[i]['mechanism'][:2] if i in ST else 'exc-classifier' if 'classifier' in d else 'exc-title' if 'title' in d else 'exc-abstract' if r['reason']!='DUP' else None
    if s: pool.setdefault(s,[]).append(i)
for i,r in ST.items():
    if r['origin']!='v10.1' and i not in {x for v in pool.values() for x in v}: pool.setdefault('inc-'+r['mechanism'][:2],[]).append(i)
size={'inc-A1':16,'inc-A2':16,'inc-A3':16,'inc-A4':9,'inc-A5':23,'exc-abstract':50,'exc-title':30,'exc-classifier':40}
samp=[(i,s) for s,n in size.items() for i in rng.sample(sorted(set(pool[s])),min(n,len(set(pool[s]))))]; rng.shuffle(samp); print({s:len(set(v)) for s,v in pool.items()},len(samp))
cl=lambda s:re.sub(r'[\x00-\x08\x0b-\x1f]','',re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or '')))).strip()
G=open(p('scripts/validation_guide.txt'),encoding='utf-8').read().split('\n'); Y=PatternFill('solid',fgColor='FFF6CC'); H=['No.','Title','Year','Link','Abstract','Include?','If no: reason','If yes: mechanism','Reason in your own words','Minutes (optional)']; T=Alignment(wrap_text=True,vertical='top')
for who in 'AB':
    wb=Workbook(); g=wb.active; g.title='Read first'; g.column_dimensions['A'].width=115
    for k,t in enumerate(G,1): c=g.cell(k,1,t); c.alignment=T; c.font=Font(bold=t.isupper() or k==1)
    g.cell(len(G)+2,1,'Your name:'); w=wb.create_sheet('Papers'); n=len(samp)
    for j,(h,x) in enumerate(zip(H,(5,36,7,28,90,11,12,12,36,10)),1): c=w.cell(1,j,h); c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F3B57'); w.column_dimensions['ABCDEFGHIJ'[j-1]].width=x
    for k,(i,s) in enumerate(samp,1):
        v=W[i]; a=cl(v['abstract'])[:2600]
        for j,x in enumerate([k,cl(v['title']),v['year'],'https://doi.org/'+v['doi'] if v['doi'] else '',a or '(no abstract: use the link or the title)']+[None]*5,1):
            c=w.cell(k+1,j,x); c.alignment=T
            if j>5: c.fill=Y
        w.row_dimensions[k+1].height=min(400,max(60,15*(len(a)//90+2)))
    for col,l in (('F','yes,no,unsure'),('G','E1,E2,E3,E4,E5'),('H','A1,A2,A3,A4,A5')): d=DataValidation(type='list',formula1=f'"{l}"',allow_blank=True,showErrorMessage=True); w.add_data_validation(d); d.add(f'{col}2:{col}{n+1}')
    w.freeze_panes='C2'; wb.save(p('human_validation',f'Validation_Reviewer_{who}.xlsx'))
with open(p('human_validation','KEY_do_not_open_before_both_are_finished.csv'),'w',newline='',encoding='utf-8') as f:
    c=csv.writer(f); c.writerow(['no','work','stratum','stratum_size','sample_size','ai_include','ai_mechanism'])
    for k,(i,s) in enumerate(samp,1): c.writerow([k,i,s,len(set(pool[s])),sum(x[1]==s for x in samp),'yes' if s[:3]=='inc' else 'no',s[4:] if s[:3]=='inc' else ''])
