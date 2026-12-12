"""Create and score forecasts separately. No target answers are exported here."""
import argparse
from windows import HERE, Path, Counter, defaultdict, json, corpus, sk, index, quran, frames, GROUP, dev

def saved(file, value, create):
    p=HERE/file
    if create:
        with p.open('x',encoding='utf8') as h:
            h.write(json.dumps(value,ensure_ascii=False,indent=1)+'\n')
    elif json.loads(p.read_text(encoding='utf8'))!=value:
        raise ValueError('Changed output '+file)


def near(shape,w,i):
    return (sk(w[i-1]),sk(w[i+1])) if shape=='inside' else tuple(map(sk,w[i-2:i]))


def ordered(events):
    return sorted(Counter(events).items(),key=lambda item:(-item[1],item[0]))


class Learner:
    def __init__(self):
        self.byword=defaultdict(set)
        self.local=defaultdict(set)
        self.total=set()
        self.known=Counter()
        self.cache={}
        self.common={}

    def train(self,k,w,i,s,r,j,x):
        y=w[i]
        event=GROUP[k],r,x,y
        self.local[near(s,w,i)].add(event)
        self.known[r,j]+=1
        if sk(x)!=sk(y):
            self.byword[x].add(event)
            self.total.add(event)

    def predict(self,w,i,s,r,j,x):
        if (x,r) not in self.cache:
            v=[a for a in self.byword[x] if a[1]!=r]
            rank=ordered(a[-1] for a in v)
            change=None
            support=0
            if rank and (len(rank)==1 or rank[0][1]>rank[1][1]):
                support=len({a[1] for a in v if a[-1]==rank[0][0]})
                if support>=2:change=rank[0][0]
            self.cache[x,r]=(change,support)
        if r not in self.common:
            raw=ordered(a[-1] for a in self.total if a[1]!=r)
            self.common[r]=raw[0][0] if raw else None
        loc=ordered(a[-1] for a in self.local[near(s,w,i)])
        y,n=self.cache[x,r]
        return dict(source=x,change=y,other_verses=n,common=self.common[r],
                    nearby=loc[0][0] if loc else None,frame_training=self.known[r,j])


def between(q,freq,r):
    s,u,v=r
    n=v-u-1
    def pick(a):
        block=[q.get((s,j)) for j in range(a,a+n)]
        if None in block:return None
        return max((w for vs in block for w in vs if freq[w]==1),key=len,default=None)
    return [pick(a) for a in (u-n,u+1,v+1)]


def run(f,path):
    q=quran(path)
    freq=Counter(w for v in q.values() for w in v)
    A,M=index(q)
    fit={s:Learner() for s in ('inside','after')}
    counts=Counter()
    for k,w,p in corpus(f,True):
        for s,i,r,j in frames(w,q,A,M):
            counts[k[:2]+'.'+s]+=1
            if s!='between':
                fit[s].train(k,w,i,s,r,j,q[r][j])
    items={}
    for k,w,p in corpus(f,False):
        for s,i,r,j in frames(w,q,A,M):
            key=(s,r,j if s!='between' else -1)
            counts['test.'+s]+=1
            if key in items and (items[key]['pin'],items[key]['word'])<=(k,i+1):continue
            row=dict(shape=s,pin=k,group=GROUP[k],para=p[i],word=i+1,ref=list(r))
            if s=='between':
                row.update(end=j,picks=between(q,freq,r))
            else:
                row.update(position=j+1,**fit[s].predict(w,i,s,r,j,q[r][j]))
            items[key]=row
    for s,r,j in items:counts['first.'+s]+=1
    return dict(counts=dict(sorted(counts.items())),rows=[items[key] for key in sorted(items)])


def cli():
    p=argparse.ArgumentParser()
    p.add_argument('collection',type=Path)
    p.add_argument('quran',type=Path)
    p.add_argument('--create',action='store_true')
    return p.parse_args()


if __name__=='__main__':
    a=cli()
    v=run(a.collection,a.quran)
    print(v['counts'])
    print('Eligible',Counter(r['shape'] for r in v['rows'] if r.get('change') or all(r.get('picks',[None]))))
    saved('forecasts.json',v,a.create)
