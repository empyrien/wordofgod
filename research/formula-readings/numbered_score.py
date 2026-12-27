"""Score complete intervals. An equally good different expansion is ambiguous.
python3 -B numbered_score.py RAW PREP BRL OUT
"""
from numbered_match import books,read,write,targets,checksum,sys,Path,Counter,defaultdict
from numbered_wide import official
from itertools import chain
from heading import letters,re
from bisect import bisect_left
import random

VALUES=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ',
                [*range(1,10),*range(10,100,10),*range(100,1001,100)]))
BACK={v:k for k,v in VALUES.items()}
VALUES.update({'ة':5,'ء':0,'پ':2,'چ':3,'ژ':7,'گ':20})
COD={202:'محمدعلي',110:'علي',66:'الله',1111:'عليرضا',92:'محمد',118:'حسن'}
CLO={**COD,363:'عبدالنور',14:'جواد'}


def total(w):return sum(VALUES[c]for c in letters(w))


def groups(v):
    if v.startswith('0'):return ''
    return ''.join(BACK.get(int(t),'?')for t in re.findall('[1-9]0*',v)[::-1])


def checks():
    assert all(total(w)==v for v,w in CLO.items())
    assert total('حس')==68 and total('محمدحسين')==220
    assert [groups(str(n))for n in (152,608,220,110,202,1111)]==['بها','حس','كب','يا','بك','اااا']


def score(r,q,t):
    v=int(r['value']);i=int(q['a']);j=int(q['b']);x=t[i:j]
    assert checksum(x)==q['sha256']
    dig=groups(str(v).zfill(int(r['digits'])))
    fields={k:q[k]for k in ('id','target','first','start_para','a','b','dl','dr','ties')}
    return dict(**fields,arm=r['arm'],v=v,n=len(x),value=total(x),
                sum_ok=int(total(x)==v),cod=int(x==COD.get(v)and r['arm']=='primary'),
                claude=int(x==CLO.get(v)and r['arm']=='primary'),
                eligible=int(len(dig)>=2 and '?'not in dig and v not in (152,669,220,608)),
                direct=int(len(dig)>=2 and x==dig),reverse=int(len(dig)>=2 and x==dig[::-1]),
                initial=int(len(dig)>=2 and t.startswith(dig,i)),
                digital=int(bool(dig) and t.startswith(dig,i)),sha256=checksum(x))


def events(sites,items):
    hits=defaultdict(list)
    for s in items:hits[s['id']].append(s)
    for k,r in sites.items():
        y=hits[k]
        if not r['full']:continue
        pos=[s for s in y if s['n']]
        choices={s['sha256']for s in y}
        check=len(choices)==1 and bool(pos)
        v=r['value']
        yield dict(id=k,source=r['volume'],page=r['page'],paragraph=r['paragraph'],arm=r['arm'],
                   type=r['preceding'],value=v,width=r['digits'],sources=len({s['target']for s in y}),
                   alternatives=len(choices),positive=len({s['sha256']for s in pos}),clean=int(check),
                   sum_ok=int(check and bool(pos[0]['sum_ok'])),cod=int(check and bool(pos[0]['cod'])),
                   claude=int(check and bool(pos[0]['claude'])),direct=int(check and bool(pos[0]['direct'])),
                   reverse=int(check and bool(pos[0]['reverse'])),any_direct=sum(s['direct']for s in y),
                   first=sum(s['initial']for s in y),sha256=r['sha256'])


def run(raw,prep,brl,out):
    checks()
    bk=list(books(prep))
    S={z['id']:z for h,d,e,rs in bk for z in rs}
    A=read(out/'numbered-locations.csv')+read(out/'numbered-extended.csv')
    hit=defaultdict(list)
    for r in A:hit[r['target']].append(r)
    data=[]
    for h,t,e in chain(targets(raw,bk),official(brl)):
        for q in hit.get(h,()):data.append(score(S[q['id']],q,t))
    assert len(data)==len(A)
    write(out/'numbered-scores.csv',data)
    panel=list(events(S,data));write(out/'numbered-events.csv',panel)
    for a in ('primary','control','wider','other','all'):
        sub=[z for z in panel if a in ('all',z['arm'])]
        print(a,len(sub),sum(bool(z['sources'])for z in sub),sum(bool(z['positive'])for z in sub),
              *(sum(z[k]for z in sub) for k in ['clean','sum_ok','direct','any_direct','reverse','first']))
    print(Counter((z['direct'],z['reverse'],z['initial']) for z in data if z['eligible']))
    # The registration forbids an inferential test with too few sources.
    named=[z for z in panel if z['clean']and z['arm']=='primary']
    if len(named)>=10:raise RuntimeError('Reassess independent passages before shuffling')
    print(len(named),'clean primary events before deduplication, no permutation test')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
