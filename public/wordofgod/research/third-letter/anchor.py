"""Give exact Qur’án coordinates without redistributing a modern transcription."""
import sys,json,re,html
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import quran,GROUP,records,paragraphs,tokens,sk

@lru_cache(maxsize=250000)
def fold(w):
    return sk(w[1:] if w.startswith('و') and len(w)>1 else w)

def letters(path):
    s=Path(path).read_text()
    # WordPress headers can change at each retrieval.
    s=s[s.index('المكتوب الاول'):].split('<div id="jp-post-flair"')[0]
    parts=re.split(r'المكتوب [^<\n]{1,26}<br\s*/?>',s)
    if len(parts)!=16:raise ValueError(len(parts))
    return {i:tokens(html.unescape(re.sub(r'<[^>]*>',' ',p))) for i,p in enumerate(parts[1:],1)}

def index(q):
    unique={};trigrams=set()
    for ref,w in q.items():
        t=tuple(map(fold,w))
        trigrams.update(t[i:i+3] for i in range(len(t)-2))
        for i in range(len(t)-3):
            v=t[i:i+4]
            unique[v]=None if v in unique else (*ref,i+1)
    return unique,trigrams

def hits(w,idx):
    t=list(map(fold,w))
    return [(i,v) for i in range(len(t)-3) if (v:=idx.get(tuple(t[i:i+4])))]

def independent(a,b):
    return a[:2]!=b[:2] or abs(a[2]-b[2])>=4

def triple_keys(xs):
    for i,(x,a) in enumerate(xs):
        for j in range(i+1,len(xs)):
            y,b=xs[j]
            if y-x>120:break
            if y-x<4 or not independent(a,b):continue
            for u in range(j+1,len(xs)):
                z,c=xs[u]
                if z-x>120:break
                if z-y<4 or not independent(a,c) or not independent(b,c):continue
                if a[0]==b[0]==c[0]:continue
                yield a,b,c,i,j,u
                break

def source(v,q):
    w=letters(v)
    idx,_=index(q)
    loc={i:hits(s,idx) for i,s in w.items()}
    d={str(i):dict(tokens=len(w[i]),normalized_sha256=sha256(' '.join(w[i]).encode()).hexdigest(),anchors=[[z+1,*a] for z,a in xs]) for i,xs in loc.items()}
    return d,loc,idx

def prefix(f,loc,idx):
    target=defaultdict(list)
    for n,s in loc.items():
        for a,b,c,i,j,u in triple_keys(s):
            prev=next((e for _,e in reversed(s[:i]) if all(independent(e,t) for t in (a,b,c))),None)
            after=next((e for _,e in s[u+1:] if all(independent(e,t) for t in (a,b,c))),None)
            target[a,b].append([n,list(c),list(prev) if prev else None,list(after) if after else None])
    stats=Counter();out=[]
    for k,m,raw in records(f):
        stats[k[:2]]+=1
        ps=[tokens(p) for p in paragraphs(raw)]
        w=[x for p in ps for x in p]
        h=hits(w,idx)
        stats[k[:2]+'_hits']+=len(h)
        for i,(x,a) in enumerate(h):
            for j in range(i+1,len(h)):
                y,b=h[j]
                if y-x>120:break
                if y-x<4:continue
                if (a,b) in target:
                    for branch in target[a,b]:
                        out.append([k,x+1,y+1,list(a),list(b),*branch,GROUP[k]==GROUP['BH00047']])
    return dict(stats=dict(stats),pairs=len(target),forecasts=sorted(out))

def write(tag,d):
    path=HERE/(tag+'.json')
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert d==json.loads(path.read_text())

if __name__=='__main__':
    q=quran(sys.argv[2])
    d,loc,idx=source(sys.argv[3],q)
    write('letters',d)
    for n,s in loc.items():
        def show(v):
            a,b,i=v
            return f'{a}.{b}.'+str(i)+' '+' '.join(q[a,b][i-1:i+3])
        print(n,len(s),[show(v) for _,v in (s[:1]+s[-1:])])
    if '--anchors-only' not in sys.argv:
        r=prefix(Path(sys.argv[1]),loc,idx);print(r['stats'],r['pairs'],len(r['forecasts']))
        write('prefixes',r)
