"""Check the exact scores, then compare them to order- and formula-preserving controls.
c++ -O3 -std=c++17 resample.cpp -o /tmp/route-resample
python3 -B simulate.py RAW OUT /tmp/route-resample [DRAWS REDEALS [BH|enumeration|AB|Paris]]
All inputs to the C++ engine are numbers. No source words are exported.
"""
from collections import defaultdict,Counter
from pathlib import Path
import csv,sys,statistics as stats,subprocess,io
from diagnose import data,total,route,write,trace

STYLES={0:'actual',-1:'reverse',1:'within_19',2:'blocks_2',3:'blocks_3',4:'rotate_19',
        5:'usage',6:'pivot',7:'anchored_phrases'}
COLUMNS=('score','three','four','pair_limit','distinct_four','families_four','positives_four','moved')


def numeric(lex,p,m):
    out=io.StringIO()
    def add(*items):print(*items,file=out)
    fam={f:i for i,f in enumerate(sorted({q.family for q in p}))}
    add(lex.V,len(fam),len(p))
    for rr in lex.rows_of+[[]]:add(len(rr),*rr)
    add(len(lex.blocked),*sorted(lex.blocked))
    for pair,miss,worth in m:
        add(*worth)
        add(*miss)
        add(len(pair))
        for x in sorted(pair):add(x,pair[x])
    for q in p:
        add(q.no,int(not q.speech),q.half,fam[q.family],int(q.ref['lang']=='fa'),len(q.names),
            *q.names,*q.gaps,*q.disc)
    return out.getvalue()


def exhaust(q,lex,m,reverse=False):
    """Enumerate all subsequences. This does not use the dynamic recurrence."""
    value=[0.,0.,0.]
    examples=[None]*3
    distinct=set()
    worth=m[q.half][2]
    def go(z,bits):
        r,k=z[-1]
        penalized=bits-2*(len(q.names)-k-1)
        if len(z)==4:distinct.add(tuple(q.names[i] for _,i in z))
        for t in range(min(3,len(z)-1)):
            if penalized>value[t]:
                value[t]=penalized
                examples[t]=z
        for i in range(k+1,min(len(q.names),k+route.LOOK+1)):
            if q.names[k]*lex.V+q.names[i] in lex.blocked:continue
            for a in lex.rows_of[q.names[i]]:
                step=(r-a if reverse else a-r)
                if 1<=step<=route.STEP:
                    go(z+[(a,i)],bits+worth[a]-q.disc[i]-step-2*(i-k-1))
    for k,f in enumerate(q.names):
        for r in lex.rows_of[f]:go([(r,k)],-2*k)
    return value,examples,distinct


def validate(lex,p,m,audit,draws):
    assert len(audit)==len(p)
    output=[]
    for style in (0,-1):
        rev=style==-1
        order=list(range(route.ROWS))[::-1 if rev else 1]
        for g in range(2):
            group=[q for q in p if int(not q.speech)==g]
            vals=[{} for _ in range(3)]
            counts=set()
            credit=defaultdict(float)
            fam=set()
            n4=0
            for q in group:
                v,paths,d=exhaust(q,lex,m,rev)
                ref,end=route.route(q.names,q.disc,m[q.half][2],order,lex)
                assert abs(v[0]-ref)<1e-7
                if not rev:assert all(abs(x-y)<1e-7 for x,y in zip(audit[q.no],v,strict=True))
                chosen=trace(end)
                for (r,k),(t,j) in zip(chosen,chosen[1:]):
                    link=(q.names[k],q.names[j])
                    credit[link]=max(credit[link],m[q.half][2][t]-q.disc[j]-abs(t-r))
                counts.update(d)
                for col,b in enumerate(v):vals[col][q.no]=b
                if v[2]>0:
                    fam.add(q.family)
                    n4+=1
                    w=paths[2]
                    output.append(dict(test=STYLES[style],group=['speech','other'][g],id=q.ref['work'],
                       family=q.family,half=q.half,paragraph=q.original,words=' '.join(str(q.at[j]+1) for r,j in w),
                       rows=' '.join(str(r+1) for r,j in w),names=' '.join(lex.form[q.names[j]] for r,j in w),
                       score=round(v[2],6)))
            check=[total(group,x) for x in vals]+[sum(credit.values()),len(counts),len(fam),n4,0]
            for j,c in enumerate(check):
                y=draws[style,g,2,j]
                assert len(y)==1 and abs(c-y[0])<1e-7,(style,g,j,c,y)
    return output


def overall(draws):
    result=[]
    for (style,g,h,j),vec in sorted(draws.items()):
        if style<=0:continue
        t=draws[0,g,h,j][0]
        r=draws[-1,g,h,j][0]
        tail=sum(x>=t-1e-9 for x in vec)
        result.append(dict(group=['speech','other'][g],half=['0','1','both'][h],
                 comparator=STYLES[style],metric=COLUMNS[j],observed=round(t,6),reverse=round(r,6),
                 draws=len(vec),mean=round(stats.fmean(vec),6),sd=round(stats.pstdev(vec),6),
                 at_least=tail,p=round((1+tail)/(1+len(vec)),7) if j!=7 else ''))
    return result


def main(raw,out,binary,n=9999,k=1999,mode='BH'):
    lex,p,m=data(Path(raw),mode)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    wire=numeric(lex,p,m)
    proc=subprocess.run([str(Path(binary).resolve()),str(n),str(k)],input=wire,
                        stdout=subprocess.PIPE,text=True,check=True)
    draws=defaultdict(list)
    audit={}
    for row in csv.reader(io.StringIO(proc.stdout)):
        if row[0]=='audit':
            audit[int(row[1])]=list(map(float,row[2:]))
            continue
        style,d,g,h=map(int,row[:4])
        assert len(row)==len(COLUMNS)+4
        for j,s in enumerate(row[4:]):
            vec=draws[style,g,h,j]
            assert len(vec)==d
            vec.append(float(s))
    assert len(draws)==len(STYLES)*6*len(COLUMNS)
    for (style,g,h,j),vec in draws.items():
        assert len(vec)==(1 if style<=0 else int(n if style<=4 else k))
    four=validate(lex,p,m,audit,draws)
    write(out/(mode+'-four.csv'),'test group id family half paragraph words rows names score',four)
    tests=overall(draws)
    write(out/(mode+'-checks.csv'),' '.join(tests[0]),tests)
    for r in tests:
        if r['group']=='other' and r['half']=='both' and r['metric'] in ('score','four'):
            print(*r.values())


if __name__=='__main__':main(*sys.argv[1:])
