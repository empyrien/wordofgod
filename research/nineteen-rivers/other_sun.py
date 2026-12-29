"""Check the continuation in the second excerpt and contextual parallels.
python3 -B other_sun.py RAW OUTPUT
For nearby pairs only the first 250 words of each work are used.
"""
from three_names import SPECIAL,fold,forms,read,write,Path,sys,Counter,defaultdict,itertools
from echo import sequence
import re
from bisect import bisect_left

HERE=Path(__file__).resolve().parent
SECOND='BH00327'
CENTRE='الكل في الكل بالكل'.split()
NAMES=('طائر ديك طاووس','غنا تغنا رنا ترنا','كمال','قالا')
ALLOW=('','و','ف')
MORE=NAMES+('شهدا تعدما',)


def labels():
    for j,words in enumerate(MORE):
        yield {c+a+fold(w):j+1 for c in ALLOW for w in words.split()
                   for a in (('','ال') if j in (0,2) else ('',))}


def queries():
    seek=defaultdict(list)
    for k in read(HERE/'echo-keys.csv')[:19]:
        m=int(k['member'])
        roots=[re.compile('.*'.join(x)) for x in (k['letters'],k['alternative']) if x]
        for name in ('last_subject','first_subject'):
            if not k[name]:continue
            for prefix in ('','ال'):
                for c in ALLOW:
                    seek[c+prefix+fold(k[name]).removeprefix('ال')].append((m,name,roots))
    return seek


def nearby(w,seek):
    # Earliest start. Break ties by earlier end, then position of the subject.
    candidates=[]
    for i,t in enumerate(w):
        for m,which,roots in seek.get(t,()):
            for j in range(max(0,i-4),min(i+5,len(w))):
                if j==i:continue
                v=w[j]
                for reg in roots:
                    if len(v)<=len(reg.pattern.replace('.*',''))+4 and reg.search(v):
                        candidates.append((min(i,j),max(i,j),i,m,which))
                        break
    seen=set()
    for a,b,i,m,key in sorted(candidates):
        if (m,key) in seen:continue
        seen.add((m,key))
        yield dict(member=m,kind=key,noun=i+1,verb=a+b-i+1,subject=w[i],action=w[a+b-i])


def longest(values):
    tails=[]
    for x in values:
        i=bisect_left(tails,x)
        if i==len(tails):tails.append(x)
        else:tails[i]=x
    return len(tails)


def compare(a,sites):
    for method in ('last','first'):
        use_first={13,14,15,16,18} if method=='first' else set()
        hits=[s for s in sites if (s['kind']=='first_subject')==(s['member'] in use_first)]
        if not hits:continue
        values=[s['member'] for s in hits]
        # Upper bound only. Two pairs can share one subject or one action.
        yield dict(**a,method=method,n=len(hits),up=longest(values),down=longest(values[::-1]),
               order=' '.join(map(str,values)),separate=int(
                   len({s[k] for s in hits for k in ['noun','verb']})==2*len(hits)))


def centres(w):
    # Prepositional phrases are units. Permit both في الكل and فيالكل.
    # An attached conjunction is allowed on the first unit only.
    units=('الكل','فيالكل','بالكل')
    for i,x in enumerate(w):
        base=x if x in (*units,'في') else (x[1:] if x.startswith(('و','ف')) else x)
        if base not in (*units,'في'):continue
        j=i
        seen=[]
        while j<len(w) and len(seen)<3:
            s=w[j] if j>i else base
            j+=1
            if s=='في' and j<len(w) and w[j]=='الكل':
                s+=w[j]
                j+=1
            if s not in units:break
            seen.append(units.index(s)+1)
        if set(seen)=={1,2,3}:yield i,j-1,''.join(map(str,seen))


def run(raw,out):
    assert longest([2,3,1,4,4,6])==4
    assert list(centres('في الكل بالكل الكل'.split()))==[(0,3,'231')]
    assert fold('الطّائر') in next(labels())
    assert fold('الطّائر') in queries()
    turns=list(itertools.permutations(('الكل','في الكل','بالكل')))
    assert len({list(centres(' '.join(a).split()))[0][-1] for a in turns})==6
    assert list(centres(CENTRE))==[(0,3,'123')]
    assert list(centres('والكل بالكل في الكل بالكل'.split()))==[(0,3,'132')]
    look=queries()
    find={s:n for d in labels() for s,n in d.items()}
    meta={r['pin']:r['family'] for r in read(raw/'records.csv')}
    outcomes=defaultdict(list)
    counts=Counter()
    ns=Counter()
    for h,blocks in sequence(raw):
        f=meta[h]
        w=[]
        at=[]
        observation=defaultdict(list)
        for p,v in blocks:
            for k,x in enumerate(v,1):
                s=fold(x)
                w.append(s)
                at.append((p,k))
                if s in find:
                    counts[h[:2],s]+=1
                    if h==SECOND:
                        what='1-5' if p<=5 else ('6-16' if p<=16 else 'later')
                        observation[what].append((p,k,s,find[s]))
        if not w:continue
        if h==SECOND:
            for what in ('1-5','6-16','later'):
                print(h,what,observation[what])
            for p,v in blocks:
                if p<=17:outcomes['rhyme'].append(dict(work=h,paragraph=p,words=len(v),
                   final=fold(v[-1]),ending=fold(v[-1])[-2:],
                   hits=' '.join(f'{m}.{k}.{s}' for v0 in observation.values() for j,k,s,m in v0 if p==j)))
        ns[h[:2],int(len(w)>=250)]+=1
        a=dict(work=h,family=f,words=min(len(w),250))
        sites=list(nearby(w[:250],look))
        if len(sites)>=3 or h==SECOND:
            for s in sites:outcomes['near'].append(dict(**a,**s))
        for z in compare(a,sites):outcomes['order'].append(z)
        for i,j,e in centres(w):
            p,k=at[i]
            outcomes['all'].append(dict(work=h,family=f,paragraph=p,word=k,
                   stop='.'.join(map(str,at[j])),order=e,initial=w[i]))
        for i,x in enumerate(w[:-1]):
            if x!='ظهرا':continue
            j=i+1+int(w[i+1]=='و')
            if j<len(w) and w[i+1].startswith('و') and w[j].removeprefix('و').startswith('تظهر'):
                p,k=at[i]
                outcomes['show'].append(dict(work=h,family=f,paragraph=p,word=k,second=w[j]))
    print(ns)
    outcomes['count']=[dict(author=a,word=s,form=find[s],count=counts[a,s])
                          for a in ['BB','BH','AB'] for s in sorted(find)]
    for name,data in outcomes.items():
        if name=='order':
            print(Counter((z['method'],z['n']) for z in data))
            # Omit most short cases from the public table.
            data=[d for d in data if d['n']>=3 or d['work']==SECOND]
        print(name,len(data))
        write(out/('sun-'+name+'.csv'),' '.join(data[0]),data)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
