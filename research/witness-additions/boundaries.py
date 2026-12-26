"""Compare tails and complete bodies without inventing text.
python3 -B boundaries.py ONE_COPY_SCAN_DIR RAW OFFICIAL_XHTML HIDDEN [PRIVATE_NOTES]
"""
from pathlib import Path
from collections import defaultdict,Counter
from bisect import bisect_right,bisect_left
from itertools import accumulate
import string,sys

from gather_sites import read,write
from titles import source
from typed import align
from parts import exhaustive


def targets(raw,path):
    keys,_=source(raw,path)
    chars=''.join(chr(x) for x in range(ord('ء'),ord('غ')+1))+''.join(
        chr(x) for x in range(ord('ف'),ord('ي')+1))+'پچژگ'
    table=str.maketrans(dict(zip(chars,string.ascii_letters+string.digits)))
    return {k:v.translate(table) for k,v in keys.items()},str.maketrans(
        dict(zip(string.ascii_letters+string.digits,chars)))


def index(q,k):
    positions=defaultdict(list)
    for tag,s in q.items():
        for i in range(len(s)-k+1):
            positions[s[i:i+k]].append((tag,i))
    return {s:v for s,v in positions.items() if len(set(t for t,i in v))==1}


def candidates(q,t,idx,k=10):
    by_tag=defaultdict(list)
    for j in range(len(t)-k+1):
        for tag,i in idx.get(t[j:j+k],()):
            by_tag[tag].append((j,i))
    for tag,hits in by_tag.items():
        x=q[tag]
        n=len(x)
        limit=n//4
        possible=set()
        for h,(j,i) in enumerate(hits):
            for r in range(h+1,len(hits)):
                y,z=hits[r]
                if y-j>n+limit-k:break
                if z-i<k or y-j<k or 2*(z-i+k)<n:continue
                if abs((y-j)-(z-i))<=limit:
                    possible.add(j-i)
                    break
        # An aligned occurrence must be in a window this wide around a
        # consistent pair. Do not merge neighboring occurrences prematurely.
        placed={}
        for start in sorted(possible):
            if any(abs(start-u)<=limit and abs(v-start-n)<=limit
                   for u,v in placed):continue
            a=max(0,start-limit)
            b=min(len(t),start+n+limit)
            score,end=exhaustive(x,t[a:b])
            if score>limit:continue
            u,v,cost,_=align(x,t[a:b])
            assert (score,end)==(cost,v)
            u+=a
            v+=a
            local=[(j,i) for j,i in hits if u<=j<=v-k and abs(j-i-u)<=limit
                   and abs(v-j-(n-i))<=limit]
            valid=any(y-j>=k and z-i>=k and 2*(z-i+k)>=n and abs((y-j)-(z-i))<=limit
                      for j,i in local for y,z in local)
            if valid:placed[u,v]=dict(item=tag,begin=u,end=v,length=n,cost=score)
        accepted=[]
        for (u,v),r in sorted(placed.items(),key=lambda z:(z[1]['cost'],z[0])):
            if any(u<y and v>x for x,y in accepted):continue
            accepted.append((u,v))
            yield r


def near(a,b):
    if len(a)<len(b):a,b=b,a
    if len(a)>len(b)+1:return 2
    if len(a)==len(b):return min(2,sum(x!=y for x,y in zip(a,b)))
    k=0
    while k<len(b) and a[k]==b[k]:k+=1
    return 1 if a[k+1:]==b[k:] else 2


