"""Paired words around wa and their neighbourhoods. See echo-plan.md.
python3 -B echo.py RAW OUT
All positions one-based in the saved data, counts in prepared PI tokens.
"""
from motion import fold,read,write,Counter,defaultdict,lru_cache,Path,sys,itertools
from typing import NamedTuple
from unicodedata import normalize

MOTIVE={'BH07152','BH11741'}
VAL=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ',
    [*range(1,10),*range(10,100,10),*range(100,1000,100),1000],strict=True))
assert len(VAL)==28 and VAL['ت']==400
SEAT=str.maketrans('أؤئإ','ءءءء')
KINDS=('strict','ending','seat','number')


class Pair(NamedTuple):
    i:int
    j:int
    short:str
    long:str
    letter:str
    side:str
    delta:int|None


@lru_cache(250000)
def value(s):
    # Do not silently supply Persian or hamza values.
    try:return sum(VAL[c] for c in s)
    except KeyError:return None


@lru_cache(250000)
def keep_seat(t):
    return fold(normalize('NFC',t).translate(SEAT))


def endmatch(x,y):
    return x==y or x==y+'ا' or y==x+'ا' or (
        bool(x and y) and x[:-1]==y[:-1] and {x[-1],y[-1]}=={'ا','ي'})


def candidates(w,orig):
    for i in range(len(w)-1):
        if len(w[i])<2 or not w[i+1].startswith('و'):continue
        j=i+1+(w[i+1]=='و')
        if j>=len(w):continue
        attach=j==i+1
        x,y=w[i],w[j][int(attach):]
        if len(y)<2:continue
        a,b=value(x),value(y)
        d=None if a is None or b is None else b-a
        if d in (-400,400):
            u,v=(x,y) if d>0 else (y,x)
            yield 'number',Pair(i,j,u,v,'ت','up' if d>0 else 'down',d)
        if abs(len(x)-len(y))>2:continue
        for side,u,v in [('up',x,y),('down',y,x)]:
            if len(v)<len(u):continue
            if u==v[1:]:
                code=0
            elif endmatch(u,v[1:]):
                code=1
            else:
                left,right=keep_seat(orig[i]),keep_seat(orig[j])[int(attach):]
                if side=='down':left,right=right,left
                if not endmatch(left,right[1:]):continue
                code=2
            for kind in KINDS[code:3]:
                yield kind,Pair(i,j,u,v,v[0],side,d)


def links(pairs,gap):
    """Longest path ending at each pair. Keep paths that cannot extend further.
    If several paths end at the same pair with equal length keep the first.
    """
    paths=[]
    more=set()
    for z in pairs:
        best=()
        for j in reversed(range(len(paths))):
            diff=z.i-paths[j][-1].j-1
            if diff>gap:break
            if diff>=0:
                more.add(j)
                if len(paths[j])>=len(best):best=paths[j]
        paths.append(best+(z,))
    return [p for i,p in enumerate(paths) if i not in more]


def inserted(a,b):
    if len(b)!=len(a)+1:return ''
    i=0
    while i<len(a) and a[i]==b[i]:i+=1
    return b[i] if a[i:]==b[i+1:] else ''


def markers(w,place):
    lo=max(0,place-100)
    for j in range(lo,place):
        for i in range(max(lo,j-12),j):
            if min(len(w[i]),len(w[j]))<2:continue
            for k,a,b in [('up',w[i],w[j]),('down',w[j],w[i])]:
                if letter:=inserted(a,b):
                    yield i,j,letter,k


def load_anchors(path):
    sites=defaultdict(dict)
    for r in read(path/'motion-pairs.csv'):
        if r['delta']!='400':continue
        k=(int(r['paragraph']),int(r['first']),int(r['last']),r['direction'],r['base'])
        sites[r['work']][k]=max(int(r['strict']),sites[r['work']].get(k,0))
    return sites


def sequence(raw):
    for h,rows in itertools.groupby((line.split() for line in (raw/'forms.tsv').open()
                                    if line.startswith(('BH','AB','BB'))),lambda row:row[0]):
        yield h,[(int(p),v) for _,p,*v in rows]


