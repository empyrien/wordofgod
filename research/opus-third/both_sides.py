"""A test of long-range connections with identical local word counts. See both-sides-plan.md.
python3 -B both_sides.py build COLLECTION TRIAL OUT  (OUT is a new directory)
python3 -B both_sides.py test
The masked question builder and scorer are separate.
"""
from array import array
from bisect import bisect_right
from collections import Counter,defaultdict
from functools import lru_cache
from math import log,fsum
from pathlib import Path
import sys
from zlib import crc32

import study as s
import packet as p
import span
from order_check import digest,encoded,put
from read_order import sample


def windows(seq,n):
    return (tuple(seq[i:i+n]) for i in range(len(seq)-n+1))


def identical(left,right,middle):
    """Compare the full multiset at each width, separately inside each of two passages."""
    a,b=left
    x,y=right
    def grams(l,m,r,k):
        return Counter(windows(l+m+r,k))
    maximum=max(len(a),len(b))+len(middle)+max(len(x),len(y))
    first=None
    for k in range(1,maximum+1):
        true=grams(a,middle,x,k)+grams(b,middle,y,k)
        cross=grams(a,middle,y,k)+grams(b,middle,x,k)
        if true!=cross:
            first=k
            break
    assert first is None or first>=len(middle)+2
    if a and b and x and y and a[-1]!=b[-1] and x[0]!=y[0]:
        assert first==len(middle)+2
    if a==b or x==y:
        assert first is None
    return dict(same_through=len(middle)+1,first_difference=first)


def available(c,base,step):
    for n in range(1,11):
        i=base+step*n
        if i<0 or i>=len(c.ids) or not c.ids[i]:
            return n-1
    return 10


def at(c,first,last):
    assert c.rec_at[first]==c.rec_at[last]
    i=available(c,first,-1)
    j=available(c,last,1)
    return dict(pin=c.place(first)[0],family=c.labels[c.rec_at[first]],
                starts=first,ends=last,left=i,right=j)


def written(c,start,last):
    return [[n,i,p.show(w.written),w.key] for n,i,w in c.written(start,last)] if start<=last else []


def extracts(c,pairs,name,kind):
    a=min(t['left'] for t in pairs)
    b=min(t['right'] for t in pairs)
    cases=[]
    for rec in pairs:
        k,j=rec["starts"],rec["ends"]
        l,m,r=written(c,k-a,k-1),written(c,k,j),written(c,j+1,j+b)
        case={key:rec[key] for key in ("pin","family","left","right")}
        case['parts']=[l,m,r]
        cases.append(case)
    reasons=[]
    item=dict(id=name,kind=kind,available=[a,b],sources=cases,excluded=reasons)
    if min(a,b)<4:
        reasons.append("fewer than four matching units on at least one side")
    for key,col in [('keys',3),('shown',2)]:
        aa,mm,bb=zip(*[[[r[col] for r in part if r[col]] for part in t['parts']] for t in cases])
        if key=='keys':
            assert mm[0]==mm[1] and len(aa[0])==len(aa[1])==a and len(bb[0])==len(bb[1])==b
        if mm[0]!=mm[1]:
            reasons.append('different displayed middles')
        if aa[0]==aa[1] or bb[0]==bb[1]:
            reasons.append('indistinguishable '+key+' arm')
        item[key]=dict(common=mm[0]==mm[1],left=aa,middle=mm,right=bb,
                       left_middle_check=identical(aa,bb,mm[0]))
    return item


def earlier(c,trial):
    rows=[r for r in s.frozen_rows(trial/'k7','full') if r['kind']!='held']
    assert len(rows)==11
    loc=span.locate(c,[(r[k]['pin'],*q) for r in rows for k in ("left","right") for q in r[k]["overlap"]])
    out=[]
    seen={}
    for r in rows:
        coords=[tuple(loc[(r[k]['pin'],*q)] for q in r[k]['overlap']) for k in ('left','right')]
        cases=[at(c,*pair) for pair in coords]
        rec=extracts(c,cases,r['id'],r['kind'])
        assert len(rec['keys']['middle'][0])==r['overlap']
        sig=tuple(sorted(coords))
        if sig in seen:
            rec["excluded"].append('same source pair as '+seen[sig])
        else:
            seen[sig]=r['id']
        out.append(rec)
    return out


@lru_cache(maxsize=300000)
def shapes(chunk):
    return [(p.show(w.written),w.normal==s.END) for w in s.spell(chunk)]


