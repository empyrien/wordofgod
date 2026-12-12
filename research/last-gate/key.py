"""Examine each of the 361 verses by position and search both original corpora."""
from collections import Counter,defaultdict
from pathlib import Path
import sys,re,json
from sources import HERE,records,paragraphs,normalize
FORM=re.compile(r'(?<!\S)قل الله (\S+) فوق(?= |$)')
START=re.compile(r'(?<!\S)بسم الله (ال\S+) \1(?= |$)')
END=re.compile(r'(?<!\S)انه كان (\S+ \S+ \S+)(?= |$)')
TARGET='الغناء العلي البهاء العلم العز'.split()
MORE='غني علا علو'.split()
EXTRA='يخلق ما يشاء بامره'
def chart(a):
    d={}
    for u in range(1,20):
        for g in range(1,20):
            i=46+20*(u-1)+g
            t=normalize(a[i-1])
            hits=list(FORM.finditer(t))
            assert len(hits)==1
            h=hits[0]
            words=t[h.start():].split()
            noun=words[6] if words[4:6] in (['كل','ذا'],['كل','ذي']) else ''
            d[u,g]=[i,h[1],noun,' '.join(words[-3:]),' '.join(words)]
    return d

def compare(a,d):
    heads=[(i,p) for i,p in enumerate(a,1) if p.startswith('[واحد')]
    rows=[]
    skip=[]
    for (i,p),(j,_) in zip(heads,heads[1:]+[(len(a)+1,'')]):
        ids=list(map(int,re.findall(r'\d+',p)))
        if len(ids)!=2 or tuple(ids) not in d:
            skip.append(i)
            continue
        t=normalize(' '.join(a[i:j-1]))
        b=START.search(t)
        e=END.search(t,b.end()) if b else None
        x=b[1][2:] if b else ''
        y=e[1] if e else ''
        other=[v[0] for v in d.values() if v[1]==x]
        q=d[tuple(ids)]
        rows.append([i,*ids,x,y,q[0],q[1],q[3],other])
    def score(du,dg,flip=False):
        v=[0,0,0]
        for _,u,g,x,y,*rest in rows:
            if flip:u,g=g,u
            a=d[1+(u-1+du)%19,1+(g-1+dg)%19]
            v[0]+=x==a[1]
            v[1]+=y==a[3]
            v[2]+=x==a[1] and y==a[3]
        return v
    add=Counter((r[1],r[2]) for r in rows)
    return dict(skipped=skip,rows=rows,with_name=sum(bool(r[3]) for r in rows),with_end=sum(bool(r[4]) for r in rows),
                distinct=len(add),repeated=[list(k)+[v] for k,v in sorted(add.items()) if v>1],
                main=score(0,0),gates=[score(0,i) for i in range(1,19)],units=[score(i,0) for i in range(1,19)],
                transpose=score(0,0,True))

def distance(s,t):
    last=list(range(len(t)+1))
    for i,x in enumerate(s):
        row=[i+1]
        for j,y in enumerate(t):
            row.append(min(row[j]+1,last[j+1]+1,last[j]+int(x!=y)))
        last=row
    return last[-1]

def match(f,d):
    lookup=defaultdict(list)
    for j,x,n,y,_ in d.values():lookup[x].append((j,y))
    beauty=[]
    stats=defaultdict(Counter)
    ext=[]
    wanted={v[1] for v in d.values() if v[2].removeprefix('ال') in [t[2:] for t in TARGET]+MORE}
    for k,_,b in records(f):
        if k=='BB00016':continue
        counts=stats[k[:2]]
        for i,p in enumerate(paragraphs(b),1):
            t=normalize(p)
            matches=list(FORM.finditer(t))
            for z,h in enumerate(matches):
                counts['openings']+=1
                x=h[1]
                if x not in lookup:continue
                counts['known_name']+=1
                w=t[h.start():matches[z+1].start() if z+1<len(matches) else len(t)].strip().split()
                if w[4:5]!=['كل']:continue
                counts['with_kull']+=1
                m=END.search(' '.join(w[:55]))
                y=m[1] if m else ''
                tail=m and ' '.join(w[:55])[:m.start()].strip().endswith(' '+EXTRA)
                right=[j for j,end in lookup[x] if y==end]
                counts['triplet']+=bool(right)
                counts['with_extra']+=bool(right and tail)
                if k!='BB00003' and x in wanted:
                    ext.append([k,i,x,y,bool(tail),right])
                if x=='اجمل' and m:
                    beauty.append((k,i,m.string[:m.end()]))
    def cut(v):
        w=v.split()
        j=w.index('سلطان') if 'سلطان' in w else -1
        return [w[2]]+w[5:7]+[w[j+1] if j>=0 else '']+w[-3:]
    ranks=[]
    for k,i,v in sorted(beauty):
        def calc(fn):
            result=sorted((distance(fn(v),fn(t)),j) for j,_,_,_,t in d.values())
            return [next(n for n,j in result if j==55),result[0][0],[j for n,j in result if n==result[0][0]],result[1][0]]
        ranks.append([k,i,calc(str.split),calc(cut)])
    return dict(stats=stats,targets=sorted(wanted),external=sorted(ext),beauty=ranks)

def analyze(f):
    a=paragraphs(next(records(f,'BB00016'))[2])
    d=chart(a)
    z=compare(paragraphs(next(records(f,'BB00003'))[2]),d)
    nouns={k:[v[0] for v in d.values() if v[2].removeprefix('ال')==k.removeprefix('ال')] for k in TARGET+MORE}
    return dict(chart=[[u,g,*v[:4]] for (u,g),v in d.items()],names=len({r[1] for r in d.values()}),
                unparsed_noun=[r[0] for r in d.values() if not r[2]],nouns=nouns,comparison=z,search=match(f,d))
if __name__=='__main__':
    assert distance('abc','abbc')==1 and distance('abc','adc')==1
    d=analyze(Path(sys.argv[1]))
    p=HERE/'key.json'
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert d==json.loads(p.read_text())
    print(d['names'],d['unparsed_noun'],d['nouns'])
    z=d['comparison']
    print('n',len(z['rows']),{k:v for k,v in z.items() if k!='rows'})
    print('misses',[(r[0],r[3],r[6],r[-1]) for r in z['rows'] if r[3] and r[3]!=r[6]][-23:])
    print([r for r in d['chart'] if r[2] in (215,216,227,234,241,242,259,414,403,424)])
    print(str(d['search'])[:1600])
