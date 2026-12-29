"""Run the two-voice proposal. Output is coordinates, counts and a key.
python3 -B panel.py RAW OUTPUT [PRIVATE_READINGS]
The optional local files contain excerpts and do not belong in the repo.
"""
from collections import Counter,defaultdict
from itertools import groupby
from pathlib import Path
from hashlib import sha256
import random,sys
from brackets import propose,brackets,selftest
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'three-tablets'))
from context import fold,read,write

SEED=34114859
STREAMS=('quoted','letter')
V={'R':'positions','C':'control','I':'intact'}


def corpus(raw,prefixes=('BH','BB')):
    meta={r['pin']:r for r in read(raw/'records.csv')}
    done=set()
    with (raw/'forms.tsv').open() as file:
        for h,group in groupby(file,key=lambda line:line[:7]):
            if not h.startswith(prefixes):continue
            assert h not in done
            done.add(h)
            record=[]
            where=[]
            for line in group:
                pin,par,*w=line.split()
                assert h==pin
                if w:
                    record.append(w)
                    where.append(int(par))
            assert sum(map(len,record))==int(meta[h]['words'])
            if record:yield h,meta[h]['family'],meta[h]['lang'],where,record


def inspect(raw):
    counts=[]
    joins=[]
    readings={}
    for h,fam,lang,where,w in corpus(raw):
        norm=[[fold(v) for v in row] for row in w]
        seq=[s for row in norm for s in row]
        parsed=brackets(seq)
        candidates=list(propose(h,lang,fam,norm)) if len(parsed)>=5 else []
        totals=Counter(r['stream'] for r in candidates)
        counts.append(dict(id=h,family=fam,lang=lang,tokens=len(seq),closed=len(parsed),
                           valid=sum(p is not None for p in parsed),
                           **{s:totals[s] for s in STREAMS}))
        if candidates:
            assert len(where)==len(set(where))
            def location(q):
                return ' '.join(f'{where[p]}.{t+1}' for p,t in q)
            def get(q,n=False):
                return tuple((norm if n else w)[p][t] for p,t in q)
            for r in candidates:
                z=r['join_no']
                side=int(r['stream']=='quoted')
                pair=[parsed[x][side] for x in (z,z+1)]
                signature=tuple(tuple(seq[i] for i in rg) for rg in pair)
                assert min(map(len,signature))>=8
                key=h+'-'+r['stream'][0]+str(z)
                out={kind:get(r[name]) for kind,name in V.items()}
                a=r['join_at']
                b=len(out['R'])-a
                assert len(out['R'])==len(out['C']) and (not out['I'] or len(out['I'])==a+b)
                assert get(r['positions'],True)==signature[0][-a:]+signature[1][:b]
                assert get(r['control'],True)==signature[1][-a:]+signature[0][:b]
                assert all(s<t for s,t in zip(r['positions'],r['positions'][1:]))
                assert set(r['intact']).isdisjoint(r['positions']+r['control'])
                assert key not in readings
                readings[key]=out
                sig=sha256(repr(signature).encode()).hexdigest()
                joins.append(dict(key=key,id=h,family=fam,lang=lang,voice=r['stream'],
                    join=z,skipped=r['gap'],first=a,second=b,left=len(pair[0]),right=len(pair[1]),
                    group=sig,**{k:location(r[v]) for k,v in V.items()}))
    return counts,joins,readings


def classify(joins):
    work={}
    seen=set()
    used=defaultdict(set)
    for r in sorted(joins,key=lambda z:(z['id'],z['voice'],z['join'])):
        key=r['family'],r['voice']
        primary=work.setdefault(key,r['id'])==r['id']
        if not primary:r['status']='other_copy'
        elif r['group'] in seen:r['status']='repeat'
        else:
            seen.add(r['group'])
            if not r['I']:r['status']='no_interior'
            else:
                r['status']='usable'
                used[key].add(r['join'])
    for r in joins:
        places=used[r['family'],r['voice']]
        r['next']=int(r['status']=='usable' and r['join']+1 in places)


def distribute(joins,text,private):
    rng=random.Random(SEED)
    items=[r for r in joins if r['status']=='usable' and r['id'].startswith('BH')]
    # Keep each work's rows in order for assignment, so adjacent joins
    # do not contribute the same contiguous excerpt to the same reader.
    items.sort(key=lambda r:(r['id'],r['voice'],r['join']))
    key=[]
    if private:private.mkdir(exist_ok=True,parents=True)
    for i in range(4):
        selected=[(r['key'],'RICI'[(i+j)%4]) for j,r in enumerate(items)]
        rng.shuffle(selected)
        panel=[]
        for j,(uid,kind) in enumerate(selected,1):
            name=f'Q{j:03}'
            q=text[uid][kind]
            panel.append(name+' '+' '.join(q))
            key.append(dict(panel=i+1,item=name,key=uid,version=kind,n=len(q)))
        if private:(private/f'panel{i+1}.txt').write_text('\n'.join(panel)+'\n')
    return key


def main(raw,out,private=None):
    selftest()
    out.mkdir(exist_ok=True,parents=True)
    counts,joins,readings=inspect(raw)
    classify(joins)
    key=distribute(joins,readings,private)
    for n,t in [('joins',joins),('key',key),('letters',[r for r in counts if r['closed']])]:
        if t:write(out/(n+'.csv'),' '.join(t[0]),t)
    totals=[]
    for author in ('BB','BH'):
        allworks=[r for r in counts if r['id'].startswith(author)]
        for voice in STREAMS:
            rows=[r for r in joins if r['voice']==voice and r['id'].startswith(author)]
            for cat in ['all','distinct','usable','followed']:
                p=[r for r in rows if cat=='all' or
                   cat=='distinct' and r['status'] in ('usable','no_interior') or
                   cat=='usable' and r['status']=='usable' or cat=='followed' and r['next']]
                totals.append(dict(author=author,voice=voice,set=cat,records=len(allworks),
                              words=sum(r['tokens'] for r in allworks),
                              closings=sum(r['closed'] for r in allworks),pairs=sum(r['valid'] for r in allworks),
                              letters=len({r['id'] for r in p}),families=len({r['family'] for r in p}),
                              joins=len(p)))
                print(*totals[-1].values())
    write(out/'counts.csv',' '.join(totals[0]),totals)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
