"""Locate repeated passages in the original-language inventory without using titles of targets."""
from collections import Counter,defaultdict
from bisect import bisect_right
from pathlib import Path
import sys,json,argparse,hashlib
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'verse-spans'))
from locate import qa,records,paragraphs,tokens,GROUP


ROYAL='BB00079 BB00187 BB00224 BB00229 BB00262 BB00647 BH00021 BH00038 BH00259 BH00347 BH00662 BH01042 BH01120'.split()
EXTRA=['BH00457','QA17','QA96','QA101','BH08663']
D=24


def data(root):
    for k,meta,raw in records(root):
        if k=='BB00002':continue
        strings=[''.join(tokens(s)) for s in paragraphs(raw)]
        starts=[]
        n=0
        for v in strings:
            starts.append(n)
            n+=len(v)
        yield k,(''.join(strings),starts,1)
    for num,words,para in qa(root):
        starts=[]
        n=0
        for t,j in zip(words,para):
            while len(starts)<=j-para[0]:starts.append(n)
            n+=len(t)
        yield 'QA'+str(num),(''.join(words),starts,para[0])


def save(name,d,write):
    p=HERE/name
    b=(json.dumps(d,sort_keys=True,indent=1,ensure_ascii=False)+'\n').encode()
    if write:p.write_bytes(b)
    if p.read_bytes()!=b:raise ValueError(name+' differs')
    print(name,hashlib.sha256(b).hexdigest(),flush=True)


def loc(row,i):
    return bisect_right(row[1],i)+row[2]-1


def index(texts,keys):
    source=defaultdict(list)
    for k in keys:
        s=texts[k][0]
        raw={}
        for i in range(len(s)-D+1):
            g=s[i:i+D]
            raw[g]=None if g in raw else i
        for g,i in raw.items():
            if i is not None:source[g].append((k,i))
    seen=defaultdict(dict)
    for k,(t,_,_) in texts.items():
        for j in range(len(t)-D+1):
            g=t[j:j+D]
            if g not in source:continue
            group=seen[g]
            if len(group)<=6:group[k]=None if k in group else j
    hits=defaultdict(list)
    for g,ds in seen.items():
        if len(ds)>6:continue
        for k,i in source[g]:
            for m,j in ds.items():
                if k==m or j is None:continue
                if k.startswith('QA') and not m.startswith('QA'):continue
                hits[k,m].append((i,j))
    return hits


def extend(x,y,seeds):
    ends={}
    spans=[]
    for i,j in sorted(seeds):
        if ends.get(i-j,-1)>=i+D:continue
        lo=i
        while lo>0 and j-i+lo>0 and x[lo-1]==y[j-i+lo-1]:lo-=1
        hi=i+D
        while hi<len(x) and j-i+hi<len(y) and x[hi]==y[j-i+hi]:hi+=1
        spans.append((lo,j-i+lo,hi-lo))
        ends[i-j]=hi
    return sorted(spans)


def chain(spans,reverse=False):
    best=[]
    for h,(i,j,l) in enumerate(spans):
        score,path=0,[]
        for z,(a,b,k) in enumerate(spans[:h]):
            gap=b-j-l if reverse else j-b-k
            if not 0<=i-a-k<=500 or not 0<=gap<=500:continue
            if best[z][0]>score:score,path=best[z]
        best.append((score+l,path+[(i,j,l)]))
    return max(best,key=lambda x:x[0],default=(0,[]))


def compare(x,y,seeds):
    spans=extend(x[0],y[0],seeds)
    n,p=chain(spans)
    if n<120:return
    rev,_=chain(spans,True)
    gaps=[(u-i-l,v-j-l) for (i,j,l),(u,v,h) in zip(p,p[1:])]
    a=sum(g[0] for g in gaps)
    b=sum(g[1] for g in gaps)
    changes=sum(min(g)>=15 for g in gaps)
    varied=len(p)>=4 and n>=180 and min(a,b)>=100 and changes>=2
    return dict(cover=n,reverse=rev,gaps=[a,b],substantial=changes,sizes=[len(x[0]),len(y[0])],
                spans=[[i+1,j+1,l,loc(x,i),loc(y,j)] for i,j,l in p],
                varied=varied,half=2*(n+b)>=len(y[0]),flag=varied and 2*(n+b)>=len(y[0]))


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('collection',type=Path)
    p.add_argument('--write',action='store_true')
    return p.parse_args()


def run(root,write):
    texts=dict(data(root))
    hits=index(texts,ROYAL+EXTRA)
    rows=[]
    for (k,m),seeds in hits.items():
        r=compare(texts[k],texts[m],seeds)
        if r:
            rows.append(dict(source=k,target=m,same_family=GROUP.get(k,k)==GROUP.get(m,m),**r))
    rows.sort(key=lambda t:(t['source'],-t['cover'],t['target']))
    print(len(texts),len(hits),len(rows),sum(r['flag'] for r in rows))
    save('addresses.json',dict(units=len(texts),candidates=len(hits),rows=rows),write)


if __name__=='__main__':
    a=cli()
    run(a.collection,a.write)
