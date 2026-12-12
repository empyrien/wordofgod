"""Find parallel language for real omissions and masked controls of unknown width."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import sys, re, json, argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import tokens,records,paragraphs,GROUP
GAP=re.compile(r'\.{3,}|…')
EXPOSED={'BB00058','BB00663','BH01419','BB00215'}


def segments(folder):
    for k,m,raw in records(folder):
        for j,p in enumerate(paragraphs(raw),1):
            yield k,j,[tokens(s) for s in GAP.split(p)]


def make(folder):
    counts=defaultdict(Counter);trials=[];pieces=[]
    for k,j,v in segments(folder):
        for z,w in enumerate(v,1):
            if len(w)>=3:pieces.append((k,j,z,w))
        if len(v)>1:
            for z,(pre,post) in enumerate(zip(v,v[1:]),1):
                counts[k[:2]]['original']+=1
                if min(len(pre),len(post))>=3:
                    counts[k[:2]]['bracketed']+=1
                    trials.append((k,j,z,tuple(pre[-3:]),tuple(post[:3]),None))
        elif k not in EXPOSED and len(v[0])>=12:
            w=v[0]
            h=sha256(f'gaps/{k}/{j}'.encode()).digest()
            n=1+h[0]%6
            i=3+int.from_bytes(h[1:5],'big')%(len(w)-n-5)
            assert len(w)>=i+n+3 and i>=3
            counts[k[:2]]['artificial']+=1
            counts[k[:2]]['width_'+str(n)]+=1
            trials.append((k,j,0,tuple(w[i-3:i]),tuple(w[i+n:i+n+3]),' '.join(w[i:i+n])))
    return counts,trials,pieces


def possibilities(trials,pieces):
    query=defaultdict(set)
    for k,j,z,a,b,_ in trials:query[a].add(b)
    matches=defaultdict(list)
    for k,j,z,w in pieces:
        for t in range(3,len(w)-2):
            a=tuple(w[t-3:t])
            if a not in query:continue
            right=query[a]
            for i in range(t,min(len(w)-2,t+9)):
                b=tuple(w[i:i+3])
                if b in right:
                    matches[a,b].append((' '.join(w[t:i]),k,j,z,t+1))
    return matches


def one_side(rows,pieces):
    left={tuple(r['before'].split()):[] for r in rows}
    right={tuple(r['after'].split()):[] for r in rows}
    for k,j,z,w in pieces:
        for t in range(3,len(w)+1):
            a=tuple(w[t-3:t])
            if a in left:
                for n in range(1,min(6,len(w)-t)+1):
                    left[a].append((' '.join(w[t:t+n]),k,j,z,t+1))
            if a in right:
                for n in range(1,min(6,t-3)+1):
                    right[a].append((' '.join(w[t-3-n:t-3]),k,j,z,t-2-n))
    return left,right


def eligible(pin,pool):
    return [r for r in pool if GROUP[r[1]]!=GROUP[pin]]


def choose(pool):
    votes=Counter(v for v,g in {(r[0],GROUP[r[1]]) for r in pool})
    order=sorted(votes,key=lambda u:(-votes[u],len(u.split()),u))
    if not order:return None,0,False
    return order[0],votes[order[0]],len(order)>1 and votes[order[0]]==votes[order[1]]


def predict(folder):
    counts,trials,pieces=make(folder)
    examples=possibilities(trials,pieces)
    rows=[];truth=[]
    for k,j,z,a,b,answer in trials:
        pool=eligible(k,examples.get((a,b),()))
        if not pool:continue
        value,n,tie=choose(pool)
        r=dict(pin=k,para=j,gap=z,before=' '.join(a),after=' '.join(b),proposal=value,
               groups=n,tie=tie,donors=[list(p) for p in sorted(pool) if z or p[0]==value][:None if z else 3])
        rows.append(r);truth.append(answer)
    left,right=one_side(rows,pieces)
    for r in rows:
        for idx,key,name in [(left,'before','left'),(right,'after','right')]:
            opts=eligible(r['pin'],idx[tuple(r[key].split())])
            r[name]=choose(opts)[0]
    return dict(counts=counts,rows=rows),truth


def evaluate(record,truth):
    summary=defaultdict(Counter);answers=[]
    for j,(r,actual) in enumerate(zip(record['rows'],truth),1):
        n=len(r['proposal'].split())
        k=r['pin'][:2]
        for category in (['original'] if r['gap'] else ['artificial']+(['long'] if n>=3 else [])):
            s=summary[k+'_'+category]
            s['issued']+=1;s['tie']+=int(r['tie']);s['empty']+=int(n==0)
            if actual is None:continue
            s['width']+=int(n==len(actual.split()))
            s['empty_correct']+=int(n==0 and not actual)
            for m in ('proposal','left','right'):s[m]+=int(actual==r[m])
        if actual is not None:answers.append(dict(row=j,answer=actual))
    return dict(summary=summary,checks=answers)


def store(file,obj,create):
    path=HERE/file
    if create:
        with path.open('x') as fp:fp.write(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
    else:assert json.loads(path.read_text())==obj


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('collection',type=Path)
    p.add_argument('--create',action='store_true')
    p.add_argument('--score',action='store_true')
    args=p.parse_args()
    pred,truth=predict(args.collection)
    print(pred['counts'],len(pred['rows']))
    store('proposals.json',pred,args.create and not args.score)
    if args.score:
        r=evaluate(pred,truth)
        print(r['summary'])
        store('evaluation.json',r,args.create)
