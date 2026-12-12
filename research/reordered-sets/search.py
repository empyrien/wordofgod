"""Search unmodified PI word order. Requires a compiled tables.cpp."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from array import array
from itertools import permutations,product
from bisect import bisect_right
from functools import lru_cache
import sys,json,subprocess,argparse,csv,math
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,normalize,paragraphs
sys.path.insert(0,str(HERE.parent/'letter-streams'))
from read import series
GROUP={r['pin']:r['main'] for r in csv.DictReader((HERE.parent/'text-families/components.csv').open())}
LABELS=['orders','square','chain','chain-self','pairs','pairs-self']
MODES=['word','bare','first','last']


def discovery(k):
    return sha256(('orders/'+GROUP[k]).encode()).digest()[0]<205


def scan(exe,streams):
    a=array('i')
    assert a.itemsize==4
    for s in streams:
        a.append(len(s))
        a.extend(s)
    raw=subprocess.run([str(exe)],input=a.tobytes(),capture_output=True,check=True)
    items=array('i')
    items.frombytes(raw.stdout)
    pos=0
    for s in streams:
        limit=pos+1+3*items[pos]
        yield [tuple(items[i:i+3]) for i in range(pos+1,limit,3)]
        pos=limit
    assert pos==len(items)


def validate(exe):
    s=list(range(1,5))
    orders=[list(sum(permutations(s[:k]),())) for k in [3,4]]
    squares=[[1+(x+y)%k for y in range(k) for x in range(k)] for k in [4,5,19]]
    pairs=[[z for x in s for y in s if allow or x!=y for z in (x,y)] for allow in (False,True)]
    chain=[]
    for allow in (False,True):
        adj={x:[y for y in s if allow or x!=y] for x in s}
        path=[1]; rev=[]
        while path:
            if adj[path[-1]]:path.append(adj[path[-1]].pop())
            else:rev.append(path.pop())
        chain.append(rev)
    vals=orders+squares+pairs+chain
    exp=[(0,3,0),(0,4,0),(0,4,1),(0,5,1),(0,19,1),(0,4,4),(0,4,5),(0,4,2),(0,4,3)]
    for txt,want in zip(vals,exp):
        a,b,c,d=scan(exe,[txt,txt[:-1],txt[:-1]+[0],[0]+txt+[0]])
        assert want in a and want not in b and want not in c
        assert (1,*want[1:]) in d
    assert list(scan(exe,[s*4]))==[[]]


@lru_cache(maxsize=220000)
def form(w):
    for p in ('وال','فال','ال'):
        if w.startswith(p) and len(w)>=len(p)+2:
            return w[len(p):]
    return w


def streams(k,raw):
    ps=[normalize(t).split() for t in paragraphs(raw)]
    ix=list(enumerate(w for v in ps for w in v))
    ends=[0]
    for v in ps:ends.append(ends[-1]+len(v))
    def lists():
        yield 'all','-',ix
        yield 'long','-',[(i,w) for i,w in ix if len(w)>=3]
        yield from series(ps)
        # read.series requires 14 occurrences. Include the 13-slot minimum
        # needed for a path over the twelve non-self ordered pairs.
        w=[s for i,s in ix]
        if len(ps)==13:
            for i,side in [(0,'start'),(-1,'end')]:
                yield '¶',side,[(ends[j]+(i%len(v)),v[i]) if v else (-1,'') for j,v in enumerate(ps)]
        for size in (1,2,3):
            inv=defaultdict(list)
            for j,key in enumerate(zip(*(w[t:] for t in range(size)))):
                inv[key].append(j)
            for key,places in inv.items():
                if len(places)!=13:continue
                for shift,side in [(size,'after'),(-1,'before')]:
                    yield ' '.join(key),side,[(j+shift,w[j+shift]) if 0<=j+shift<len(w)
                                                else (-1,'') for j in places]
    for marker,side,v in lists():
        if len(v)<13:continue
        for mode in MODES:
            if mode=='word':terms=[w for _,w in v]
            if mode=='bare':terms=[form(w) for _,w in v]
            if mode=='first':terms=[w[:1] for _,w in v]
            if mode=='last':terms=[w[-1:] for _,w in v]
            ids={'':0}
            yield (k,ends,marker,side,v,mode,terms),[ids.setdefault(w,len(ids)) for w in terms]


def flush(batch,exe,output):
    for (data,items),matches in zip(batch,scan(exe,[x[1] for x in batch])):
        if not matches:continue
        k,ends,marker,side,v,mode,terms=data
        for i,m,kind in matches:
            n=[m*math.factorial(m),m*m,m*(m-1)+1,m*m+1,2*m*(m-1),2*m*m][kind]
            loc=[z+1 for z,_ in v[i:i+n]]
            assert min(loc)>0
            symbols=terms[i:i+n]
            assert len(set(symbols))==m
            # Recheck using distinct tuples and sets, independently of integer masks.
            if kind==0:assert len(set(zip(*[iter(symbols)]*m)))==math.factorial(m) and all(
                len(set(row))==m for row in zip(*[iter(symbols)]*m))
            if kind==1:assert all(len(set(symbols[x:x+m]))==len(set(symbols[x//m::m]))==m for x in range(0,n,m))
            if kind>=2:
                step=1 if kind<4 else 2
                assert set(zip(symbols[::step],symbols[1::step]))=={
                    (a,b) for a,b in product(symbols,repeat=2) if a!=b or kind%2}
            output.append(dict(pin=k,paragraph=bisect_right(ends,loc[0]-1),marker=marker,side=side,
                               mode=mode,start=i+1,kind=LABELS[kind],size=m,positions=loc,
                               symbols=symbols))


def run(folder,exe,part):
    counts=defaultdict(Counter);batch=[];output=[];total=0
    validate(exe)
    for k,_,raw in records(folder):
        if discovery(k)!=(part=='discovery'):continue
        c=counts[k[:2]]
        c['records']+=1
        for data,s in streams(k,raw):
            c['lists']+=1
            c['symbols']+=len(s)
            batch.append((data,s))
            total+=len(s)
            if total>=300000 or len(batch)>=6000:
                flush(batch,exe,output)
                batch=[];total=0
    if batch:flush(batch,exe,output)
    output.sort(key=lambda r:(r['pin'],r['positions'],r['mode'],r['kind'],r['marker'],r['side']))
    print(counts,len(output),Counter((v['pin'][:2],v['kind'],v['size']) for v in output))
    return dict(part=part,counts=counts,hits=output)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('collection',type=Path)
    cli.add_argument('executable',type=Path)
    cli.add_argument('part',choices=['discovery','reserve'])
    cli.add_argument('--create',action='store_true')
    a=cli.parse_args()
    result=run(a.collection,a.executable.resolve(),a.part)
    dest=HERE/(a.part+'.json')
    if a.create:
        with dest.open('x',encoding='utf8') as fp:
            fp.write(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    else:
        assert json.loads(dest.read_text())==result
