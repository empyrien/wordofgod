"""Find cut addresses from prompts only. python3 -B cue.py RAW PREP PAGE_SEEK OUT"""
from page_words import letters,read,Path,write,docs,locate,sys,defaultdict
from itertools import groupby
import re

OLD={('BH00009',130),('BH00028',40)}
START={19:273,32:244}
PERSIAN={letters(w)for w in 'که از را است در این آن به بر تو'.split()}

def series(raw):
    for row in read(raw/'catalog.csv'):
        if all(re.search(f'INBA{v}:[0-9]+(?:-[0-9]+)?[a-z]*x',row['Manuscripts'])for v in START):
            yield row['PIN']


def grams(words):
    return [tuple(words[j:j+8])for j in range(len(words)-7)]


def offered(raw):
    ids=set(series(raw))
    assert ids=={'BH00009','BH00022','BH00028','BH00089','BH00391','BH02890'}
    pairs={}
    for h,lines in groupby((s for s in(raw/'forms.tsv').open() if s[:7]in ids),lambda s:s[:7]):
        ps=[(int(n),[x for t in w if (x:=letters(t))])for _,n,*w in map(str.split,lines)]
        for (i,x),(j,y)in zip(ps,ps[1:]):
            if x and y and x[-1]in ('قل','وقل') and y[0]in ('الهي','اللهم'):
                pairs[h,i]=(j,x,y)
    assert OLD<=pairs.keys()
    left=set();right=set()
    for pair in OLD:
        _,x,y=pairs[pair]
        left.update(grams(x));right.update(grams(y))
    seen=[];bank={}
    for (h,i),(j,x,y)in sorted(pairs.items()):
        u,v=''.join(x),''.join(y)
        a,b=grams(x),grams(y)
        ha,hb=sum(q in left for q in a),sum(q in right for q in b)
        dup=(a and 10*ha>=3*len(a))or(b and 10*hb>=3*len(b))
        case=f'{h}-{i}'
        why=('example'if (h,i)in OLD else 'skip'if j!=i+1 else 'short'if len(u)<50 or len(v)<80
             else 'similar'if dup else 'keep')
        seen.append(dict(id=case,work=h,para=i,next=j,prompt=len(u),prayer=len(v),plain=int(x[-1]=='قل'),
                         persian=int(bool(set(x)&PERSIAN)),g_1=len(a),g_2=len(b),hit_1=ha,hit_2=hb,why=why))
        if why=='keep':
            left.update(a);right.update(b)
            bank[case]=u,y
    return seen,bank


def volumes(prep):
    for v,doc in docs(prep,START):
        for zone,sub in [('all',doc),('early',[r for r in doc if 0<r[0]<START[v]])]:
            yield v,zone,sub


def search(prep,prog,bank):
    rows=[]
    prompts={k:u for k,(u,_)in bank.items()}
    for v,zone,sub in volumes(prep):
        n=sum(len(x)for _,_,x in sub)
        for z in locate(prog,sub,prompts):
            strong=int(z['edit']*100<=15*z['n']and z['end']*100<=95*n)
            rows.append(dict(zone=zone,volume=v,total=n,gate=strong,**z))
    return rows


def run(raw,prep,prog,out):
    seen,bank=offered(raw)
    write(out/'page-cues.csv',seen)
    print(len(seen),len(bank))
    if bank:
        rows=search(prep,prog,bank)
        write(out/'page-cue-positions.csv',rows)
        for r in rows:
            if r['gate']:print(r['zone'],r['volume'],r['pin'],r['ratio'],r['first'],r['last'])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