def run(raw,out):
    meta={r['pin']:r for r in read(raw/'records.csv')}
    sites=load_anchors(out)
    excluded={meta[k]['family'] for k in MOTIVE}
    count=Counter()
    runs=[]
    sample=[]
    tests=[]
    later=[]
    leaders=[]
    totals=Counter()
    visited=set()
    for h,body in sequence(raw):
        assert h not in visited
        visited.add(h)
        work=meta[h]
        f=work['family']
        code=h[:2]
        totals[code]+=1
        offsets={}
        language=work['lang']
        matches=defaultdict(list)
        whole=[]
        for p,t in body:
            offset=len(whole)
            offsets[p]=offset
            w=list(map(fold,t))
            whole.extend(w)
            grouped=defaultdict(list)
            for k,z in candidates(w,t):
                grouped[k,z.side,z.letter].append(z)
                count[code,k,z.letter,z.side]+=1
            for (k,d,l),pp in grouped.items():
                if h in sites and l=='ت':matches[k,d].append((offset,pp))
                if len(pp)<2:continue
                for gap in range(6):
                    for chain in links(pp,gap):
                        start,end=chain[0].i,chain[-1].j
                        size=len(chain)
                        if size<2:continue
                        row=dict(work=h,family=f,language=language,paragraph=p,rule=k,
                              direction=d,letter=l,gap=gap,length=size,distinct=len({z.short for z in chain}),
                              start=start+1,end=end+1,
                              locations=' '.join(f'{z.i+1}.{z.j+1}' for z in chain),
                              intervals=' '.join(str(b.i-a.j-1) for a,b in itertools.pairwise(chain)))
                        runs.append(row)
                        if gap!=3 or size<3:continue
                        if k=='seat' and h=='BH11741':
                            for i,z in enumerate(chain,1):
                                sample.append(dict(work=h,paragraph=p,pair=i,left=z.i+1,right=z.j+1,
                                        before=w[z.i-1] if z.i else '',first=w[z.i],second=w[z.j],
                                        after=w[z.j+1] if z.j+1<len(w) else '',
                                        left_value=value(z.short),right_value=value(z.long),change=z.delta,
                                        exact=int(z.short==z.long[1:]),terminal=int(endmatch(z.short,z.long[1:]))))
                        if k=='number':continue
                        cues=list(markers(whole,offset+start))
                        record=dict(work=h,paragraph=p,rule=k,letter=l,direction=d,length=size,start=start+1,
                             any_cues=len(cues),same=sum((x,y)==(l,d) for i,j,x,y in cues),
                             flipped=sum(x==l and y!=d for i,j,x,y in cues),prior=min(100,offset+start))
                        later.append(record)
                        for i,j,x,y in cues:
                            leaders.append(dict(**{q:record[q] for q in ('work','paragraph','rule','start','letter','direction')},
                                  back_first=offset+start-i,back_last=offset+start-j,
                                  cue=x,side=y,match=int((x,y)==(l,d))))
        for (p,i,j,d,key),strict in sites.get(h,{}).items():
            a,b=offsets[p]+i-1,offsets[p]+j-1
            for window,lo,hi in [('before',max(0,a-100),a),('after',b+1,min(len(whole),b+101))]:
                for k in KINDS:
                    peak={}
                    for direction in ('up','down'):
                        sizes=[]
                        for base,pp in matches[k,direction]:
                            chosen=[z for z in pp if lo<=base+z.i and base+z.j<hi]
                            sizes.extend(map(len,links(chosen,3)))
                        peak[direction]=max(sizes,default=0)
                    tests.append(dict(work=h,family=f,paragraph=p,first=i,last=j,strict=strict,
                           base=key,heading=d,window=window,rule=k,available=hi-lo,
                           same=peak[d],opposite=peak['down' if d=='up' else 'up'],
                           initial=int(f in excluded)))
    stats=[]
    for code,k,l,d in sorted(count):
        relevant=[r for r in runs if r['work'].startswith(code)
                   and (r['rule'],r['letter'],r['direction'])==(k,l,d)]
        maxima=[max([1]+[r['length'] for r in relevant if r['gap']==j]) for j in range(6)]
        stats.append(dict(author=code,rule=k,letter=l,direction=d,pairs=count[code,k,l,d],
                       **{f'g{j}':v for j,v in enumerate(maxima)}))
    print(totals)
    for q in sorted((r for r in runs if r['gap']==3 and r['rule']=='seat'),
                  key=lambda r:-r['length'])[:12]:
        print(q['work'],q['paragraph'],q['letter'],q['direction'],q['length'],q['distinct'])
    for label,items in [('runs',runs),('series',sample),('markers',tests),('signals',later),
                         ('preceding',leaders),('stats',stats)]:
        print(label,len(items))
        write(out/f'echo-{label}.csv',' '.join(items[0]),items)


def verify():
    def words(s):return list(candidates(list(map(fold,s.split())),s.split()))
    t=words('جلا و تجلّی و البطون ظهرا وتظهر و السّمآء شقّا و تشقّا')
    assert sum(k=='seat' for k,z in t)==3
    assert sum(k=='strict' for k,z in t)==1
    assert sum(k=='number' for k,z in t)==1
    assert [z.delta for k,z in t if k=='seat']==[409,399,400]
    assert {k for k,z in words('لألأ و تلألئا')}=={'seat'}
    assert any(k=='strict' and z.delta==-400 for k,z in words('تَحَرَّك وحرّك'))
    assert {'number'}=={k for k,z in words('علم و تعمل')}
    assert inserted('المظهر','المتظهر')=='ت' and inserted('لم','قلم')=='ق'
    assert not inserted('مكر','راكم')
    x=words('شقا و تشقا و الارض خرقا و تخرقا خدما و تخدما')
    for gap,v in [(0,2),(1,2),(2,3)]:
        assert max(map(len,links([z for k,z in x if k=='strict'],gap)))==v
    assert not words('في و من')
    assert len(list(markers(['هو','المظهر','المتظهر'],3)))==1


if __name__=='__main__':
    verify()
    run(*map(Path,sys.argv[1:]))
