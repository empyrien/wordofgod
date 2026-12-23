"""Search for the two observed grammatical patterns and explicit references to 28.

See waw-plan.md. All comparisons use token positions, never a search over offsets
at which to end a long list. Works without words are retained in the denominators.
"""
from collections import defaultdict,Counter
from itertools import permutations,product
from pathlib import Path
import argparse
import re

from orders import BIDI,keep_numbers,txt,inclusion
from mim import normalize

OMIT=re.compile(r"…|\.{3,}")
VARIANT=re.compile(r"([^\s\[\]]+)\[([^\s\[\]]+)\]")
MIN=6
LETTERS=re.compile(r"[وف]?[بلك]?(?:ال)?(?:حرف|حروف|حروفات)(?:ا|ها|ك|ه|ي|ات|ش)?")
NUMBER=re.compile(r"[وفب]?(?:28|(?:ال)?(?:ثمانية|ثمانيه|ثمان|ثمانيا|ثماني|ثمني)و(?:ال)?عشر(?:ون|ين)|بيستوهشت)")
SPECIAL={
    1:"كافورية كافوريات",2:"ساذجية ساذجيات سازجية سازجيات",
    3:"مجردية مجرديات",4:"جوهرية جوهريات جواهرات"
}


def alternatives(text,rule):
    if rule=="literal":
        return text
    return VARIANT.sub(lambda m:m[1] if rule=="first" else m[2] if rule=="editorial" else "error",text)


def numbers(pieces):
    """Return 1-based coordinates of numerals and the neighboring word letters."""
    seen=[]
    points=[j for j,z in enumerate(pieces) if LETTERS.fullmatch(z[2])]
    for j,(_,_,w) in enumerate(pieces):
        if not any(x in w for x in ("ثما","ثمن","بيست","28")):
            continue
        for k in range(j,min(len(pieces),j+5)):
            num="".join(t for n,i,t in pieces[j:k+1])
            if not NUMBER.fullmatch(num):
                continue
            close=[q for q in points if j-5<=q<=k+5]
            seen.append((pieces[j][:2],pieces[k][:2],num,[pieces[q] for q in close]))
            break
    return seen


def rare():
    forms={}
    for code,words in SPECIAL.items():
        for plain in words.split():
            shape=plain[:-1]+"ت" if plain.endswith("ة") else plain
            values={shape+y for y in ("ي","ك","ه","نا","كم","هم","ها")}
            for a in (plain,plain.replace("ة","ه")):
                values |= {a,"ال"+a}
            for a,b,v in product(("","و","ف"),("","ل","ك","ب"),values):
                s=a+b+(v[1:] if b=="ل" and v.startswith("ال") else v)
                assert forms.setdefault(s,code)==code
    return forms


def item(q):
    return f"{q[0]}.{q[1]}"


def joined(row):
    return " ".join(map(str,row))


def groups(vals,width):
    """All maximal consecutive nonempty runs. Never credit every subrun."""
    start=0
    for j in range(1,len(vals)+1):
        if j==len(vals) or vals[j]-vals[j-1]>width:
            yield vals[start:j]
            start=j


def collect(section,minimum=MIN):
    """At least six literal frames, no attribute dictionary.

    The index of the right pronoun or the left imperative does not indicate
    matching roots. Every candidate must be checked on the page.
    """
    first=[]
    second=[]
    for j in range(len(section)-1):
        w,v=section[j][2],section[j+1][2]
        if w=="عند" and len(v)>=2 and v.endswith("ك"):
            first.append(j)
        if len(w)>=2 and w.endswith("ك") and len(v)>=2 and v.endswith("ي"):
            second.append(j)
    for sig,vals,width in (("at",first,7),("yours",second,2)):
        for series in groups(vals,width):
            if len(series)<minimum:
                continue
            a=series[0]-int(sig=="at" and series[0]>0)
            b=series[-1]+1
            assert sig!="yours" or b-a+1==2*len(series)
            yield sig,a,b,series


def echoes(portion,table):
    matches=[(j,table[w]) for j,(n,i,w) in enumerate(portion) if w in table]
    for which in ("literal","collapsed"):
        for js in groups([j for j,x in matches],30):
            section=[]
            for j in js:
                x=table[portion[j][2]]
                if which=="collapsed" and section and section[-1][0]==x:
                    section[-1][1].append(j)
                else:
                    section.append((x,[j]))
            for i,(x,ix) in enumerate(section):
                chunk=section[i:i+4]
                tags=[c for c,z in chunk]
                places=[" ".join(item(portion[z]) for z in positions) for c,positions in chunk]
                yield which,joined(tags),"/".join(places),portion[ix[0]][2],tags


def tokenize(raw,rule="literal",digits=False):
    """Keep normalized positions one based within the relevant spelling stream."""
    for n,line in raw:
        count=0
        for j,seg in enumerate(OMIT.split(alternatives(line.translate(BIDI),rule))):
            if j:
                yield None
            for w in (keep_numbers(seg) if digits else normalize(seg).split()):
                count+=1
                if w=="انتهي":
                    yield None
                else:
                    yield n,count,w


def parts(sequence,across):
    cur=[]
    for row in sequence:
        if row is None or not across and cur and row[0]!=cur[-1][0]:
            if cur:
                yield cur
            cur=[]
        if row is not None:
            cur.append(row)
    if cur:
        yield cur


def runs_on(section):
    out=list(collect(section))
    if "و" not in (t[2] for t in section):
        for sig in ("strict","free"):
            yield sig,section,out
        return
    yield "strict",section,out
    folded=[q for q in section if q[-1]!="و"]
    yield "free",folded,list(collect(folded))


