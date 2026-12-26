"""Test continuation of successive pairs.
python3 -B mirror.py RAW OUT
"""
from collections import Counter,defaultdict
from itertools import permutations,combinations
from math import comb
from pathlib import Path
import sys
from diagnose import route,data,write,SECOND,ORIGINAL

ORDER=[''.join(map(str,o)) for o in permutations([1,2,3])]
KINDS={'123':'continue','312':'left_mirror','231':'right_mirror'}
LIMIT=6


def candidates(p,lex,ban):
    for q in p:
        for k in range(len(q.names)-2):
            forms=q.names[k:k+3]
            if any(len(lex.rows_of[x])!=1 for x in forms):continue
            if any(i*lex.V+j in ban or j*lex.V+i in ban for i,j in combinations(forms,2)):continue
            r=[lex.rows_of[x][0]+1 for x in forms]
            a,b,c=sorted(r)
            if not (1<=b-a<=LIMIT and 1<=c-b<=LIMIT):continue
            order=''.join(str([a,b,c].index(x)+1) for x in r)
            yield dict(group='speech' if q.speech else 'other',id=q.ref['work'],family=q.family,
                       paragraph=q.original,first=q.at[k]+1,second=q.at[k+1]+1,third=q.at[k+2]+1,
                       word1=lex.form[forms[0]],word2=lex.form[forms[1]],word3=lex.form[forms[2]],
                       row1=r[0],row2=r[1],row3=r[2],order=order,vote=KINDS.get(order,'outside'),
                       triple=' '.join(map(str,[a,b,c])))


def choose(pool,all_six=False):
    families=set()
    triples=set()
    votes=[]
    for r in pool:
        if not all_six and r['vote']=='outside':continue
        f=r['family']
        if f in families:continue
        families.add(f)
        if r['triple'] in triples:continue
        triples.add(r['triple'])
        votes.append(r)
    return votes


def binom(n,x,den):
    return sum(comb(n,i)*(den-1)**(n-i) for i in range(x,n+1))/den**n


def assess(raw,author):
    lex,p,m=data(raw,author)
    form={f:i for i,f in enumerate(lex.form)}
    ban=set()
    for tradition in (ORIGINAL,SECOND):
        old=[form.get(w) for w in route.fold(tradition).split()]
        ban.update(a*lex.V+b for k,a in enumerate(old) for b in old[k+1:k+4] if None not in (a,b))
    out=[]
    rawvotes=[]
    for group in ['other','speech']:
        pool=list(candidates((q for q in p if q.speech==(group=='speech')),lex,ban))
        original={}
        for ordering in ('input','catalogue','backwards'):
            pool1=pool if ordering=='input' else (sorted(pool,key=lambda r:r['id']) if ordering=='catalogue' else pool[::-1])
            for all_six in [False,True]:
                v=choose(pool1,all_six)
                if ordering=='input':original[all_six]={id(r) for r in v}
                counts=Counter(z['order'] for z in v)
                n=len(v)
                x=counts['123']
                out.append(dict(author=author,group=group,ordering=ordering,
                           test='all_six' if all_six else 'continuation',
                           raw=len(pool),eligible=sum(all_six or r['vote']!='outside' for r in pool),n=n,
                           **{'n_'+order:counts[order] for order in ORDER},
                           pass_size=int(n>=40),coin=round(binom(n,x,2),8) if n and not all_six else '',
                           uniform_reference=round(binom(n,x,6 if all_six else 3),8) if n else ''))
        for r in pool:
            rawvotes.append(dict(**r,chosen=int(id(r) in original[False]),all_orders=int(id(r) in original[True])))
    return out,rawvotes


def main(raw,out):
    a=[];b=[]
    for author in ('BH','AB'):
        x,y=assess(raw,author)
        a+=x;b+=y
    for name,table in [('mirror',a),('trios',b)]:
        write(out/(name+'.csv'),' '.join(table[0]),table)
    for r in a:
        if r['ordering']=='input':print(*r.values())


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
