"""Repetitions of six written word sets. Not a stemmer or disambiguator.
python3 -B wings.py RAW PREPARED OUT
"""
from two_peacocks import positions,reference,corpora,read,write,sys,Path,fold,Counter,defaultdict
from two_peacocks import clauses,dictionaries,itertools
from bisect import bisect_left,bisect_right
HERE=Path(__file__).resolve().parent
KNOWN={'BH00181','BH11741','BH07539','BB00021','BB00155','BH04736','BH02531','BH00759',
       'BH06499','BH00271','BH07539','BH00759','BH01251','BH01771','BH00596'}
FEATURES=('SDK','RGKDS','SDKP')
L=100


def lexicon():
    lex={}
    for row in (HERE/'wings.txt').read_text().strip().splitlines():
        k,*z=row.split()
        for t in z:
            for c in ('','و','ف'):
                x=fold(c+t)
                assert x not in lex or lex[x]==k
                lex[x]=k
    return lex


def minimal(items,keys):
    last={}
    for j,(ix,t) in enumerate(items):
        if t not in keys:continue
        prev=last.get(t,-1)
        last[t]=j
        if len(last)==len(keys):
            i=min(last.values())
            if prev<i:
                yield i,j


def order(items,keys):
    # For each S or R, identify the first possible ordered continuation.
    locations={t:[i for i,(_,s) in enumerate(items) if s==t] for t in keys}
    for i in locations[keys[0]]:
        choice=[i]
        for t in keys[1:]:
            j=bisect_right(locations[t],choice[-1])
            if j>=len(locations[t]):break
            choice.append(locations[t][j])
        if len(choice)==len(keys):yield choice


def check():
    import random
    r=random.Random(71)
    for k in FEATURES:
        for _ in range(100):
            z=list(enumerate(r.choices('RGKDSP',k=22)))
            def fits(i,j):return set(k)<={v for _,v in z[i:j+1]}
            assert list(minimal(z,k))==[(i,j) for i in range(len(z))
                   for j in range(i,len(z)) if fits(i,j) and not fits(i+1,j) and not fits(i,j-1)]
            assert all(''.join(z[x][1] for x in seq)==k for seq in order(z,k))


def run(raw,prep,out):
    check()
    keys=lexicon()
    _,__,animals=dictionaries(clauses(raw))
    meta={r['pin']:r for r in read(raw/'records.csv')}
    omit={meta[x]['family'] for x in KNOWN}
    co=positions(prep)
    data=defaultdict(list)
    vocab=Counter()
    stats=Counter()
    proximity=Counter()
    signals=Counter()
    for group,h,w,where in corpora(raw,prep):
        if not w:continue
        code='MS' if where is None else h[:2]
        family=meta[h]['family'] if where is not None else h
        info=dict(author=code,work=h,family=family,known=int(family in omit))
        species=[]
        turns=[]
        for i,x in enumerate(w):
            if x in animals:species.append((i,animals[x]))
            if x in keys:
                turns.append((i,keys[x]))
                vocab[code,x]+=1
        ref=lambda i:reference(h,where,co,i)
        for masks in range(1,7):
            for sub in itertools.combinations(sorted({t for i,t in turns}),masks):
                if not any(turns[b][0]-turns[a][0]<L for a,b in minimal(turns,sub)):continue
                signals[code,''.join(sub)]+=1
        for mask in FEATURES:
            choices=[]
            for a,b in minimal(turns,mask):
                z=[(i,t) for i,t in turns[a:b+1] if t in mask]
                first,last=z[0][0],z[-1][0]
                width=last-first+1
                choices.append(width)
                if width>L:continue
                data['sites'].append(dict(**info,set=mask,width=width,first=ref(first),last=ref(last),
                      order=''.join(t for _,t in z),words=' '.join(w[i] for i,_ in z),
                      at=' '.join(str(i+1) for i,_ in z)))
            if choices:
                ordered=[]
                for path in order(turns,mask):
                    z=[turns[i][0] for i in path]
                    ordered.append(z[-1]-z[0]+1)
                    if ordered[-1]<=L:
                        data['ordered'].append(dict(**info,test=mask,width=ordered[-1],first=ref(z[0]),
                               last=ref(z[-1]),words=' '.join(w[i] for i in z),at=' '.join(str(i+1) for i in z)))
                data['widths'].append(dict(**info,test=mask,width=min(choices),ordered=min(ordered,default='')))
        pos=[p for p,_ in turns]
        for i,species_code in species:
            if species_code=='C':continue
            digit=w[i].count('و') if species_code=='P' else 0
            if species_code=='P':
                digit=2 if 'طاووس' in w[i] else 1
            records=(code,species_code,digit,info['known'])
            stats[records]+=1
            seen=set()
            for j,t in turns[bisect_left(pos,i-6):bisect_right(pos,i+6)]:
                if t not in seen:proximity[records,t]+=1
                seen.add(t)
                data['actions'].append(dict(**info,bird=species_code,spelling=digit,form=w[i],ref=ref(i),
                          word=w[j],action=t,other=ref(j),distance=j-i))
    data['summary']=[dict(author=a,bird=s,spelling=p,known=k,total=stats[a,s,p,k],**{
                t:proximity[(a,s,p,k),t] for t in 'RGKDSP'}) for a,s,p,k in sorted(stats)]
    data['lexicon']=[dict(group=t,word=x,**{a:vocab[a,x] for a in ['BH','AB','BB','MS']})
                    for x,t in sorted(keys.items())]
    data['counts']=[dict(group=''.join(k),**{a:signals[a,''.join(k)] for a in ['BH','AB','BB','MS']})
                  for j in range(1,7) for k in itertools.combinations(sorted('RGKDSP'),j)]
    for label,rows in data.items():
        print(label,len(rows))
        if label in ('sites','ordered'):
            for row in rows[:22]:print(*row.values())
        write(out/('wings-'+label+'.csv'),' '.join(rows[0]),rows)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
