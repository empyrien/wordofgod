"""Fixed ordinal tests on original words. See transfer-361.md.

The local folder receives the detailed tables. The public folder needs
only the compact numerical checks and the relevant source positions.
"""
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
from itertools import groupby
import argparse
from pathlib import Path
import random
import re

import precedents as p
from orders import BIDI, mark_list, txt
from mim import normalize

GAP=re.compile(r"…|\.{3,}")
SMALL=16
RANK,SLOT=19,361
FREE={"يا":""}
MORE={**FREE,"ويا":"","فيا":"","يامن":"من","ويامن":"من","فيامن":"من","ياخالق":"خالق"}
PROFILES={"primary":(FREE,False,False,False),"unbounded":(FREE,False,True,False),
          "additional":(MORE,False,False,False),"strict":(FREE,True,False,False),
          "continuous":(FREE,False,False,True)}
ORDER=range(2,32)
Address=namedtuple("Address","number para place cue words eligible marked onset after markloc")
Trial=namedtuple("Trial","length positions line_length line_marks labels")
SEED,SHUFFLES=20261223,99999


def text_units(paragraphs):
    # Paragraph numbering follows inclusion.readings. A word position excludes
    # explicit gaps. A paragraph without a word still counts as one paragraph.
    for n,raw in paragraphs:
        a=0
        for m in GAP.finditer(raw):
            yield n,normalize(raw[a:m.start()].translate(BIDI)).split(),True
            a=m.end()
        yield n,normalize(raw[a:].translate(BIDI)).split(),False


def chunks(units):
    # Coordinates: (ordinal of paragraph, public label of paragraph, first
    # word offset, words including the closing token, end-of-quotation flag).
    locs={}
    out=[]
    for n,words,gap in units:
        if n not in locs:
            locs[n]=[len(locs),0]
        index,offset=locs[n]
        j=0
        for i,w in enumerate(words):
            if w=="انتهي":
                out.append((index,n,offset+j,words[j:i+1],True))
                j=i+1
        out.append((index,n,offset+j,words[j:],gap))
        locs[n][1]+=len(words)
    lengths=[v for i,v in locs.values()]
    return out,lengths


def find(tokens,strict=False):
    if strict:
        return [(i,i+1) for i in range(len(tokens)-1) if tokens[i:i+2]==["كل","شيء"]]
    return [(i,j) for i,j,_ in mark_list(tokens,True)]


def address_list(units,mode):
    cues,strict,no_limit,continuous=PROFILES[mode]
    current=None
    result=[]
    body=[]
    coords=[]
    def close():
        nonlocal current
        if current is None:
            return
        par,loc,lead=current
        ok=no_limit or len(body)<=SMALL
        markers=find(body,strict)
        opening=bool(markers and markers[0][0]==1 and body[0]=="من")
        after=" ".join(body[markers[0][1]+1:markers[0][1]+3]) if markers else ""
        result.append(Address(len(result)+1,par,loc,lead,body[:3],ok,ok and bool(markers),ok and opening,
                              after,coords[markers[0][0]] if markers else ""))
        current=None
        body.clear()
        coords.clear()
    # No resolution across a paragraph boundary in the default reading.
    for par,n,start,words,hard in units:
        for i,w in enumerate(words):
            if w in cues:
                close()
                label=f"{n}.{start+i+1}"
                current=(par,label,w)
                if cues[w]:
                    body.append(cues[w])
                    coords.append(label)
            elif current is not None and w!="انتهي":
                body.append(w)
                coords.append(f"{n}.{start+i+1}")
        if hard or not continuous:
            close()
    close()
    return result


def mark_addresses(rows,nparagraphs):
    length=[0]*nparagraphs
    marks=[[] for _ in length]
    for item in rows:
        length[item.para]+=1
        if item.marked:
            marks[item.para].append(length[item.para])
    return Trial(len(rows),[r.number for r in rows if r.marked],length,marks,[q.place for q in rows])


