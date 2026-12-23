"""Predeclared comparisons near VIII.17. See annual-screens.md.

Run with no arguments for invented-only tests, or pass collection and output directories.
All locations are 1-based (paragraph.word) in the retained token stream.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import argparse
import re

from annual import ANNUAL, PLACE, compact, numbers
from fard import NUM, NUMBER, PREFIX, QUANTITY, inclusion, parts, save, tokenize
from gold import example, loc, numeric

PRAYER="BB00299"
PERSIAN="BB00001"
ARABIC="BB00020"
CORE=(PRAYER,27)
JOBS=("word","removed","letters")
# Literal matches, fused spellings and overlap possible. Different phrases
# can start on different letters inside a typographic word.
SCREENS={
    "every":re.compile("كل(?:ال)?(?:حروف|حرف)"),
    "sum":re.compile("(?:عدد|جمع)(?:ال)?(?:حروف|حرف)"),
    "two":re.compile("ها(?:ئ|ي|ء)?[اي]ن"),
    "hidden":re.compile("عشر(?:ه|ي)?(?:ال)?غيب"),
}
ADD=re.compile("جمع|ضم|زيد|زاد|زياد|افزود|اضافه")
DOWN=re.compile("نزول|تنزل|نازل|نزل|انزل")
NUMERAL=re.compile("عدد|حساب")
LETTER=re.compile("حرف|حروف|ابجد")
FUSED=re.compile("يوزنونسته|بشش|اگرسته|خمسوتسع[يو]ن|نودوپنج")
PART=re.compile(PREFIX+"(?:سدس|ششم)(?:ه|ها|هما|هماو|ي|ا)?")
SPECIFIC={
    "sixth":PART,
    "19":re.compile("نوزده|تسعه?عشر"),
    "each":re.compile("عدد(?:ال)?هاء?"),
    "letters":re.compile("حروف|حرف|ها[ئيء]?[اي]ن"),
    "pronoun":re.compile(PREFIX+"هو"),
    "for_God":re.compile("[وف]?لله"),
    "point":re.compile("نقط[هة]"),
    "annual":ANNUAL,
    "lower":DOWN,
    "divide":re.compile("قسم|تقسيم|سهم|وزع|فرق"),
}
# masks target the token with the written quantity. Preserve its two
# neighbours with their original coordinates unless separately masked.
@lru_cache(150000)
def remove(w):
    return bool(numeric(w) or PART.fullmatch(w) or FUSED.search(w))


@lru_cache(150000)
def marker(w):
    return bool(NUM.fullmatch(w) or NUMBER.fullmatch(w))


@lru_cache(150000)
def flags(raw):
    w=raw.replace("ة","ه")
    many=bool(QUANTITY.fullmatch(raw) or QUANTITY.fullmatch(w) or PART.fullmatch(w)
              or FUSED.search(w) or w.isdigit())
    return (bool(NUMERAL.search(w)),many,bool(LETTER.search(w)),bool(ADD.search(w)),bool(DOWN.search(w)))


def make(a,job):
    """Items used by the longest-match search, each with its original word index."""
    if job=="letters":
        return [(c,i) for i,t in enumerate(a) for c in t[2].replace("ة","ه")]
    if job=="word":
        return [(t[2],i) for i,t in enumerate(a)]
    assert job=="removed"
    return [(t[2],i) for i,t in enumerate(a) if not remove(t[2]) and (not i or not marker(a[i-1][2]))]


class Pattern:
    """Find the longest run shared with one short query; break ties by earliest end.

    On each letter or word keep the length of the longest suffix which
    ends at each matching place in the query. An integer bit at j means
    that a run can end at query item j. The stored bit sets describe all
    possible lengths, including overlapping and repeated words.
    """
    def __init__(self,a,job):
        self.raw,self.job=a,job
        self.z=make(a,job)
        self.index={}
        for j,(v,_) in enumerate(self.z):
            self.index[v]=self.index.get(v,0)|(1<<j)

    def best(self,b):
        # End positions in b are zero-based. Only compute a new winner
        # when a run exceeds the previous length.
        candidates_at=[]
        top=(0,-1,-1)
        for j,(v,_) in enumerate(b):
            hit=self.index.get(v,0)
            if not hit:
                candidates_at=[]
                continue
            now=[hit]
            for bits in candidates_at:
                other=hit&(bits<<1)
                if not other:
                    break
                now.append(other)
            candidates_at=now
            if len(now)>top[0]:
                top=len(now),(now[-1]&-now[-1]).bit_length()-1,j
        return top

    def detail(self,q,b,seq):
        size,i,j=q
        if not size:
            return [0,"","","","",""]
        qi,bi=i-size+1,j-size+1
        common=[t[0] for t in self.z[qi:i+1]]
        assert common==[t[0] for t in seq[bi:j+1]]
        sep="" if self.job=="letters" else " "
        return [size,loc(self.raw,self.z[qi][1]),loc(self.raw,self.z[i][1]),
                loc(b,seq[bi][1]),loc(b,seq[j][1]),sep.join(common)]


def best_of(patterns,b,job):
    seq=make(b,job)
    top,who=(0,-1,-1),patterns[0]
    for p in patterns:
        q=p.best(seq)
        if q[0]>top[0]:
            top,who=q,p
    return who.detail(top,b,seq)


def describe_context(a):
    for role,pattern in SCREENS.items():
        for m,i,j,l,r in compact(a,pattern):
            yield [role,loc(a,i),loc(a,j),m[0],l,r,"","","",example(a,i,j,12)]


def arithmetic(a,counts):
    tags=[flags(t[2]) for t in a]
    for i,(_,_,w) in enumerate(a):
        for role,allowed in (("add",tags[i][3]),("down",tags[i][4])):
            if not allowed:
                continue
            counts[role,"all"]+=1
            slot=range(max(0,i-12),min(len(a),i+13))
            literal=[j for j in slot if j!=i and tags[j][0]]
            spelled=[j for j in slot if j!=i and tags[j][1]]
            letters=[j for j in slot if j!=i and tags[j][2]]
            left=literal if role=="add" else sorted(set(literal+spelled))
            right=letters if role=="add" else sorted(set(letters+literal+spelled))
            # Allow e.g. one written number to have both predicates but
            # never let that single word be both pieces of evidence.
            if not any(l!=r for l in left for r in right):
                counts[role,"no-pair"]+=1
                continue
            kind="literal" if literal else "no-literal"
            counts[role,kind]+=1
            def places(ix):
                return " ".join(loc(a,j) for j in ix)
            yield [role,loc(a,i),loc(a,i),w,"","",places(literal),places(spelled),places(letters),example(a,i,i,12)]


def special(a):
    for role,pattern in SPECIFIC.items():
        if role in ("pronoun","for_God","annual","sixth"):
            for i,t in enumerate(a):
                if pattern.fullmatch(t[-1]):
                    yield [role,loc(a,i),loc(a,i),t[2],"","",example(a,i,i,4)]
        else:
            for m,i,j,l,r in compact(a,pattern):
                yield [role,loc(a,i),loc(a,j),m[0],l,r,example(a,i,j,4)]


def in_gate(pin,n):
    return pin in PLACE and PLACE[pin][0]<=n<=PLACE[pin][1]


def name(pin,n):
    return f"{pin}.{n}"


class Ranks:
    """One maximum per candidate paragraph, retaining short and empty candidates."""
    def __init__(self):
        self.count=defaultdict(Counter)
        self.ids=defaultdict(lambda:defaultdict(list))
        self.reset()

    def reset(self):
        self.local={}

    def add(self,scope,job,k,details):
        key=scope,job
        if key not in self.local or details[0]>self.local[key][1][0]:
            self.local[key]=k,details

    def flush(self):
        for key,(target,details) in self.local.items():
            self.count[key][details[0]]+=1
            if len(self.ids[key][details[0]])<6:
                self.ids[key][details[0]].append([target,*details])
        self.reset()

    def report(self):
        for (scope,job),freq in sorted(self.count.items()):
            place=1
            for size,m in sorted(freq.items(),reverse=True):
                yield [scope,job,size,place,m,sum(freq.values())]
                place+=m

    def first(self):
        for key,freq in sorted(self.count.items()):
            for r in self.ids[key][max(freq)]:
                yield [*key,*r]


def practice():
    def tokens(s):
        return list(tokenize([(1,s)],digits=True))
    a=tokens("عل كتاب ثب كتاب عل كتاب ثب")
    p=Pattern(a,"word")
    b=tokens("وصل عل كتاب ثب كتاب عل كتاب")
    assert best_of([p],b,"word")==[6,"1.1","1.6","1.2","1.7","عل كتاب ثب كتاب عل كتاب"]
    q=Pattern(tokens("قال ربهم"),"letters")
    assert best_of([q],tokens("قالربهم"),"letters")[0]==7
    assert [row[0] for row in arithmetic(tokens("تنزل ستة بشش"),Counter())]==["down"]
    assert not list(arithmetic(tokens("عدد تنزل"),Counter()))
    assert [x[0] for x in arithmetic(tokens("اضافة عدد من الحروف"),Counter())]==["add"]
    assert [t[0] for t in make(tokens("قبل ستة الف وخمس بعد سدسه عندهم"),"removed")]==["قبل","بعد","عندهم"]
    assert any(row[0]=="hidden" for row in describe_context(tokens("عشر غیبیه")))
    assert any(row[0]=="sixth" for row in special(tokens("فاذا سدسه لله")))
    assert any(row[2]==95 for row in numbers(tokens("خمس وتسعين")))

def run(source,out):
    out.mkdir(parents=True,exist_ok=True)
    rank=Ranks()
    targets={PRAYER:{},ARABIC:{},PERSIAN:{}}
    for pin,fam,raw in inclusion.readings(source):
        if pin not in targets:
            continue
        for a in parts(tokenize(raw,digits=True),False):
            targets[pin].setdefault(a[0][0],[]).append(a)
    assert len(targets[PRAYER][27])==1
    q={s:[Pattern(targets[PRAYER][27][0],s)] for s in JOBS}
    gate={pin:{s:[Pattern(a,s) for n,seq in units.items() if in_gate(pin,n) for a in seq] for s in JOBS}
          for pin,units in targets.items() if pin!=PRAYER}
    freq=defaultdict(Counter)
    exact,near,values,phrases=[],[],[],[]
    named=[]
    for pin,fam,raw in inclusion.readings(source):
        author=pin[:2]
        prev=None
        for a in parts(tokenize(raw,digits=True),False):
            n=a[0][0]
            if n!=prev:
                rank.flush()
            prev=n
            full=name(pin,n)
            h=freq[author]
            h["all","runs"]+=1
            h["all","words"]+=len(a)
            for r in describe_context(a):
                h[r[0],"all"]+=1
                exact.append([pin,fam,*r])
            near.extend([pin,fam,*r] for r in arithmetic(a,h))
            if pin==PRAYER:
                values.extend([pin,*r] for r in numbers(a))
                phrases.extend([pin,*r] for r in special(a))
                for other in gate:
                    for s in JOBS:
                        details=best_of(gate[other][s],a,s)
                        rank.add("gate-"+other+"-to-prayer",s,full,details)
                        named.append(["gate-"+other+"-to-prayer",s,full,*details])
            if (pin,n)==CORE:
                continue
            for s in JOBS:
                details=best_of(q[s],a,s)
                for scope in ("all",author):
                    rank.add(scope,s,full,details)
                if pin in targets:
                    rank.add(pin,s,full,details)
                    if in_gate(pin,n):
                        scope="within-"+pin
                        named.append([scope,s,full,*details])
                        rank.add(scope,s,full,details)
                    elif pin in PLACE:
                        rank.add("outside-"+pin,s,full,details)
        rank.flush()
    # Compare every prayer run with all of both works. Keep the
    # longest match to each work outside or inside its designated gate.
    for n,items in targets[PRAYER].items():
        for job in JOBS:
            pat=[Pattern(a,job) for a in items]
            for pin in PLACE:
                best={}
                for number,others in targets[pin].items():
                    role=("inside-" if in_gate(pin,number) else "elsewhere-")+pin
                    for b in others:
                        r=best_of(pat,b,job)
                        if role not in best or best[role][0]<r[0]:
                            best[role]=r
                for role,r in best.items():
                    named.append(["prayer-"+role,job,name(PRAYER,n),*r])
                    rank.add("prayer-"+role,job,name(PRAYER,n),r)
        rank.flush()
    match="comparison mode paragraph length query_first query_last other_first other_last shared"
    screen="work family trigger begin end form prefix suffix literal spelled letters context"
    save(out,"six-amounts.csv","work start stop value status prefix suffix context",values)
    save(out,"six-phrases.csv","work kind start stop form prefix suffix context",phrases)
    save(out,"six-rank.csv","comparison mode length rank ties n",rank.report())
    save(out,"six-first.csv",match,rank.first())
    save(out,"six-matches.csv",match,named)
    save(out,"six-text.csv",screen,exact)
    save(out,"six-near.csv",screen,near)
    save(out,"six-freq.csv","author trigger condition total",
         [[author,*k,v] for author,tags in sorted(freq.items()) for k,v in sorted(tags.items())])
    for role in ("down","add"):
        for h in freq.values():
            assert h[role,"all"]==sum(h[role,key] for key in ("no-pair","literal","no-literal"))
    assert sum(h["all","words"] for h in freq.values())==6157849
    assert sum(h["all","runs"] for h in freq.values())==108546


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path,nargs="?")
    p.add_argument("out",type=Path,nargs="?")
    a=p.parse_args()
    practice()
    if a.collection:
        if not a.out:
            p.error("give output folder")
        run(a.collection,a.out)