def same_records(section):
    return len(section)>0 and section[0][0]==section[-1][0]


class Report:
    def __init__(self):
        self.number=[]
        self.visits=[]
        self.runs=[]
        self.transitions=[]
        self.near=[]
        self.rare=[]
        self.outcome=defaultdict(Counter)
        self.ids=Counter()
        self.forms=rare()

    def span(self,key,num,rule,scope,mode,section,found):
        details=[*key,rule,scope,mode]
        for sig,a,b,indices in found:
            length=len(indices)
            self.runs.append([*details,sig,length,item(section[a]),item(section[b]),
                              joined(item(section[j]) for j in indices)])
            for (start,_end,_,letter) in num:
                if not letter:
                    continue
                distance=max(section[a][0]-start[0],0,start[0]-section[b][0])
                if distance<=8:
                    self.near.append([*details,sig,length,item(section[a]),item(section[b]),item(start),distance])
        for one,a,b,run in found:
            for two,c,d,following in found:
                if one==two or not 0<=c-b-1<=16:
                    continue
                bridge=[w for _,_,w in section[b+1:c]]
                self.transitions.append([*details,one,two,len(run),len(following),item(section[a]),
                                         item(section[c]),len(bridge),joined(bridge)])

    def compare(self,key,num,rule,seq):
        # When no two paragraphs are present, two scenarios have the same
        # answer. Copy each result rather than scanning again.
        for seg in parts(seq,True):
            alone=same_records(seg)
            for mode,section,found in runs_on(seg):
                if found:
                    self.span(key,num,rule,"text",mode,section,found)
                    if alone:
                        self.span(key,num,rule,"paragraph",mode,section,found)
            if not alone:
                for part in parts(seg,False):
                    if len(part)<12:
                        continue
                    for mode,section,found in runs_on(part):
                        if found:
                            self.span(key,num,rule,"paragraph",mode,section,found)

    def record(self,pin,group,raw):
        key=pin[:2],"main" if group==pin else "additional",pin,group
        self.ids[key[:2]]+=1
        num=[]
        # A separate digit-retaining stream is necessary to search numerals.
        for section in parts(tokenize(raw,digits=True),True):
            num+=numbers(section)
        for a,b,n,l in num:
            self.number.append([*key,item(a),item(b),n,joined(item(r) for r in l),joined(r[2] for r in l)])
        places={p for p,s in raw if VARIANT.search(s)}
        words=list(tokenize(raw))
        for variant in ("literal","first","editorial"):
            seq=words if not places or variant=="literal" else list(tokenize(raw,variant))
            if pin=="BB00011" or (len(seq)>=12 and any(s and (s[2]=="عند" or s[2].endswith("ك")) for s in seq)):
                self.compare(key,num,variant,seq)
            if variant!="literal" and not places:
                continue
            if variant=="literal":
                for seg in parts(seq,True):
                    for mode,labels,indices,tok,tags in echoes(seg,self.forms):
                        self.rare.append([*key,mode,labels,indices,tok])
                        hdr=pin[:2],key[1],"source" if pin=="BB00011" else "rest",mode
                        for k in range(1,len(tags)+1):
                            if len(set(tags[:k]))<k:
                                break
                            self.outcome[hdr][tuple(tags[:k])]+=1

    def save(self,out):
        out.mkdir(parents=True,exist_ok=True)
        src="panel sample pin family "
        run=src+"brackets boundary conjunction "
        txt(self.runs,out,"waw-runs.csv",run+"kind count first last positions")
        txt(self.transitions,out,"waw-bridges.csv",run+"one two length1 length2 start1 start2 gap words")
        txt(self.number,out,"number-28.csv",src+"a b numeral near_letters words")
        txt(self.near,out,"same-prayer.csv",run+"kind count first last number distance")
        txt(self.rare,out,"echoes.csv",src+"mode order positions first")
        groups=[(g,s,"rest",m) for g,s in self.ids for m in ("literal","collapsed")]
        groups+= [("BB","main","source",m) for m in ("literal","collapsed")]
        orders=list(permutations((1,2,3,4)))
        txt([[*group,joined(t),*[self.outcome[group][t[:k]] for k in (1,2,3,4)]]
             for group in groups for t in orders],out,"four-echoes.csv","panel sample set mode order first pair triple four")
        print(self.ids,"runs",len(self.runs),"bridges",len(self.transitions),
              "numbers",len(self.number),"near letters",sum(bool(x[-1]) for x in self.number))


def check():
    example=[(1,("حكاية عند طلعتك "*7)+" فبدل ... "+("بهاك بهاي "*7)),
             (2,"ساذجيتك وكافوريتك وجوهريتك ومجرديتك في الحروف الثمانية والعشرين 28 حرفا")]
    blocks=list(parts(tokenize(example),True))
    assert len(blocks)==2
    assert [q[0] for z in blocks for q in collect(z)]==["at","yours"]
    result=list(echoes(blocks[1],rare()))
    assert result[0][1]=="2 1 4 3" and result[4][1]=="2 1 4 3"
    num=numbers(list(parts(tokenize(example,digits=True),True))[1])
    assert len(num)==2 and all(n[-1] for n in num)
    test=[(1,"وسازجياتك[ساذجياتك] ساذجياتي")]
    assert len(list(tokenize(test)))==3 and len(list(tokenize(test,"first")))==2
    assert list(tokenize(test,"editorial"))[0][2]=="ساذجياتك"


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection",type=Path,nargs="?")
    ap.add_argument("dest",type=Path,nargs="?")
    args=ap.parse_args()
    check()
    if args.collection:
        result=Report()
        for key,group,paras in inclusion.readings(args.collection):
            result.record(key,group,paras)
        result.save(args.dest)
