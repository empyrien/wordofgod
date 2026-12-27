"""Can reading forward by initials recover attested pairs? No recipient data.
python3 -B letters_pairs.py OUT
"""
import csv,sys
from pathlib import Path
from collections import Counter,defaultdict
from random import Random
from physician import save
M=Path(__file__).resolve().parents[1]/'letter-meanings'
sys.path.insert(0,str(M))
from score import reading,norm
from extract import letter,plain

def initial(word):
    z=norm(word)
    if len(z)>1 and z[0]in 'وف':z=z[1:]
    if z.startswith('ال')and len(z)>2:z=z[2:]
    return z[:1]

def info():
    ps={r['id']:r for r in csv.DictReader((M/'passages.csv').open())}
    r,_=reading('reading-1.tsv',ps);s,_=reading('reading-2.tsv',ps)
    print('available assessments',len(r),len(s),len(r.keys()&s.keys()))
    q=defaultdict(list)
    for pid,k,h in sorted(r.keys()&s.keys()):
        pair=[list(map(norm,b[pid,k,h][1].split()))[:2]for b in (r,s)]
        status='selected'
        if any(len(y)<2 for y in pair):status='short'
        elif pair[0]!=pair[1]:status='differ'
        elif not all(pair[0]):status='empty'
        x=ps[pid];words=list(map(norm,x['passage'].split()))
        starts=[j for j in range(len(words)-1)if words[j:j+2]==pair[0]]
        if status=='selected'and len(starts)!=1:status='repeat'if starts else'missing'
        index=starts[0]if len(starts)==1 and status=='selected'else -1
        q[pid].append(dict(source=pid,work=x['text'],label=k,head_initial=int(initial(h)==k),
                  status=status,first=index+1,pair_initial=int(index>=0 and initial(words[index])==k),
                  second_initial=int(index>=0 and initial(words[index+1])==k)))
    return ps,q

def candidates(ps,q):
    for pid,rows in sorted(q.items()):
        w=ps[pid]['passage'].split()
        span=Counter(j for r in rows if r['first'] for j in (r['first']-1,r['first']))
        for r in rows:
            j=r['first']-1
            if j>=0 and max(span[j],span[j+1])>1:r['status']='overlap'
        sel=sorted([r for r in rows if r['status']=='selected'],key=lambda x:x['first'])
        if not sel:continue
        keep={i for r in sel for i in (r['first']-1,r['first'])}
        surviving=[j for j,u in enumerate(w)if j in keep or not letter(plain(u))]
        scanned=[initial(w[j])for j in surviving]
        expected=[surviving.index(r['first']-1)for r in sel]
        labels=[x['label']for x in sel]
        assert all(surviving[j+1]==surviving[j]+1 for j in expected)
        if len(labels)>=3 and len(set(labels))>=2:
            yield (pid,ps[pid]['text'],labels,scanned,expected)

def score(labels,scan,gold):
    a=0;found=0
    for z,c in zip(gold,labels):
        while a+1<len(scan)and scan[a]!=c:a+=1
        if a+1>=len(scan):break
        found+=int(z==a)
        a+=2
    return found

def compare(cases):
    groups=defaultdict(list)
    for u in cases:groups[u[1]].append(u)
    longer=[min(g,key=lambda t:(-len(t[2]),t[0]))for k,g in sorted(groups.items())]
    rng=Random(271622);rows=[]
    for scheme,data in [('all',cases),('one_per_work',longer)]:
        def tally(shuffle):
            hits=0;complete=set();success=0
            for pid,p,labels,scan,expected in data:
                a=rng.sample(labels,len(labels)) if shuffle else labels
                n=score(a,scan,expected)
                hits+=n
                if n==len(labels):complete.add(p);success+=1
            return hits,success,len(complete)
        obs,runs,books=tally(False)
        ctrl=[tally(True)[0]for _ in range(9999)]
        tail=1+sum(z>=obs for z in ctrl)
        rows.append(dict(sample=scheme,passages=len(data),works=len(groups),
           pairs=sum(len(e[-1])for e in data),hits=obs,complete=runs,complete_works=books,
           control_hits=round(sum(ctrl)/len(ctrl),4),rank=tail,of=10000,
           pass_gate=int(tail<=100 and books>=3)))
    return rows

def main(out):
    assert initial('والقمر')=='ق'and initial('فالكلمة')=='ك'
    assert score('قك','عقمكل',[1,3])==2 and score('كق','عقمكل',[1,3])==0
    ps,q=info()
    c=list(candidates(ps,q))
    ids={r[0]for r in c}
    allrows=[dict(r,in_set=int(pid in ids)) for pid,z in q.items() for r in z]
    summary=compare(c)
    save(out/'pair-labels.csv',allrows)
    save(out/'pair-results.csv',summary)
    print(Counter(r['status'] for r in allrows),'initial',sum(r['head_initial']for r in allrows))
    print('first and next of eligible',sum(r['pair_initial']for r in allrows if r['status']=='selected'),
       sum(r['second_initial']for r in allrows if r['status']=='selected'))
    print(summary)
    if c:save(out/'pair-runs.csv',[dict(id=pid,work=p,pairs=len(labels),hits=score(labels,scan,expected),
        positions=' '.join(str(j+1)for j in expected))for pid,p,labels,scan,expected in c])
if __name__=='__main__':main(Path(sys.argv[1]))
