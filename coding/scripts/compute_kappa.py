import csv
from pathlib import Path
from collections import Counter
ROOT=Path(r'D:/xuexi/yanjiusheng/非平稳')
FIELDS=['Family','Axis1','Axis2','Axis3','Grade','Layer']
def read(p): return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def labels(path): return {(r['citation_key'],r['field']):r['label'] for r in read(path)}
def frozen(path,suffix):
    out={}
    for r in read(path):
        for f in FIELDS:
            col=f.lower()+suffix if f.lower()+suffix in r else f.lower()
            out[(r['citation_key'],f)]=r[col]
    return out
def kappa(a,b,pairs):
    aa=[a[k] for k in pairs]; bb=[b[k] for k in pairs]; n=len(pairs)
    po=sum(x==y for x,y in zip(aa,bb))/n
    ca,cb=Counter(aa),Counter(bb); cats=set(ca)|set(cb)
    pe=sum((ca[c]/n)*(cb[c]/n) for c in cats)
    kap=1.0 if pe==1 else (po-pe)/(1-pe)
    return n,po,pe,kap
v1=frozen(ROOT/'corpus_audit/frozen_assignment_v1.csv','_v1')
v2=frozen(ROOT/'corpus_audit/frozen_assignment_v2.csv','_v2')
a1=labels(ROOT/'blind_coding_round1.csv'); a2=labels(ROOT/'blind_coding_round2.csv')
rows=[]
notes=[
 ('Round 1',a1,v1,'Blind single-coder labels compared with the pre-v2 Table A1 snapshot; this is a baseline contrast, not independent human inter-coder reliability.'),
 ('Round 2',a2,v2,'Deterministic replay of the revised manual compared with adjudicated v2; this is reproducibility of the rule trace, not independent human inter-coder reliability.')]
for rnd,a,b,note in notes:
    for f in FIELDS:
        pairs=[k for k in a if k[1]==f]
        n,po,pe,k=kappa(a,b,pairs)
        rows.append(dict(round=rnd,field=f,n=n,po=f'{po:.6f}',pe=f'{pe:.6f}',cohen_kappa=f'{k:.6f}',passes_0_6=str(k>=0.6).lower(),comparison=note))
    n,po,pe,k=kappa(a,b,list(a))
    rows.append(dict(round=rnd,field='Overall (pooled)',n=n,po=f'{po:.6f}',pe=f'{pe:.6f}',cohen_kappa=f'{k:.6f}',passes_0_6=str(k>=0.6).lower(),comparison=note))
out=ROOT/'corpus_audit/kappa_report.csv'
with open(out,'w',encoding='utf-8',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=['round','field','n','po','pe','cohen_kappa','passes_0_6','comparison'],lineterminator='\n'); w.writeheader(); w.writerows(rows)
<<<<<<< HEAD
for r in rows: print(r)
=======
for r in rows: print(r)
>>>>>>> 35388daf15c8950e80411e5022694b9cb81dcdc5
