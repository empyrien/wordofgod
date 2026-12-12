"""Locate Qur'ánic frames without indexing their central answer."""
from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
from itertools import groupby
import csv,json,re,sys
from functools import lru_cache

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import normalize,records,paragraphs

GROUP={r['pin']:r['main'] for r in csv.DictReader((HERE.parent/'text-families/components.csv').open())}
QHASH='d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4'


def dev(k):
    group=GROUP[k]
    return group.startswith('BB') or sha256(('qwindow/'+group).encode()).digest()[0]<128


@lru_cache(maxsize=250000)
def sk(t):
    t=t.replace('ؤ','و').replace('ئ','ي')
    return t if len(t)<3 else t[0]+t[1:-1].replace('ا','')+t[-1]


def tokens(s):
    return re.sub(r'(?<!\S)([وف]) (?=\S)',r'\1',normalize(s.replace('ۥ','').replace('ۦ',''))).split()


def corpus(folder,train):
    for k,metadata,raw in records(folder):
        if dev(k)!=train:continue
        parts=[tokens(s) for s in paragraphs(raw)]
        yield k,[w for v in parts for w in v],[i for i,v in enumerate(parts,1) for _ in v]


def quran(path):
    blob=Path(path).read_bytes()
    assert sha256(blob).hexdigest()==QHASH
    q={(s['id'],v['id']):tokens(v['text']) for s in json.loads(blob) for v in s['verses']}
    assert len(q)==6236
    return q


def index(q):
    anchors, mid={},{}
    for ref,w in q.items():
        t=tuple(map(sk,w))
        for j in range(len(t)-3):
            g=t[j:j+4]
            if sum(map(len,g))>=13:
                anchors[g]=(ref,j) if g not in anchors else None
            if j+4<len(t):
                m=t[j:j+2]+t[j+3:j+5]
                if sum(map(len,m))>=13:
                    mid[m]=(ref,j+2) if m not in mid else None
    return ({g:v for g,v in a.items() if v} for a in (anchors,mid))


def frames(tokens,q,A,M):
    # Anchors must be unique across all positions, even within one source verse.
    t=tuple(map(sk,tokens))
    hits=[]
    for i in range(len(t)-3):
        a=A.get(t[i:i+4])
        if a:
            ref,j=a
            hits.append((i,ref,j))
            if i+4<len(t) and j+4<len(q[ref]):
                yield 'after', i+4, ref, j+4
        if i+4<len(t):
            m=M.get(t[i:i+2]+t[i+3:i+5])
            if m:yield 'inside',i+2,*m
    # Last and first hits fix both ends, including where several adjacent
    # windows cover one quotation. Discard overlaps at a change of reference.
    for (x,(s,u),j),(y,(z,v),l) in zip(hits,hits[1:]):
        if s==z and 2<=v-u<=9 and 12<=y-x-4<=200:
            yield 'between', x+4, (s,u,v), y


def exploratory(folder,path):
    q=quran(path)
    A,M=index(q)
    out=defaultdict(Counter)
    examples=defaultdict(list)
    tweaks=defaultdict(Counter)
    for k,w,p in corpus(folder,True):
        for kind,i,r,j in frames(w,q,A,M):
            key=k[:2],kind
            out[key]['all']+=1
            if kind=='between':
                s,a,b=r
                middle=[x for u in range(a+1,b) for x in q[s,u]]
                out[key]['overlap']+=len(set(middle)&set(w[i:j]))
                examples[key].append([k,p[i],i+1,r,j-i])
            else:
                x,y=q[r][j],w[i]
                if x==y:out[key]['exact']+=1
                elif sk(x)==sk(y):out[key]['spelling']+=1
                else:tweaks[key][x,y]+=1
    for key,val in sorted(out.items()):
        print(key,val)
        if key[1]=='between':
            print(Counter(r[0] for r in examples[key]).most_common(12))
        else:print(tweaks[key].most_common(8))


if __name__=='__main__':exploratory(Path(sys.argv[1]),sys.argv[2])
