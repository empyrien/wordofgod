"""The next written word after the cry, all failures retained.
python3 -B cry.py RAW PREPARED OLDER_TSV OUTPUT
"""
from wings import lexicon,positions,reference,corpora,clauses,dictionaries,KNOWN,Counter,defaultdict
from wings import sys,read,write,Path,itertools,fold,L,minimal
from math import comb


def books(raw,prep,older):
    coords=positions(prep)
    families={r['pin']:r['family'] for r in read(raw/'records.csv')}
    omit={families[x] for x in KNOWN}
    for group,h,w,where in corpora(raw,prep):
        if not w:continue
        code='MS' if where is None else h[:2]
        family=families[h] if where is not None else h
        ref=lambda i:reference(h,where,coords,i)
        yield dict(author=code,work=h,family=family,known=int(family in omit)),w,ref
    for h,rows in itertools.groupby((s.split() for s in older.open()),lambda a:a[0]):
        points=[(int(p),k,fold(x)) for _,p,*v in rows for k,x in enumerate(v,1)]
        w=[x for _,_,x in points]
        yield dict(author=h[:2],work=h,family=h,known=0),w,lambda i: '%d.%d'%points[i][:2]


def vote(counts,group,name,k):
    kinds=['P','R','D']
    retained=[]
    for (author,family,known),x in counts.items():
        if author not in group or known==1:continue
        birds={s for s,v in x}
        if len(birds)==1:retained.append((next(iter(birds)),any(v==k or (k=='allS' and v in ('T','S')) for s,v in x)))
    x=[r for s,r in retained if s=='P']
    y=[r for s,r in retained if s!='P']
    n=len(x)+len(y)
    m=sum(x)+sum(y)
    p=sum(comb(len(x),i)*comb(len(y),m-i) for i in range(sum(x),min(len(x),m)+1))/comb(n,m)
    return dict(group=name,rule=k,peacock=len(x),other=len(y),with_p=sum(x),with_other=sum(y),
           reference_tail=format(p,'.9g'))


def run(raw,prep,older,out):
    keys=lexicon()
    _,__,animals=dictionaries(clauses(raw))
    labels=defaultdict(list)
    counts=Counter()
    after=Counter()
    events=defaultdict(set)
    material=Counter()
    for base,w,ref in books(raw,prep,older):
        a,h,f,z=base.values()
        material[a,'works']+=1
        material[a,'words']+=len(w)
        seen=[]
        obs=[]
        for i,x in enumerate(w):
            b=animals.get(x)
            k=keys.get(x)
            if b and b!='C':
                v=w[i-1] if i else ''
                t=keys.get(v,'')
                letter='T' if v in ('تشهق','وتشهق','فتشهق') else t
                events[a,f,z].add((b,letter))
                counts[a,z,b,'all']+=1
                if t:
                    counts[a,z,b,t]+=1
                    labels['birds'].append(dict(**base,bird=b,pos=ref(i),noun=x,action=t,previous=v))
            if not k:continue
            obs.append((i,k))
            if k!='S':continue
            literal=x=='تشهق'
            prefix=x in ('تشهق','وتشهق','فتشهق')
            y=w[i+1] if i+1<len(w) else ''
            peacock=animals.get(y)=='P'
            before=w[max(0,i-25):i]
            later=w[i+2:i+27]
            nearby=before+later
            match=lambda seq:[t for t in seq if keys.get(t) in ('G','R')]
            more=lambda seq:[t for t in seq if 'غرد' in t or 'دلع' in t]
            if prefix:
                after[a,z,y]+=1
            labels['sites'].append(dict(**base,word=i+1,ref=ref(i),form=x,literal=int(literal),
                 narrow=int(prefix),following=y,peacock=int(peacock),left=len(before),right=len(later),
                 sound_left=len(match(before)),sound_right=len(match(later)),
                 extra_left=len(more(before)),extra_right=len(more(later))))
        if a in ('SA','SK'):
            for mask in ('SDK','RGKDS','SDKP'):
                for i,j in minimal(obs,mask):
                    if obs[j][0]-obs[i][0]<L:
                        labels['older'].append(dict(work=h,test=mask,first=ref(obs[i][0]),last=ref(obs[j][0])))
    for a in sorted({r[0] for r in material}):
        print(a,material[a,'works'],material[a,'words'])
        for z in sorted({r['known'] for r in labels['sites'] if r['author']==a}):
            block=[r for r in labels['sites'] if r['author']==a and r['known']==z]
            for mode in ('literal','narrow','all'):
                s=[r for r in block if mode=='all' or r[mode]]
                yes=[q for q in s if q['peacock']]
                labels['totals'].append(dict(author=a,known=z,rule=mode,n=len(s),yes=len(yes),
                   sound=sum(q['sound_left']+q['sound_right']>0 for q in yes),
                   extra=sum(q['extra_left']+q['extra_right']>0 for q in yes),
                   either=sum(q['sound_left']+q['sound_right']+q['extra_left']+q['extra_right']>0 for q in yes)))
            for b in ('P','R','D'):
                labels['first'].append(dict(author=a,known=z,bird=b,total=counts[a,z,b,'all'],
                            **{k:counts[a,z,b,k] for k in 'SKDPRG'}))
        for k in ['T','allS']:
            labels['families'].append(vote(events,[a],a,k))
    labels['after']=[dict(author=a,known=z,word=t,count=c) for (a,z,t),c in sorted(after.items())]
    print('prior writing',labels.get('older',[])[:8])
    for entries in labels['totals']:
        if entries['rule']=='narrow':print(*entries.values())
    for name,data in labels.items():
        if data:write(out/('cry-'+name+'.csv'),' '.join(data[0]),data)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
