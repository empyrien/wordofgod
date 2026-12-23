"""Follow lineage-plan.md using a pinned Arabic source, BB00012 and a collation of the print.

Run: python3 -B research/opus-third/lineage.py COLLECTION MAJLISI OUT
MAJLISI is an uncompressed ET05 from ../points-and-direction/earlier.json.
All positions in verse refer to the local line key, not the original page numbering.
"""
import csv
import hashlib
import itertools
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
import study as s
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'all-records'))
import inclusion


# start, length in decoded Unicode code points, lengths of the second halves up to and including each rhyme
REFS={'main':(25125951,1012,[5,4,5,4,3,4,3,4,3,5,4,5,4,3,4,4,4,5,4,4]),'addition':(25187257,581,[4,4,4,5,4,4,4,4,6,6,4,5])}

def earlier(here,path):
    prove=json.loads((here.parent/'points-and-direction'/'earlier.json').read_text())['ET05']
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==prove['sha256']
    doc=data.decode('utf-8')
    assert [m.start() for m in re.finditer('كفر القوم',doc)]==[16097230,17885955,18770759,25125951,25187187]
    out={}
    for label,(start,length,sizes) in REFS.items():
        parts=re.sub(r'PageV45P047|ms14947|\(1\)|#|~~',' ',doc[start:start+length]).split('*')
        assert len(parts)==len(sizes)+1
        a=parts[0].split()
        seq={}
        for i,(b,n) in enumerate(zip(parts[1:],sizes),1):
            w=b.split()
            seq[i]=[' '.join(a),' '.join(w[:n])]
            a=w[n:]
        assert not a
        out[label]=seq
    return out

def words(text):
    return [v for w in s.normalize(text).split() if (v:=s.match_key(w)[0])]


def sha(xs):
    return hashlib.sha256(' '.join(xs).encode('utf8')).hexdigest()


def later(collection):
    entry=next(dict(p) for i,f,p in inclusion.readings(collection) if i=='BB00012')
    paragraphs={}
    for i in range(171,184):
        text=entry[i]
        if i==171:
            text=text[text.index("كفر"):]
        if i==183:
            text=text[:text.index("يا قوم")]
        p=words(text)
        if i==171:
            assert p[20]==p[-1]=='ع'
            p=p[:20]+p[21:-1]  # Isolated post-verse marks
        paragraphs[i]=p
    views={'pi':defaultdict(list),'print':defaultdict(list)}
    with (HERE/'verse-key.csv').open() as f:
        for d in csv.DictReader(f):
            j,h,i,n=map(int,(d['slot'],d['half'],d['paragraph'],d['n_pi']))
            b,paragraphs[i]=paragraphs[i][:n],paragraphs[i][n:]
            assert sha(b)==d['pi_sha256']
            a=b.copy()
            for start,count,put in reversed(json.loads(d['print_changes'])):
                a[start-1:start-1+count]=put.split()
            assert sha(a)==d['print_sha256']
            for label,group in [('pi',b),('print',a)]:
                views[label][j].append(group)
                assert len(views[label][j])==h
    assert not any(paragraphs.values())
    for j,t in {4:'ثم قالوا بعد امر صغروا|فاعرضوا من التقاء الشبهتين',
                5:'ما باهل من اناس رذل|اجمعوا للرد نور الاولين',
                38:'ذهب من ذهب في ذهب|و انا الفارق بين الذهبين'}.items():
        views['print'][j]=[words(z) for z in t.split('|')]
    assert len(views['print'])==62 and len(views['pi'])==59
    return {k:dict(sorted(v.items())) for k,v in views.items()}


def content(w):
    return w[2:] if w.startswith("ال") and len(w)>=5 else w


def fields(halves,mode):
    out=defaultdict(list)
    for h,ws in enumerate(halves,1):
        if mode=='last':
            if ws:
                out[(content(ws[-1]),)].append((h,len(ws)))
            continue
        section=ws[:-1] if mode=='inside' else ws
        items=[content(w) for w in section]
        for p,(l,r) in enumerate(zip(items,items[1:]),1):
            if min(len(l),len(r))>=3:
                out[l,r].append((h,p))
    return out


