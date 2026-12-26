"""Is it one inserted letter? Compare three ways of treating prepositions and wa.
python3 -B inside.py RAW OUT
"""
from echo import sequence,markers,links,inserted,fold,value,read,write,Pair
from echo import sys,Path,Counter,defaultdict


def joined(w):
    for i,x in enumerate(w[:-1]):
        if len(x)<2 or not w[i+1].startswith('و'):continue
        j=i+1+(w[i+1]=='و')
        if j>=len(w):continue
        y=w[j][int(j==i+1):]
        if len(y)>=2:yield i,j,x,y


def delta(x,y):
    a,b=value(x),value(y)
    return None if a is None or b is None else b-a


def analyze(x,y):
    """Classify spellings. No identification of roots or senses assumed."""
    a,b=x[3:],y[2:]
    if len(a)==3:
        u,v,w=a
        if b=='ا'+u+'ت'+v+'ا'+w:return 'regular'
    if len(a)==2 and b=='ا'+a[0]+'ت'+a[1]+'ا'+a[1]:return 'last_doubled'
    if len(a)>=3 and a.endswith('اء') and b=='ا'+a[0]+'ت'+a[1:]:return 'final_hamza'
    if b.startswith('ا') and a and b[1:3]==a[0]+'ت':return 'other_t'
    return 'other'


def one(x,y):
    for a,b,k in [(x,y,'up'),(y,x,'down')]:
        l=inserted(a,b)
        if l:return l,k,a,b
    return ()


def series(data,gap):
    """All maxima by end position. Also longest paths without any repeated base."""
    for (letter,d),hits in data.items():
        if len(hits)<2:continue
        for p in links(hits,gap):
            if len(p)>=2:yield letter,d,'all',p
        best=[]
        for j,z in enumerate(hits):
            paths={frozenset([z.short]):(z,)}
            for idx in reversed(range(j)):
                distance=z.i-hits[idx].j-1
                if distance>gap:break
                if distance<0:continue
                for keys,path in best[idx].items():
                    if z.short in keys:continue
                    new=keys|{z.short}
                    if new not in paths:paths[new]=path+(z,)
            best.append(paths)
        peak=max(len(p) for catalog in best for p in catalog.values())
        if peak>1:
            for catalog in best:
                for p in catalog.values():
                    if len(p)==peak:yield letter,d,'unique',p


def verify():
    assert delta('بالحمل','الاحتمال')==400
    assert one('بالحمل','الاحتمال')==()
    assert one('حمل','احتمل')==()
    assert one('المظهر','المتظهر')==('ت','up','المظهر','المتظهر')
    assert one('حرك','تحرك')==('ت','up','حرك','تحرك')
    assert analyze('بالحمل','الاحتمال')=='regular'
    assert analyze('بالحب','الاحتباب')=='last_doubled'
    assert delta('بالحب','الاحتباب')==402
    assert analyze('بالرضاء','الارتضاء')=='final_hamza'
    x=defaultdict(list)
    for i,j,a,b in joined('مهر و متهر ثم جري وتجري ثم مهر و متهر'.split()):
        l,k,y,z=one(a,b)
        x[l,k].append(Pair(i,j,y,z,l,k,None))
    assert Counter((k,len(p)) for _,_,k,p in series(x,1))==Counter({('all',3):1,('unique',2):2})


def check(raw,out):
    meta={r['pin']:r for r in read(raw/'records.csv')}
    totals=Counter()
    runs=[]
    cues=[]
    table=[]
    patterns=Counter()
    regular=[]
    for h,body in sequence(raw):
        f=meta[h]['family']
        whole=[]
        for p,t in body:
            w=list(map(fold,t))
            offset=len(whole)
            whole.extend(w)
            data=defaultdict(list)
            for i,j,x,y in joined(w):
                match=one(x,y)
                if match:
                    l,k,u,v=match
                    totals[h[:2],l,k]+=1
                    data[l,k].append(Pair(i,j,u,v,l,k,delta(x,y)))
                wanted=h=='BB00005' and (p==280 or p==281 or (p==282 and i<10))
                if x.startswith('بال') and y.startswith('ال') and len(x)>3:
                    mode=analyze(x,y)
                    patterns[h[:2],mode]+=1
                    if mode=='regular':
                        for key,expected in [((x,y),400),((x,'و'+y),406),((x[1:],y),402)]:
                            if delta(*key) is not None:assert delta(*key)==expected
                        regular.append(dict(work=h,family=f,paragraph=p,first=i+1,last=j+1,
                                   difference=delta(x,y),base=x[3:]))
                if wanted:
                    table.append(dict(work=h,paragraph=p,left=i+1,right=j+1,first=x,second=y,
                          attached=int(j==i+1),without_wa=delta(x,y),with_wa=delta(x,'و'+y),
                          no_b_or_wa=delta(x[1:],y),one_letter=int(bool(match)),
                          form=analyze(x,y),unclear=int(any(value(s) is None for s in (x,y)))))
            if not data:continue
            for g in range(6):
                for l,k,method,path in series(data,g):
                    i,j=path[0].i,path[-1].j
                    if len(path)<3:continue
                    ms=list(markers(whole,offset+i))
                    runs.append(dict(work=h,family=f,paragraph=p,letter=l,side=k,mode=method,
                        start=i+1,end=j+1,gap=g,length=len(path),n_types=len({z.short for z in path}),
                        locations=' '.join(f'{z.i+1}.{z.j+1}' for z in path),
                        prior=min(100,offset+i),available=len(ms),
                        same=sum((letter,d)==(l,k) for a,b,letter,d in ms),
                        reverse=sum(letter==l and d!=k for a,b,letter,d in ms)))
                    if g==3 and method=='unique':
                        for a,b,letter,d in ms:
                            cues.append(dict(work=h,paragraph=p,start=i+1,letter=l,direction=k,
                                 first=offset+i-a,last=offset+i-b,earlier=letter,side=d,
                                 matches=int((letter,d)==(l,k))))
    for q in sorted([q for q in runs if q['gap']==3 and q['mode']=='unique'],
                    key=lambda q:-q['length'])[:12]:
        print(*(q[j] for j in 'work paragraph letter side length same reverse'.split()))
    print('Control paragraph',Counter((z['paragraph'],z['form']) for z in table))
    print('Other occurrences',Counter(r['work'][:2] for r in regular if r['work']!='BB00005'))
    for label,items in [('runs',runs),('preceding',cues),('table',table),('regular',regular),
                       ('patterns',[dict(author=h,shape=k,count=n) for (h,k),n in sorted(patterns.items())]),
                       ('counts',[dict(author=h,letter=l,direction=d,count=n) for (h,l,d),n in sorted(totals.items())])]:
        print(label,len(items))
        write(out/f'inside-{label}.csv',' '.join(items[0]),items)


if __name__=='__main__':
    verify()
    check(*map(Path,sys.argv[1:]))