class Tape:
    """Intern words. A zero is a record boundary or an explicit omission or terminator."""
    def __init__(self):
        self.forms=[None]
        self.vocabulary={}
        self.seq=array('I',[0])
        self.nums=array('I',[0])
        self.para=array('I',[0])
        self.starts=[]
        self.pins=[]
        self.families=[]
        self.docs=Counter()
        self.runs=[]

    def stop(self):
        if self.seq[-1]!=0:
            self.seq.append(0)
            self.nums.append(0)
            self.para.append(0)

    def append(self,pin,family,texts):
        self.starts.append(len(self.seq))
        self.pins.append(pin)
        self.families.append(family)
        doc=set()
        for n,line in texts:
            i=0
            for j,part in enumerate(s.OMISSION.split(line)):
                if j:
                    self.stop()
                for chunk in part.split():
                    for form,end in shapes(chunk):
                        i+=1
                        if end:
                            self.stop()
                            continue
                        assert form
                        if form not in self.vocabulary:
                            self.vocabulary[form]=len(self.forms)
                            self.forms.append(form)
                        self.seq.append(self.vocabulary[form])
                        self.nums.append(i)
                        self.para.append(n)
                        doc.add(form)
        self.stop()
        self.docs.update(doc)

    def record(self,i):
        assert self.seq[i]
        return bisect_right(self.starts,i)-1

    def text(self,start,n):
        return [self.forms[j] for j in self.seq[start:start+n]]

    def displayed(self,j):
        r=self.record(j)
        start=j-10
        assert start>=0 and len(self.seq[start:start+27])==27 and all(self.seq[start:start+27])
        return dict(pin=self.pins[r],family=self.families[r],
                    positions=[[self.para[u],self.nums[u]] for u in range(start,start+27)])

    def arm_ok(self,i):
        return i>=10 and i+17<=len(self.seq) and 0 not in self.seq[i-10:i+17]

    def twice(self,counts,parts=4):
        # Hash only to choose a partition. Compare the seven integers themselves.
        assert self.seq.itemsize==4
        raw=self.seq.tobytes()
        segments=[]
        first=0
        for i,w in enumerate(self.seq):
            if not w:
                if i-first>=7:
                    segments.append((first,i-6))
                first=i+1
        counts['positions']=sum(y-x for x,y in segments)
        for section in range(parts):
            places={}
            for a,b in segments:
                for j in range(a,b):
                    key=raw[4*j:4*j+28]
                    if crc32(key)%parts!=section:
                        continue
                    prev=places.get(key)
                    if prev is None:
                        places[key]=j
                    elif isinstance(prev,int):
                        places[key]=(prev,j)
                    elif prev:
                        places[key]=()
            counts['distinct']+=len(places)
            for pair in places.values():
                if isinstance(pair,tuple) and pair:
                    counts['exactly twice']+=1
                    yield pair
            del places


def eligible(tape,used,counts):
    shortlist=[]
    for a,b in tape.twice(counts):
        ia,ib=map(tape.record,(a,b))
        if tape.pins[ia][:2]!=tape.pins[ib][:2]:
            counts["different authors"]+=1
            continue
        if tape.families[ia]==tape.families[ib]:
            counts["same family"]+=1
            continue
        if not tape.arm_ok(a) or not tape.arm_ok(b):
            counts["short"]+=1
            continue
        if tape.seq[a-1]==tape.seq[b-1] or tape.seq[a+7]==tape.seq[b+7]:
            counts["same immediate word"]+=1
            continue
        w=tuple(tape.text(a,7))
        assert w==tuple(tape.text(b,7))
        sets=[set(windows(tape.text(j-10,27),7)) for j in (a,b)]
        if sets[0]&sets[1]!={w}:
            counts["more shared wording"]+=1
            continue
        if used&(sets[0]|sets[1]):
            counts["used in earlier display"]+=1
            continue
        hashcode=digest(('both-sides-1/'+' '.join(w)).encode())
        shortlist.append((hashcode,a,b))
        counts["available "+tape.pins[ia][:2]]+=1
    return sorted(shortlist)


def chosen(tape,shortlist,counts):
    selected=[]
    old_families=set()
    old_words=set()
    for key,a,b in shortlist:
        r=[tape.record(j) for j in (a,b)]
        families={tape.families[j] for j in r}
        author=tape.pins[r[0]][:2]
        if families&old_families:
            counts["family already selected"]+=1
            continue
        both=[tape.text(j-10,27) for j in (a,b)]
        gram=set(windows(both[0],7))|set(windows(both[1],7))
        if gram&old_words:
            counts["seven words already selected"]+=1
            continue
        if counts["kept "+author]>=8:
            counts["full "+author]+=1
            continue
        old_families.update(families)
        old_words.update(gram)
        counts["kept "+author]+=1
        l=[t[:10] for t in both]
        m=[t[10:17] for t in both]
        u=[t[17:] for t in both]
        assert m[0]==m[1]
        selected.append(dict(id=key,kind="calibration",author=author,
                             sources=[tape.displayed(j) for j in (a,b)],excluded=[],
                             shown=dict(left=l,middle=m,right=u,common=True,left_middle_check=identical(l,u,m[0]))))
    return selected