def pairs(left,right,mode):
    ax={i:fields(a,mode) for i,a in left.items()}
    bx={i:fields(a,mode) for i,a in right.items()}
    for i,x in ax.items():
        for j,y in bx.items():
            for k in sorted(x.keys()&y.keys()):
                for (h,u),(g,v) in itertools.product(x[k],y[k]):
                    yield i,j,h,u,g,v,' '.join(k)


def ordered(order,edges):
    # Update just once per earlier line, using its alternatives in descending target order.
    vals={}
    for i in order:
        for j in sorted(edges.get(i,()),reverse=True):
            prev=max((v for k,v in vals.items() if k<j),key=len,default=())
            if len(vals.get(j,()))<len(prev)+1:
                vals[j]=prev+((i,j),)
    return max(vals.values(),key=len,default=())


def maximum(edges):
    taken={}
    def augment(i,seen):
        for j in sorted(edges[i]):
            if j in seen:
                continue
            seen.add(j)
            if j not in taken or augment(taken[j],seen):
                taken[j]=i
                return True
        return False
    return sum(augment(i,set()) for i in edges)

def test(keys,edges,target,size):
    rng=random.Random(98455)
    blocks=[keys[i:i+size] for i in range(0,len(keys),size)]
    exact=math.factorial(len(blocks))<10000
    def sample():
        for _ in range(9999):
            z=blocks.copy()
            rng.shuffle(z)
            yield z
    dist=Counter(len(ordered(itertools.chain.from_iterable(g),edges))
                 for g in (itertools.permutations(blocks) if exact else sample()))
    adj=int(not exact)
    p=(adj+sum(v for j,v in dist.items() if j>=target))/(adj+sum(dist.values()))
    return {"exact":exact,"p":p,"distribution":dict(sorted(dist.items()))}


def analyze(left,right,mode,exclude):
    edges=defaultdict(set)
    rowlist=[]
    for i,j,h,u,g,v,w in pairs(left,right,mode):
        keep=i not in exclude[0] and j not in exclude[1]
        if keep:
            edges[i].add(j)
        rowlist.append([i,j,h,u,g,v,w,int(keep)])
    keys=[i for i in left if i not in exclude[0]]
    chain=ordered(keys,edges)
    bound=maximum(edges)
    z={"earlier":len(keys),"later":len(set(right)-exclude[1]),"ordered":chain,
       "length":len(chain),"unconstrained":bound,"reverse":ordered(reversed(keys),edges),
       "edges":sum(map(len,edges.values()))}
    if mode!='last':
        z['single']=test(keys,edges,len(chain),1)
        z['blocks']=test(keys,edges,len(chain),3)
        z['pass']=len(chain)>=3 and max(z['single']['p'],z['blocks']['p'])<=.025
    return z,rowlist


def check():
    a={1:{1,2},2:{1},3:{2,3}}
    assert maximum(a)==3 and len(ordered(a,a))==2
    assert len(ordered([1],a))==1 and len(ordered([1,2],{1:{1},2:{1}}))==1
    assert not fields([['ابج','عن','زهر']],'all')
    assert not fields([['ابج','الزهر']],'inside')
    assert fields([['ابج','الزهر']],'all')=={('ابج','زهر'):[(1,1)]}
    assert test([1,2,3],{i:{i} for i in [1,2,3]},3,1)['p']==1/6
    assert test([1,2,3],{i:{i} for i in [1,2,3]},3,3)['p']==1


def main(collection,path,out):
    check()
    src=earlier(HERE,path)
    views=later(collection)
    out.mkdir(exist_ok=False,parents=True)
    stats={}
    with (out/'pairs.csv').open('w') as f:
        csvout=csv.writer(f,lineterminator='\n')
        csvout.writerow('earlier,later,mode,from_line,to_slot,from_half,from_key,to_half,to_key,shared,eligible'.split(','))
        for k,t in src.items():
            left={i:[words(u) for u in y] for i,y in t.items()}
            for v,b in views.items():
                for mode in ('inside','all','last'):
                    # Omit the opening, exposed lines 4/5 and two insecure printed divisions.
                    ex=({1} if k=='main' else set(),{1,4,5,19,48})
                    z,rows=analyze(left,b,mode,ex)
                    stats[k+' '+v+' '+mode]=z
                    csvout.writerows([[k,v,mode,*x] for x in rows])
                    print(k,v,mode,z['edges'],z['length'],z['unconstrained'],z['ordered'])
    (out/'tests.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
