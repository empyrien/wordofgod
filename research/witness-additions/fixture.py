#!/usr/bin/env python3
import csv
from pathlib import Path
from random import Random
import subprocess
import tempfile
import sys
from novelty import review,edit_substring

HERE=Path(__file__).resolve().parent
rng=Random(94062)

def fresh(n):
    return [''.join(rng.choices('abcdefghijklmnopqrstuvw',k=rng.randint(4,8))) for _ in range(n)]

def altered(forms,period=5):
    forms=forms.copy()
    for k in range(2,len(forms),period):
        w=forms[k];m=len(w)//2;forms[k]=w[:m]+('z' if w[m]!='z' else 'y')+w[m+1:]
    return forms


def write(path,items):
    path.write_text(''.join(f'{identity}\t{fam}\t{" ".join(words)}\n' for identity,fam,words in items))


def fixture():
    records=[];witnesses=[];expected={}
    for size in (48,120):
        for n in (0,12,24,60,200):
            for family in ('exact','noisy'):
                label=f'{family}_{size}_{n}';left,right=fresh(size//2),fresh(size//2);body=fresh(n)
                records.append((label,label,left+right))
                x,y=(left,right) if family=='exact' else (altered(left),altered(right))
                witnesses.append((label,label,x+body+y));expected[label]=n
    left,right=fresh(42),fresh(42);body=fresh(24)
    for label,q,t in [('moved',left+right+body,left+body+right),('repeated',left+right,left+left+right),('end',left+right,left+right+body),('note',left+right,left+body+right),('reversal',left+right,right+body+left),('spacing',left+right,[''.join((left+right)[j:j+2]) for j in range(0,len(left+right),2)])]:
        # Disentangle each case so physical rivalry is not built into all of them.
        l,r,b=fresh(42),fresh(42),fresh(24)
        if label=='moved':q,t=l+r+b,l+b+r
        if label=='repeated':q,t=l+r,l+l+r
        if label=='end':q,t=l+r,l+r+b
        if label=='note':q,t=l+r,l+b+r
        if label=='reversal':q,t=l+r,r+b+l
        if label=='spacing':q=l+r;t=[''.join(q[j:j+2]) for j in range(0,len(q),2)]
        records.append((label,label,q));witnesses.append((label,label,t));expected[label]=24 if label in ('moved','note') else 42 if label=='repeated' else 0
    l,r,b=fresh(42),fresh(42),fresh(24)
    records.append(('near_known','near_known',l+r));witnesses.append(('near_known','near_known',altered(l)+b+altered(r)));expected['near_known']=24
    records.append(('known_elsewhere','known_elsewhere',fresh(15)+altered(b)+fresh(15)))
    l,r,b=fresh(42),fresh(42),fresh(24)
    records.extend([('rival_A','familyA',l+r),('rival_B','familyB',l+r)]);witnesses.append(('rivals','rivals',l+b+r));expected['rivals']=24
    l,r,b=fresh(42),fresh(42),fresh(24)
    records.append(('divergent_edges','divergent_edges',l+r));x=altered(l);y=altered(r);x[-2:]=fresh(2);y[:2]=fresh(2);witnesses.append(('divergent_edges','divergent_edges',x+b+y));expected['divergent_edges']=24
    l,r,b=fresh(42),fresh(42),fresh(36)
    records.append(('mixed_spacing','mixed_spacing',l+r));x=altered(l);y=altered(r);x[4:6]=[''.join(x[4:6])];y[5:6]=[y[5][:2],y[5][2:]];witnesses.append(('mixed_spacing','mixed_spacing',x+b+y));expected['mixed_spacing']=36
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        p=Path(folder);write(p/'records.tsv',records);write(p/'witnesses.tsv',witnesses)
        subprocess.run([str(Path(sys.argv[1]).resolve()) if len(sys.argv)>1 else str(HERE/'bridge'),str(p/'records.tsv'),str(p/'witnesses.tsv'),str(p/'leads.tsv')],check=True)
        review(p/'records.tsv',p/'witnesses.tsv',p/'leads.tsv',p/'review.tsv')
        rows=list(csv.DictReader((p/'review.tsv').open(),delimiter='\t'))
        for name,expected_n in expected.items():
            rr=[r for r in rows if r['witness']==name and (r['record']==name or name=='rivals')]
            obs=[(r['min_added'],r['max_added'],r['longest_corpus_uncovered'],r['review_priority'],r['rival_families']) for r in rr]
            print(name,expected_n,obs)
            if expected_n==0:assert not rr,(name,rr)
            elif name not in ('repeated','divergent_edges'):assert any(int(r['min_added'])<=expected_n<=int(r['max_added']) for r in rr),(name,rr)
            elif name=='divergent_edges':assert rr,(name,rr)
            elif name=='repeated':assert not any(r['review_priority']=='1' for r in rr),(name,rr)
        for name in ('moved','near_known'):
            rr=[r for r in rows if r['witness']==name and r['record']==name];assert all(r['review_priority']=='0' for r in rr),(name,rr)
            assert any(int(r['record_fuzzy_covered'])>=12 for r in rr),(name,rr)
        assert all(r['record_exact_covered']=='0' for r in rows if r['witness']=='near_known')
        assert all(r['review_priority']=='0' for r in rows if r['witness']=='rivals')
        assert any(r['review_priority']=='1' for r in rows if r['witness']=='note') # machine cannot tell a note from an addition

if __name__=='__main__': fixture()