def word_weight(item,tape):
    # Cancel words shared with the right or left on both alternatives algebraically.
    a,b=map(set,item['shown']['left'])
    x,y=map(set,item['shown']['right'])
    n=len(tape.pins)
    def score(w):
        return log((n+1)/(tape.docs[w]+1))
    def term(left,right):
        return sorted(left&right)
    genuine=term(a,x)+term(b,y)
    swapped=term(a,y)+term(b,x)
    common=Counter(genuine)&Counter(swapped)
    def reduced(ls):
        return sorted((Counter(ls)-common).elements())
    # With equal numbers of factors, the denominator comparison is exact.
    def factors(ls):
        prod=1
        for w in ls:
            prod*=tape.docs[w]+1
        return prod
    left=(n+1)**len(genuine)*factors(swapped)
    right=(n+1)**len(swapped)*factors(genuine)
    return dict(original=genuine,crossed=swapped,distinct_original=reduced(genuine),distinct_crossed=reduced(swapped),
                original_weight=fsum(map(score,genuine)),crossed_weight=fsum(map(score,swapped)),
                docs={w:tape.docs[w] for w in sorted(set(genuine+swapped))},
                verdict="original" if left>right else "crossed" if left<right else "tie")


def build(collection,root,out):
    keys,data,seed=sample(root)
    c=s.collection(collection)
    audits=earlier(c,root)
    used=set()
    for variants in data.values():
        for seq in variants.values():
            used.update(windows([p.show(r[2]) for r in seq],7))
    banned=set(f for v in keys.values() for f in v['families'])
    for a in audits:
        d=a['shown']
        for i in range(2):
            used.update(windows(d['left'][i]+d['middle'][i]+d['right'][i],7))
            banned.add(a['sources'][i]['family'])
    t=Tape()
    for pin,fam,paragraphs in zip(c.pins,c.labels,c.texts):
        if fam not in banned:
            t.append(pin,fam,paragraphs)
    del c
    shapes.cache_clear()
    counts=Counter()
    shortlist=eligible(t,used,counts)
    sample_pairs=chosen(t,shortlist,counts)
    for item in audits+sample_pairs:
        if not item['excluded']:
            item['measure']=word_weight(item,t)
    summary=dict(orders=seed,removed=sorted(banned),documents=len(t.pins),
                 distinct=len(t.docs),earlier_grams=len(used),counts=counts)
    out.mkdir(exist_ok=False)
    put(out/'summary.json',encoded(summary))
    put(out/'early.json',encoded(audits))
    put(out/'calibration.json',encoded(sample_pairs))


def check():
    for n in range(1,11):
        assert identical(['ab','xy'],['cd','kl'],'m'*n)['first_difference']==n+2
        assert identical(['ab','xb'],['cd','cl'],'m'*n)['first_difference']==n+4
        assert identical(['a','a'],['cd','ef'],'m'*n)['first_difference'] is None
    t=Tape()
    m=list("ابتثجحخ")
    for i,(l,r) in enumerate([('ع','ف'),('ب','س')]):
        texts=[(1,' '.join([l]*10+m+[r]*10))]
        t.append('BB'+str(i),str(i),texts)
    for k in (1,2,4):
        cnt=Counter()
        found=eligible(t,set(),cnt)
        sample_pairs=chosen(t,found,cnt)
        assert len(sample_pairs)==1 and cnt['positions']==42
        a=sample_pairs[0]
        assert a['shown']['middle']==[m,m]
        assert word_weight(a,t)['verdict']=='tie'
        a['shown']['right'][0]=a['shown']['left'][0]
        assert word_weight(a,t)['verdict']=='original'
    t.append("BH3","3",[(1,' '.join(m))])
    assert not eligible(t,set(),Counter())
    t2=Tape()
    t2.append("B0","B0",[(1,' '.join(m[:3]))])
    t2.append("B1","B1",[(1,' '.join(m[3:]))])
    assert not list(t2.twice(Counter()))


if __name__=='__main__':
    check()
    if sys.argv[1]=='build':
        build(*(Path(z) for z in sys.argv[2:]))
    elif sys.argv[1]!='test':
        raise SystemExit(__doc__)