def lexical(units,lengths):
    marks=[[] for _ in lengths]
    labels={}
    start=[0]
    for k in lengths:
        start.append(start[-1]+k)
    words=defaultdict(list)
    for par,n,offset,w,gap in units:
        labels[par]=n
        for i,j in find(w):
            marks[par].append(offset+i+1)
        # Retain the first two words at 361 for a local check only.
        for v in [SLOT,SLOT+1]:
            i=v-start[par]-offset-1
            if 0<=i<len(w):
                words["snippet"].append(w[i])
                if v==SLOT:
                    words["place"]=f"{n}.{offset+i+1}"
    pos=[start[i]+slot for i,b in enumerate(marks) for slot in b]
    pars=[j+1 for j,q in enumerate(marks) if q]
    a=Trial(sum(lengths),pos,lengths,marks,words)
    b=Trial(len(lengths),pars,[1]*len(lengths),[[1] if q else [] for q in marks],labels)
    return a,b


def cycles(length,positions,n):
    """At which rotations is the nth occurrence at position n²?

    A marked destination p qualifies iff exactly n-1 markers lie in
    [p-n²+1,p-1] on the circle. Count each possible origin once.
    """
    width=n*n
    if length<width or len(positions)<n:
        return 0
    m=len(positions)
    return sum(int(p-positions[j-n+1]+(length if j-n+1<0 else 0)<width and
                   p-positions[j-n]+(length if j-n<0 else 0)>=width)
               for j,p in enumerate(positions))


def permutation(t,reps=SHUFFLES):
    """Shuffle whole paragraphs and count where the target event holds.

    Once the 361st slot is passed, the rest of the order cannot affect
    the count. Draw a uniform permutation prefix by in-place swaps.
    """
    assert len(t.positions)>=RANK and t.positions[RANK-1]==SLOT
    order=[k for k,c in enumerate(t.line_length) if c>0]
    rng=random.Random(SEED)
    total=1
    for q in range(reps):
        arrived=before=j=0
        while True:
            i=rng.randrange(j,len(order))
            order[i],order[j]=order[j],order[i]
            k=order[j]
            j+=1
            step=t.line_length[k]
            marks=t.line_marks[k]
            if arrived+step>=SLOT:
                target=RANK-before-1
                if 0<=target<len(marks) and arrived+marks[target]==SLOT:
                    total+=1
                break
            arrived+=step
            before+=len(marks)
            if before>=RANK:
                break
    return total


def measure(t):
    length=t.length
    m=t.positions
    when=m[18] if len(m)>=19 else None
    count_before=bisect_left(m,SLOT) if length>=SLOT else None
    rank=count_before+1 if length>=SLOT and m[count_before:count_before+1]==[SLOT] else None
    return when,rank,count_before


def windows(rows,k):
    """Maximal runs in consecutive printed addresses of an eligible opening."""
    def key(r):
        if k=="any":
            return "كل شيء" if r.marked else ""
        if k=="start":
            return "من كل شيء" if r.onset else ""
        return " ".join(r.words[:k]) if r.eligible and len(r.words)>=k else ""
    for words,items in groupby(rows,key=key):
        if not words:
            continue
        parts=list(items)
        yield len(parts),words,parts


def panels(work):
    for pin,main,paras in p.inclusion.readings(work/"collection"):
        yield pin[:2],pin,main,text_units(paras),True
    for stream in [p.commentary.make(work/"collection"),p.devotional(work/"prayers")]:
        for key,portion in groupby(stream,key=lambda z:z[0]):
            yield key[:2],key,key,((n,t.split(),False) for pin,n,t in portion),False
    for ix,stream in enumerate([p.samples(work/"school"),p.older(work/"history")]):
        for a in stream:
            group=a.author if not ix else a.key.split("v")[0]
            # Split at every page in the published source. Preserve numbering
            # even for two sequential segments with a repeated page label.
            parts=((n,[a.w[i] for i in series],False)
                   for n,series in groupby(range(len(a.w)),key=lambda j:a.at[j][0]))
            yield group,a.key,a.key,parts,False


