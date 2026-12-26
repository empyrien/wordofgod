"""Compare four fixed series of lexical associations. python3 -B columns.py RAW PREP OLDER OUT QURAN
Keep coordinates, never restore untyped words. Only the initial order and the two
successors are explicit in IX.4. See the three dated checkpoints.
"""
from measure import R,write,fold,json,Path,Counter,sys
from short_promise import all_books
from collections import defaultdict
from functools import lru_cache
from itertools import groupby
from random import Random
from csv import DictReader
import re

BASE=Path(__file__).resolve().parent
SOURCE='BB00003'
SPLIT=[(3531,3539),(3542,3545),(3548,3550),(3553,3558)]
SEED=649821
B=999
GAP=8


def vocabulary():
    entries=defaultdict(list)
    for line in (BASE/'forms.txt').read_text().splitlines():
        row,terms=line.split(maxsplit=1)
        for i,group in enumerate(terms.split('|')):
            for word in group.split():
                word=fold(word).replace('ة','ه')
                for suffix in ('',*'ه ها ك ي هم كم نا هن كن هما كما'.split()):
                    stems=[word]
                    if suffix:
                        if word.endswith('ه'):stems.append(word[:-1]+'ت')
                        if word.endswith('ء'):stems.append(word[:-1]+'ي')
                    for stem in stems:
                        for c in ('','و','ف'):
                            for pre in ('','ب','ك','ل','ال','بال','كال','لل'):
                                entries[c+pre+stem+suffix].append((bool(c+pre+suffix),row,bool(i)))
    lex={}
    for x,ys in entries.items():
        best=min(i for i,_,_ in ys)
        choice={r for i,r,k in ys if i==best}
        if len(choice)==1:lex[x]=(choice.pop(),any(k for i,r,k in ys if i==best))
    refs=[[],[],[],[]]
    for line in (BASE/'two-columns-plan.md').read_text().splitlines():
        if re.match(r'^\|\d+\|',line):
            for j,v in enumerate(line.split('|')[2:6]):
                if v!='—':
                    refs[j].append((lex[fold('دوام' if v=='دوم' else v).replace('ة','ه')][0],int(line.split('|')[1])))
    assert [len(r)for r in refs]==[21,20,21,21]
    assert all(len(r)==len(set(k for k,j in r)) for r in refs)
    seqs={chr(65+i):''.join(k for k,j in r)for i,r in enumerate(refs)}
    rows={chr(65+i):[j for k,j in r]for i,r in enumerate(refs)}
    return lex,seqs,rows


LEX,REF,ROWS=vocabulary()
DIAG={h:{s[i:i+2]for i,n in enumerate(ROWS[h]) if n in (6,7,8,9,13,14)}for h,s in REF.items()}


def queries():
    rand=Random(SEED)
    tests={key:[s]+[''.join(rand.sample(s,len(s))) for _ in range(B)] for key,s in REF.items()}
    actual=defaultdict(list)
    for k,s in REF.items():
        for i in range(len(s)):
            for j in range(i+1,len(s)+1):actual[s[i:j]].append((k,i))
    allowed=set()
    for seqs in tests.values():
        for s in seqs:
            for i in range(len(s)):
                for j in range(i+1,len(s)+1):
                    allowed.add(s[i:j])
    return tests,actual,allowed


def intervals(t,allowed,seen=None,actual=None):
    # Keep only the latest end for every distinct partial series.
    # Once we have reached position j any earlier end can never do better.
    active={}
    for i,s in t:
        new={s:(i,)} if s in allowed else {}
        expired=[]
        for k,pos in active.items():
            if i-pos[-1]>GAP:expired.append(k)
            elif k+s in allowed:new[k+s]=pos+(i,)
        for k in expired:del active[k]
        active.update(new)
        if seen is not None:seen.update(new)
        if actual is not None:
            for k,pos in new.items():
                if k in actual:yield k,pos


def longest(query,seen):
    best=0
    for p in range(len(query)):
        while p+best<len(query) and query[p:p+best+1]in seen:best+=1
    return best


def test():
    assert LEX['رحمته'][0]=='R' and LEX['مشيتك'][0]=='M'
    assert LEX['تماميه']==('E',True)
    q='abcde'
    allowed={q[k:j]for k in range(len(q))for j in range(k+1,len(q)+1)}
    g=Random(1234)
    for _ in range(300):
        given=sorted(zip(g.sample(range(200),25),g.choices(q,k=25)))
        seen=set()
        paths=list(intervals(given,allowed,seen,allowed))
        def naive(loc=0,s='',prev=-1,acc=None):
            if s:acc.add(s)
            for i in range(loc,len(given)):
                j,x=given[i]
                if prev>=0 and j-prev>GAP:return
                if s+x in allowed:naive(i+1,s+x,j,acc)
        exact=set();naive(acc=exact)
        assert exact==seen
        assert longest(q,seen)==max(map(len,exact))
        assert {k for k,p in paths}==exact
        for k,p in paths:
            assert len(p)==len(k)
            assert all(0<j-i<=GAP for i,j in zip(p,p[1:]))


