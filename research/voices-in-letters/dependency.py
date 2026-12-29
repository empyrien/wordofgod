"""Prepare the three-block test from the masked coordinate panels.
python3 -B dependency.py RAW DATA [PRIVATE]
"""
from pathlib import Path
from hashlib import sha256
import sys,random,itertools
from collections import defaultdict,Counter
from panel import corpus,brackets,fold,read,write

HERE=Path(__file__).resolve().parent
SEED=164892156
ABC='ABC'


def choose(out):
    chosen={}
    early=[]
    runs=[r for r in read(out/'stretches.csv') if r['voice']=='quoted']
    assert len(runs)==269
    for r in sorted(runs,key=lambda z:sha256(('actual-order:'+z['first']).encode()).digest()):
        chosen.setdefault(r['family'],r)
        if r['R']=='1' and r['C']=='0':early.append(r)
    assert (len(chosen),len(early))==(70,7)
    tasks=[]
    def add(r,group):
        tasks.append(dict(work=r['work'],family=r['family'],join=int(r['first'].split('-q')[1]),
                     group=group,follow=int(group!='control' and r in early)))
    for i,f in enumerate(sorted(chosen)):
        r=chosen[f]
        add(r,'main')
        if i%3==0:add(r,'control')
    for r in early:
        if chosen[r['family']]!=r:add(r,'extra')
    assert len(tasks)==99
    return tasks


def by_source(raw,tasks):
    wanted={r['work'] for r in tasks}
    source={}
    for h,f,lang,pars,body in corpus(raw,('BH',)):
        if h not in wanted:continue
        seq=[w for words in body for w in words]
        coords=[f'{p}.{i}' for p,w in zip(pars,body) for i in range(1,len(w)+1)]
        parsed=brackets(list(map(fold,seq)))
        source[h]=(f,coords,seq,parsed)
    cases={}
    for idx,r in enumerate(tasks,1):
        f,coords,w,parsed=source[r['work']]
        assert f==r['family']
        rg=[parsed[r['join']+i][1] for i in range(3)]
        assert all(len(x)>=8 for x in rg)
        if r['group']=='control':
            rg=max(rg,key=len)
            a,b=len(rg)//3,2*len(rg)//3
            rg=[rg[:a],rg[a:b],rg[b:]]
        cases[idx]=[tuple(w[i] for i in block) for block in rg]
        r.update(case=idx,starts=' '.join(coords[q.start] for q in rg),
                ends=' '.join(coords[q.stop-1] for q in rg),length=' '.join(str(len(q)) for q in rg))
    return cases


def prepare(raw,out,private=None):
    task=choose(out)
    cases=by_source(raw,task)
    rng=random.Random(SEED)
    instructions=(HERE/'dependency.txt').read_text().strip()
    result=[]
    for reader in ('Claude','Codex'):
        order=list(range(len(task)))
        rng.shuffle(order)
        teams=[set() for i in range(11)]
        for i,n in enumerate(order,1):
            r=task[n]
            perm=rng.sample(ABC,3)
            shown=[cases[n+1][ABC.index(c)] for c in perm]
            key=''.join(ABC[perm.index(c)] for c in ABC)
            assert [shown[ABC.index(c)] for c in key]==cases[n+1]
            text=instructions+'\n'+''.join('\n'+c+'\n'+' '.join(w)+'\n' for c,w in zip(ABC,shown))
            if reader=='Claude':
                folder=f'dread{i:03d}'
                filename='task.txt'
            else:
                _,t=min((len(a),k) for k,a in enumerate(teams) if r['family'] not in a)
                teams[t].add(r['family'])
                folder=f'discourse{t+1:02d}'
                filename=f'{i:03d}.txt'
            if private:
                dest=private/folder
                dest.mkdir(exist_ok=True)
                file=dest/filename
                if not file.exists():file.write_text(text)
                assert file.read_text()==text
            result.append(dict(reader=reader,item=i,batch=0 if reader=='Claude' else t+1,
                    order=key,digest=sha256(text.encode()).hexdigest(),**r))
    print(Counter((r['reader'],r['group']) for r in result))
    print(Counter(r['batch'] for r in result))
    write(out/'dependency-key.csv',' '.join(result[0]),result)


if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