class Report:
    def __init__(self):
        self.census=defaultdict(Counter)
        self.squares=defaultdict(Counter)
        self.details=[]
        self.readings=[]
        self.addresses=[]
        self.overview=[]
        self.longest=defaultdict(list)
        self.hist=Counter()
        self.apparent=[]
        self.exact=[]

    def trial(self,key,mode,t,rows=None):
        group,sample,pin,family=key
        h=self.census[group,sample,mode]
        size=t.length
        m=t.positions
        when,rank,prior=measure(t)
        h["records"]+=1
        h["max_positions"]=max(h["max_positions"],size)
        h["max_marked"]=max(h["max_marked"],len(m))
        h["positions"]+=size
        h["marked"]+=len(m)
        h["eligible"]+=sum(q.eligible for q in rows) if rows is not None else size
        h["reach_361"]+=int(size>=SLOT)
        h["reach_370"]+=int(size>=370)
        h["marked_19"]+=int(len(m)>=RANK)
        h["marked_28"]+=int(len(m)>=28)
        h["both_361_19"]+=int(size>=SLOT and len(m)>=RANK)
        h["both_370_28"]+=int(size>=370 and len(m)>=28)
        h["at_361"]+=int(rank is not None)
        h["coincidence"]+=int(when==SLOT)
        if rows is not None:
            h["eligible_361"]+=int(sum(q.eligible for q in rows)>=361)
            h["eligible_370"]+=int(sum(q.eligible for q in rows)>=370)
            h["qualified_at_361"]+=int(size>=SLOT and rows[SLOT-1].eligible)
        for n in ORDER:
            tab=self.squares[group,sample,mode,n]
            tab["reached"]+=int(size>=n*n)
            if len(m)>=n and size>=n*n:
                tab["opportunities"]+=1
                tab["hits"]+=int(m[n-1]==n*n)
                tab["rotated_expected"]+=cycles(size,m,n)/size
        keyrow=[*key,mode]
        stat=[*keyrow,size,len(m),when,rank,prior]
        exact=when==SLOT
        near=(when is not None and abs(when-SLOT)<=5) or (rank is not None and abs(rank-RANK)<=3)
        if mode=="word":
            x=t.labels
            place=x.get("place","")
            piece=" ".join(x["snippet"])
        elif mode=="paragraph":
            place=t.labels.get(SLOT-1,"")
            piece=""
        else:
            place=rows[SLOT-1].place if size>=SLOT else ""
            piece=" ".join(rows[SLOT-1].words[:2]) if size>=SLOT else ""
        self.details.append([*stat,place,piece])
        full=False
        if rows is not None:
            full=(size>=370 and all(q.onset for q in rows[360:370]))
            h["ten_at_361"]+=int(full)
            h["complete"]+=int(full and exact)
            wanted={SLOT,when}
            if near:
                wanted.update(range(SLOT-5,SLOT+10))
            for q in rows:
                if q.number in wanted or q.marked:
                    self.addresses.append([*keyrow,q.number,q.place,q.cue,int(q.eligible),int(q.marked),q.markloc,
                                           " ".join(q.words[:2]),q.after])
            if size>=SLOT or when is not None:
                self.overview.append([*stat,place,rows[when-1].place if when else "",int(full)])
        if near:
            self.apparent.append([*stat,place,int(exact),int(full)])
        if exact:
            self.exact.append([*stat,place,cycles(size,m,RANK),size,permutation(t),SHUFFLES+1])

    def record(self,group,pin,family,parts,primary):
        key=(group,"representative" if pin==family else "additional",pin,family)
        if not primary:
            key=(group,"comparison",pin,family)
        units,lengths=chunks(parts)
        modes=PROFILES if primary else ["primary"]
        for mode in modes:
            rows=address_list(units,mode)
            self.trial(key,mode,mark_addresses(rows,len(lengths)),rows)
            signals=["any","start",2,3] if mode=="primary" else ["any","start"]
            for k in signals:
                for size,words,run in windows(rows,k):
                    tag=(*key[:2],mode,str(k))
                    if size>=2:
                        self.hist[tag+(size,)]+=1
                    if size>=8:
                        self.readings.append([*key,mode,k,size,words,run[0].number,
                                              " ".join(q.place for q in run)])
                    if size<2 and k in (2,3):
                        continue
                    best=self.longest[tag]
                    if not best or size>best[0][6]:
                        best.clear()
                    if not best or size==best[0][6]:
                        best.append([*key,mode,k,size,words,run[0].number,run[0].place,run[-1].place])
        if primary:
            a,b=lexical(units,lengths)
            self.trial(key,"word",a)
            self.trial(key,"paragraph",b)

    def save(self,out):
        out.mkdir(parents=True,exist_ok=True)
        prefix="group sample pin family profile "
        stat=prefix+"positions marked nineteenth rank_at_361 before_361 place_361 "
        txt(self.details,out,"all-coordinates.csv",stat+"snippet")
        txt(self.addresses,out,"tested-addresses.csv",prefix+"ordinal place cue eligible marked marker opening after")
        txt(self.overview,out,"reaching.csv",stat+"place_19 ten")
        txt(self.apparent,out,"within-range.csv",stat+"match ten")
        txt(self.exact,out,"exact-361.csv",stat+"rotations_possible rotations_total permutation_hits trials")
        runs=prefix+"kind length opening first "
        txt(self.readings,out,"long-beginnings.csv",runs+"places")
        txt([row for k,v in sorted(self.longest.items()) for row in v],out,"best-openings.csv",runs+"starts ends")
        txt([[*key,val] for key,val in sorted(self.hist.items())],out,"run-distribution.csv","group sample profile kind length runs")
        nms=sorted({k for v in self.census.values() for k in v})
        txt([[*key]+[r.get(name,"") for name in nms] for key,r in sorted(self.census.items())],
            out,"transfer-totals.csv","group sample profile "+" ".join(nms))
        txt([[*key,c["reached"],c["opportunities"],c["hits"],format(c["rotated_expected"],".10f")]
             for key,c in sorted(self.squares.items())],out,"other-squares.csv",
            "group sample profile n reached opportunities hits expected")
        for group,sample in (("BB","representative"),("BH","representative")):
            print(group,self.census[group,sample,"primary"])