def record(a,h,f,ref,ps,k,idx,seq,kind,section=''):
    ids=ROWS[k][idx:idx+len(ps)]
    diag=any(pair in seq for pair in DIAG[k])
    return dict(author=a,work=h,family=f,part=section,mode=kind,reference=k,span=len(ps),
        from_row=ids[0],to_row=ids[-1],first=ref(ps[0]),last=ref(ps[-1]),
        positions=' '.join(str(p+1) for p in ps),sequence=seq,
        distinctive=int(diag),bounty=int('P'in seq))


def groups(cases):
    # Same author, work, mode and reference. Remove only contained strings.
    given=set()
    for ps in sorted(cases,key=lambda p:(-len(p),p[-1])):
        if ps not in given:
            yield cases[ps]
            for i in range(len(ps)):
                for j in range(i+12,len(ps)+1):given.add(ps[i:j])


def inspect(a,h,f,ref,hits,keys,actual,seen,mode,section=''):
    best={};long=defaultdict(dict)
    def segments():
        if mode=='bounded':
            return (g for k,g in groupby(hits,key=lambda pair:str(ref(pair[0]))
                    if a=='MS'else str(ref(pair[0])).split('.')[0]))
        return (hits,)
    for group in segments():
        for seq,ps in intervals(group,keys,seen,actual):
            if len(seq)<2:continue
            for k,i in actual[seq]:
                r=[k]
                if section and any(pair in seq for pair in DIAG[k]):r.append(k+'*')
                for z in r:
                    if z not in best or len(ps)>best[z]['span']:
                        best[z]=record(a,h,f,ref,ps,k,i,seq,mode+('_pair' if z.endswith('*')else ''),section)
                if len(ps)>=12:long[k][ps]=record(a,h,f,ref,ps,k,i,seq,mode,section)
    return best,[r for k in long for r in groups(long[k])]


def compare(roll,tests,out):
    results=[];null=[]
    for a in sorted(roll):
        for k,tt in tests.items():
            scores=[longest(s,roll[a]) for s in tt]
            p=sum(k>=scores[0]for k in scores)/len(scores)
            results.append(dict(group=a,reference=k,longest=scores[0],null_max=max(scores[1:]),p=p))
            for n,count in sorted(Counter(scores[1:]).items()):null.append(dict(group=a,reference=k,span=n,count=count))
    acc=0.
    for i,r in enumerate(sorted(results,key=lambda r:r['p'])):
        acc=max(acc,min(1,r['p']*(len(results)-i)))
        r['holm']=round(acc,8)
    write(out/'column-tests.csv',results)
    write(out/'column-null.csv',null)
    print([(r['group'],r['reference'],r['longest'],r['p'],r['holm']) for r in results])

def main(raw,prep,older,out,q):
    tests,actual,allowed=queries()
    roll=defaultdict(set)
    stats=defaultdict(Counter)
    results=[];chains=[];focus=[];tally=Counter()
    print(REF,len(LEX),len(allowed),flush=True)
    for base,w,ref in all_books(raw,prep,older,q):
        h,a,f=[base[k]for k in ('work','author','family')]
        group=('prior' if a in ('SA','SK') else a)
        tally[a]+=len(w)
        terms=[(i,m)for i,x in enumerate(w) if (m:=LEX.get(x.replace('ة','ه')))]
        if h==SOURCE:
            for n,(lo,hi) in enumerate(SPLIT,1):
                sub=[(i,s)for i,(s,_) in terms if lo<=int(ref(i).split('.')[0])<=hi]
                best,_=inspect(a,h,f,ref,sub,actual,actual,None,'full',n)
                focus.extend(best.values())
                print(n,[(key,r['sequence'])for key,r in best.items()],flush=True)
        info=stats[a]
        info['works']+=1
        info['words']+=len(w)
        info['hits']+=len(terms)
        for kind in ('full','bounded','long','without_p'):
            sub=[(i,s)for i,(s,t) in terms if (kind!='long' or t)and(kind!='without_p' or s!='P')]
            test=kind=='full' and group in ('BB','BH','AB','prior')and h!=SOURCE
            hits,long=inspect(a,h,f,ref,sub,allowed if test else actual,actual,
                roll[group] if test else None,kind)
            for z,r in hits.items():
                if r['span']>=4:results.append(r)
                if r['span']>=6:info[kind+'6']+=1
            if kind=='full':chains.extend(long)
    assert len(roll)==4
    compare(roll,tests,out)
    write(out/'column-focus.csv',focus)
    write(out/'column-maxima.csv',results)
    write(out/'column-chains.csv',chains)
    write(out/'column-summary.csv',[dict(author=a,**s)for a,s in sorted(stats.items())])
    print(tally,len(results),len(chains),Counter(r['author']for r in chains))


if __name__=='__main__':
    test()
    main(*map(Path,sys.argv[1:]))
