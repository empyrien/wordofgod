"""Arabic spelling pairs in source order. See motion-plan.md.
python3 -B motion.py RAW OUT
"""
from seven import fold,shapes,read,write,Path,sys,re,Counter,defaultdict,lru_cache
from bisect import bisect_right
import itertools

MOTIF='BH07152'


@lru_cache(maxsize=262144)
def forms(t,strict):
    if strict:return (t[2:],) if t.startswith('ال') else ()
    if not t:return ()
    s=[t]
    if t.startswith(('و','ف')):s.append(t[1:])
    return tuple(sorted({v for k in s for v in (k,k.removeprefix('ال')) if v}))


@lru_cache(maxsize=262144)
def tags(t,strict):
    out=set()
    for v in forms(t,strict):
        if len(v)==5 and v.startswith('مت'):out.add(('400','down',v[2:]))
        if len(v)==4:
            if v.startswith('م'):out.add(('400','up',v[1:]))
            if v[2]=='ي':out.add(('9','down',v[:2]+v[3:]))
            if v[1]=='ا':out.add(('9','up',v[0]+v[2:]))
    return tuple(sorted(out))


def pairs(w,strict):
    loc=defaultdict(list)
    out=[]
    for j,v in enumerate(w):
        for lab,d,key in tags(v,strict):
            other='down' if d=='up' else 'up'
            for i in reversed(loc.get((lab,other,key),())):
                if j-i>12:break
                # Do not count the same written form twice if a base is ambiguous.
                if w[i]!=w[j]:out.append((i,j,lab,other,key))
            loc[lab,d,key].append(j)
    return sorted(out)


def site(h,f,p,w,strict):
    pairs_here=pairs(w,strict)
    for i,j,lab,d,key in pairs_here:
        shape='ال'+key
        near=w[j+1:j+13]
        yield 'pairs',dict(work=h,family=f,paragraph=p,strict=int(strict),first=i+1,last=j+1,
              delta=lab,direction=d,base=key,same_bare=int(shape in near),
              near_motion=int(lab=='9' and key=='علم' and any(
                           bool(set(forms(t,False))&{'تحرك','متحرك','محرك'}) for t in w[max(0,i-12):j+13])))
        for a,b,other,delta,base in pairs_here:
            if other==lab or base==key or a<=j or b-j>36:continue
            tight=lab=='400' and j==i+1 and a==i+2 and b==i+6
            yield 'double',dict(work=h,family=f,paragraph=p,strict=int(strict),first=i+1,last=j+1,
                 next=a+1,stop=b+1,left=lab,direction=d,base=key,right=other,second=delta,root=base,
                 within12=int(b-j<=12),seven=int(tight),
                 verb=int(tight and w[i+4]=='ت'+key),
                 two_particles=int(tight and w[i+3]=='قد' and w[i+5]=='به'),
                 ending=int('ال'+base in w[b+1:b+13]))

def contiguous(w):
    """A join-insensitive check with boundaries fixed at the outside edges.
    Strict seven-word Pen comparison fixes the observed particles in slots 4 and 6
    and allows any 3-letter ABC or DEF.
    """
    b=''.join(w)
    if len(b)<29:return
    offsets=list(itertools.accumulate(map(len,w),initial=0))
    at={v:j for j,v in enumerate(offsets)}
    for rule,article,pattern in COMPACT:
        for m in pattern.finditer(b):
            s,t=m.start(),m.end('all')
            if s in at and t in at:
                yield dict(rule=rule,article=int(bool(article)),start=at[s]+1,stop=at[t],
                       base=m['x']+m['y']+m['z'],root=m.groupdict().get('d','')+
                             m.groupdict().get('e','')+m.groupdict().get('f',''))


