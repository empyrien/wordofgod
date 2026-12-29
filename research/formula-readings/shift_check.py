"""Check apparent changes of source even when spaces and spellings disagree.
python3 -B shift_check.py COLLECTION RAW BRL_XHTML OUT
"""
import csv,random,sys
from collections import defaultdict
from pathlib import Path
import source_shift as so
from physician import save

def distances(q,peer,free):
    """Unit edit cost to each prefix end. If free, the peer may start anywhere."""
    assert q
    eq=defaultdict(int)
    for i,x in enumerate(q):eq[x]|=1<<i
    last=1<<(len(q)-1)
    pos=-1;neg=0;cost=len(q)
    yield cost
    for t in peer:
        v=eq[t]|neg
        h=(((eq[t]&pos)+pos)^pos)|eq[t]
        hp=neg|~(h|pos)
        hn=pos&h
        cost+=bool(hp&last)-bool(hn&last)
        hp=(hp<<1)|int(not free)
        pos=(hn<<1)|~(v|hp)
        neg=hp&v
        yield cost

def nearest(q,peer):
    """Minimum, then earliest endpoint, then shortest substring at that endpoint."""
    cost,end=min((d,i)for i,d in enumerate(distances(q,peer,True)))
    options=peer[max(0,end-len(q)-cost):end][::-1]
    width=next(i for i,d in enumerate(distances(q[::-1],options,False)) if d==cost)
    return cost,end-width,end

def plain(q,s,free):
    row=list(range(len(q)+1))
    for j,c in enumerate(s,1):
        u=[0 if free else j]
        for i,b in enumerate(q,1):
            u.append(min(row[i-1]+(b!=c),row[i]+1,u[-1]+1))
        row=u
    return row[-1]

def checks():
    assert nearest('علي','ياعلي')==(0,2,5)
    assert nearest('حرف','حرف')==(0,0,3)
    assert nearest('abcd','00ab1cd00')==(1,2,7)
    rnd=random.Random(102735)
    for _ in range(100):
        a=''.join(rnd.choices('abc',k=rnd.randrange(1,13)))
        b=''.join(rnd.choices('abc',k=rnd.randrange(0,15)))
        for f in (False,True):
            assert list(distances(a,b,f))==[plain(a,b[:j],f)for j in range(len(b)+1)]
        d,x,y=nearest(a,b)
        assert plain(a,b[x:y],False)==d==min(distances(a,b,True))
    assert covered(['ab','cd','ef'],['xb','cde'],4,'compact')==2
    assert covered(['ab','cd','ef'],['xb','cdef'],4,'compact')==6
    assert covered(['aa','bb','cc'],['bb','cc','aa'],2,'word')==6

def compact(words,fold=False):
    a=''.join(words).replace('\u0674','')
    return a.replace('ة','ه') if fold else a

def covered(w,v,n,mode):
    anyletters=mode!='word'
    if anyletters:
        fold=mode=='fold'
        keys=[compact([p],fold)for p in w]
        u=''.join(keys);t=compact(v,fold)
    else:
        keys=['1']*len(w);u=tuple(w);t=tuple(v)
    grams={t[j:j+n]for j in range(len(t)-n+1)}
    marks=[0]*len(u)
    for i in range(len(u)-n+1):
        if u[i:i+n]in grams:marks[i:i+n]=[1]*n
    a=z=0
    for i,k in enumerate(keys):
        if k and all(marks[a:a+len(k)]):z|=1<<i
        a+=len(k)
    return z

def main(collection,raw,brl,out):
    checks()
    cases=list(csv.DictReader((out/'shift-cases.csv').open()))
    vocab={}
    names,fam,pp,t,bounds,links=so.documents(collection,raw,brl,vocab=vocab)
    words=list(vocab)
    hits,coverage=so.evidence(t,bounds)
    lookup={p:i for i,p in enumerate(names)}
    def run(u,v):return [words[i]for i in t[u:v].tolist()]
    def doc(j):return run(bounds[j],bounds[j+1])
    edits=[];support=[];scores=[]
    for r in cases:
        i=lookup[r['work']]
        a,b=next((u,v)for ref,u,v in pp[i]if ref==r['reference'])
        w=run(a,b)
        ref=r['reference']
        left,right=lookup[r['left']],lookup[r['right']]
        direct=links[i]|{x for x,ps in enumerate(links)if i in ps}
        peers={j:m.bit_count()for j,m in so.partial(hits,i,a,b).items()if m.bit_count()>=30}
        cuts=sorted({int(r[k]) for k in ('first','last')})
        for j in sorted(set(peers)|direct|{left,right}):
            v=doc(j)
            assert j!=i
            section=[('all',0,len(w))]
            which='L' if j==left else 'R' if j==right else '-'
            if which!='-':
                for k in cuts:section.extend([('before',0,k),('after',k,len(w))])
            meta=dict(work=names[i],ref=ref,source=names[j],side=which,own_ref=int(j in direct),
                      hits=peers.get(j,0),peer_family=fam[j])
            for tag,l,h in section:
                q=compact(w[l:h])
                d,x,y=nearest(q,compact(v))
                edits.append(dict(**meta,section=tag,first=l+1,last=h,
                       query_chars=len(q),edits=d,rate=round(d/len(q),6),within10=int(10*d<=len(q)),
                       peer_char_start=x+1,peer_char_end=y))
            support.append(dict(**meta,matched_in_whole=coverage[i].get(j,0),
                     total=bounds[i+1]-bounds[i]))
        for mode in ('word','compact','fold'):
            for n in ((8,12,16)if mode=='word' else (32,48,64)):
                z={j:covered(w,doc(j),n,mode)for j in (left,right)}
                v=so.best(z,len(w),names,fam,False)
                scores.append(dict(work=names[i],ref=ref,mode=mode,n=n,words=len(w),
                    left=z[left].bit_count(),right=z[right].bit_count(),
                    both=(z[left]&z[right]).bit_count(),either=(z[left]|z[right]).bit_count(),
                    found=int(bool(v)),swapped=int(bool(v and v['left']==names[right])),
                    gain=v['gain']if v else '',cuts=v['cuts']if v else ''))
    save(out/'shift-edits.csv',edits)
    save(out/'shift-support.csv',support)
    save(out/'shift-spelling.csv',scores)
    print('rows',len(edits),len(support),len(scores))
    for r in edits:
        if r['side']!='-'or r['within10']:print(*(r[k]for k in ('work','source','first','last','edits','query_chars','rate','own_ref')))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