def tails(t,q,hits):
    last={h:b[-14:] for h,b in q.items()}
    assert all(len(b)==14 for b in last.values())
    # Two disjoint seven-letter halves. One must be unchanged after <=1 edit.
    index=defaultdict(set)
    for h,b in last.items():
        index[b[:7]].add(h)
        index[b[7:]].add(h)
    for r in hits:
        tag=r['item']
        for side,edge in [('after',r['end']),('before',r['begin'])]:
            best={}
            for offset in range(-4,5):
                for size in [14,13,15]:
                    a=edge+offset-(size if side=='before' else 0)
                    b=a+size
                    if a<0 or b>len(t):continue
                    s=t[a:b]
                    for donor in index.get(s[:7],set())|index.get(s[-7:],set()):
                        if donor[0]!=tag[0] or near(last[tag],last[donor])<=1:continue
                        d=near(s,last[donor])
                        if d<=1:
                            measure=(d,abs(offset),abs(size-14),a,b,offset)
                            best[donor]=min(measure,best.get(donor,measure))
            for donor in sorted(best):
                d,_,_,a,b,offset=best[donor]
                full=[v for v in hits if donor==v['item'] and v['begin']<=a+1 and v['end']>=b-1]
                yield dict(source=r['source'],host=tag,word=r['word'],side=side,donor=donor,
                           distance=d,offset=offset,tail_begin=a,tail_end=b,
                           full_donor=int(bool(full)),panel=r['panel'])


def panel(name,page,word):
    if name in ['BH00386','BH00113']:return 'book'
    if name=='30' and 0<=page<=42:return 'main'
    if name=='36' and (383<=page<=395 or 435<=page<=447):return 'main'
    if name=='65' and 8000<=word<=11900:return 'main'
    return 'copy' if name.isdigit() else 'record'


def scan(folder,raw,xhtml,hidden,notes=None):
    q,inverse=targets(raw,xhtml)
    idx=index(q,10)
    coords=defaultdict(list)
    for r in read(folder/'prep'/'coordinates.tsv'):
        coords[r['witness']].append((int(r['word_offset']),int(r['page']),int(r['paragraph'])))
    titles={r['pin'] for r in read(hidden/'references.csv')}
    places=[]
    edges=[]
    cases=[]
    comments=[]
    count=Counter()
    for f in ['records.tsv','witnesses.tsv']:
        for line in (folder/'prep'/f).open():
            name,family,s=line.rstrip('\n').split('\t')
            words=s.split()
            t=''.join(words)
            count[f]+=1
            hits=sorted(candidates(q,t,idx),key=lambda r:(r['begin'],r['end'],r['item']))
            if not hits:continue
            ix=list(accumulate(map(len,words),initial=0))
            for r in hits:
                j=bisect_right(ix,r['begin'])-1
                end=bisect_left(ix,r['end'])
                c=coords.get(name)
                page=c[bisect_right(c,(j,10**10,10**10))-1][1] if c else ''
                r.update(source=name,family=family,page=page,word=j,exclusive=end,
                         panel=panel(name,page,j),title=int(name in titles))
                places.append(r)
            edges.extend(tails(t,q,hits))
            for left,right in zip(hits,hits[1:]):
                a,b=left['exclusive'],right['word']
                if a>b or b-a>120:continue
                pair=left['item']+' '+right['item']
                cases.append(dict(source=name,family=family,pair=pair,begin=a,end=b,words=b-a,
                                  panel=left['panel'],title=int(name in titles)))
            if notes:
                for r in hits:
                    if r['panel']!='book':
                        u,v=r['word'],r['exclusive']
                        def spell(x,y):
                            return ' '.join(words[max(x,0):y]).translate(inverse)
                        comments.append(f"{name} {r['item']} {u} "+spell(u-8,u)+' | '+spell(u,min(v,u+4))+
                                        ' … '+spell(max(u,v-6),v)+' | '+spell(v,v+15))
    assert count=={'records.tsv':23211,'witnesses.tsv':53}
    for fname,output in [('body-matches',places),('tails',edges),('between',cases)]:
        write(hidden/(fname+'.csv'),' '.join(output[0]),output)
        print(fname,len(output),Counter(r['panel'] for r in output),flush=True)
    print('Calibration',[(r['source'],r['item'],r['cost']) for r in places
                         if r['source'] in ('BH00005','BH00038','AB00003')])
    if notes:notes.write_text('\n'.join(comments)+'\n')


if __name__=='__main__':
    scan(*map(Path,sys.argv[1:]))