def make():
    patterns=[]
    for a in ('ال',''):
        s=['ا(?P<x>.)(?P<y>.)(?P<z>.)','XYاZ','XاYZ','XYيZ','متXYZ','مXYZ','مXYZ']
        mark=lambda t:t.translate(str.maketrans({c:'(?P='+c.lower()+')' for c in 'XYZDEF'}))
        seq=a+('[وف]?'+a).join(mark(x) for x in s)
        patterns.append(('forms',a,re.compile('(?=(?P<all>'+seq+'))')))
    for x,y in itertools.product(['down','up'],repeat=2):
        m=['المت','الم'] if x=='down' else ['الم','المت']
        t=m[0]+'(?P<x>.)(?P<y>.)(?P<z>.)'+m[1]+'XYZ'
        if y=='down':
            t+='ال(?P<d>.)(?P<e>.)ي(?P<f>.)قدتXYZبهالDاEF'
        else:
            t+='ال(?P<d>.)ا(?P<e>.)(?P<f>.)قدتXYZبهالDEيF'
        patterns.append(('pen_'+x+'_'+y,'ال',re.compile('(?=(?P<all>'+mark(t)+'))')))
    return patterns


COMPACT=make()


def verify():
    w='المتحرك المحرك العليم قد تحرك به العالم و ظهر به ما كان مكنونا في كنز العلم'.split()
    for strict in (0,1):
        events=[r for rule,r in site('a','a',1,w,strict) if rule=='double']
        assert len(events)==1 and all(events[0][k] for k in ('seven','verb','two_particles','ending'))
    assert len(list(contiguous(w)))==1
    z=' و '.join(shapes('وحد'))
    for t in (z,z.replace('واحد و','واحدو'),z.replace(' و ',' وال').replace('اوحد','الاوحد')):
        assert len(list(contiguous(t.split())))==1
    assert not list(contiguous(z.replace('وحاد','دحاد').split()))
    assert not list(contiguous(('غير'+z).split()))
    assert pairs('الطريق الطارق'.split(),1)==[(0,1,'9','down','طرق')]


def main(raw,out):
    verify()
    fam={r['pin']:r['family'] for r in read(raw/'records.csv')}
    data=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if not line.startswith(('BB','BH','AB')):continue
        h,p,*w=line.split()
        w=list(map(fold,w))
        for strict in (1,0):
            for kind,r in site(h,fam[h],p,w,strict):data[kind].append(r)
        for row in contiguous(w):
            data['compact'].append(dict(work=h,paragraph=p,status='as_is',**row))
        if h=='BB00001' and p=='1385':
            assert w.count('دحاد')==1
            w[w.index('دحاد')]='وحاد'
            for row in contiguous(w):
                data['compact'].append(dict(work=h,paragraph=p,status='example_repaired',**row))
    assert any(q['status']=='example_repaired' for q in data['compact'])
    totals=[]
    for writer in ('BB','BH','AB'):
        for strict in (1,0):
            a={k:[r for r in data[k] if r['work'].startswith(writer) and r['strict']==strict]
                for k in ('pairs','double')}
            for direction in ('up','down'):
                for tag in ('400','9'):
                    p=[r for r in a['pairs'] if r['delta']==tag and r['direction']==direction]
                    groups={'all':p,'adjacent':[r for r in p if r['first']+1==r['last']]}
                    if tag=='9':
                        groups['knowledge']=[r for r in p if r['base']=='علم']
                        groups['knowledge_near_motion']=[r for r in p if r['near_motion']]
                    for turn in ('up','down'):
                        q=[r for r in a['double'] if r['left']==tag and
                           r['direction']==direction and r['second']==turn]
                        groups['both36_'+turn]=q
                        groups['both12_'+turn]=[r for r in q if r['within12']]
                        if tag=='400':groups['seven_'+turn]=[r for r in q if r['seven']]
                    for label,pick in groups.items():
                        total=len(pick)
                        totals.append(dict(author=writer,strict=strict,delta=tag,direction=direction,
                           group=label,events=total,families=len({r['family'] for r in pick}),
                           outside=len({r['family'] for r in pick if r['family']!=fam[MOTIF]}),
                           roots=len({r['base'] for r in pick}),
                           with_base=sum(r.get('ending',r.get('same_bare',0)) for r in pick)))
    for name,rows in [*data.items(),('totals',totals)]:
        print(name,len(rows),flush=True)
        write(out/('motion-'+name+'.csv'),' '.join(rows[0]),rows)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