def selftest():
    rng=random.Random(SEED)
    for size in range(3,62):
        for _ in range(8):
            places=[i for i in range(1,size+1) if rng.randrange(4)==0]
            for n in range(2,8):
                count=sum(sorted((i+j-1)%size+1 for i in places)[n-1]==n*n
                          for j in range(size)) if len(places)>=n else 0
                assert cycles(size,places,n)==count
    s="يا من كل شيء حاضر يا من كلشيء يامن كل شيء انْتَهَى يا من كل…شيء "
    units,ln=chunks(text_units([(1,s),(2,"فيا من كل شيء يا من"),(3,"كل شيء"),(4,"يا من كل شيء "+"بار "*15)]))
    expected={"primary":2,"additional":4,"unbounded":3,"continuous":3,"strict":1}
    for mode,n in expected.items():
        rows=address_list(units,mode)
        assert sum(q.onset for q in rows)==n,(mode,rows)
        assert len(rows)==(7 if mode=="additional" else 5),(mode,rows)
    a,b=lexical(units,ln)
    assert len(a.positions)==6 and len(b.positions)==4
    raw=["يا دعوة"]*379
    for j in list(range(3,21))+list(range(361,371)):
        raw[j-1]="يا من كل شيء"
    units,ln=chunks(text_units([(1," ".join(raw))]))
    rows=address_list(units,"primary")
    t=mark_addresses(rows,len(ln))
    assert measure(t)==(361,19,18)
    assert permutation(t,150)==151
    assert [s for s,w,z in windows(rows,"start")]==[18,10]


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("work",nargs="?",type=Path)
    cli.add_argument("out",nargs="?",type=Path)
    args=cli.parse_args()
    selftest()
    if args.work:
        book=Report()
        for record in panels(args.work):
            book.record(*record)
        book.save(args.out)
