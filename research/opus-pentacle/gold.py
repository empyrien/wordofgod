"""Gate retrieval and context census for gold-plan.md. No access to new editions.

Run the self-tests without arguments. To reproduce, supply the parent of
collection/ and prayers/ and a directory for results. No reliance on local OCR.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
from math import log
from pathlib import Path
import argparse
import re

from fard import NUM, NUMBER, PREFIX, QUANTITY, corpus, parts, save, tokenize
from prose import product, rank, table, vector
from second_temple import ORDINAL
from second_year import candidates

HERE = Path(__file__).resolve().parent
INDEX = HERE.parent / "twenty-eight-relations/gate-addresses.csv"
LOOKUP = {"BB00001":(5,19), "BB00020":(5,19), "BB00035":(2,19)}
EXPECTED = {"BB00001":(950,959), "BB00020":(100,102), "BB00035":(40,40)}
AMOUNTS = (540,662,571,693,1324,1386)
LABEL = re.compile(PREFIX + "(?:متكبر|مقت|طا|طاء|قاف|باب|واحد|الواحد|ابد|واحدي)")
NAME = re.compile(PREFIX + "(متكبر|مقت|طا|طاء|قاف)")
DENOM = re.compile("دنيار|دينار|دنانير|درهم|دراهم|قران|قيراط|حمص|نخود|نخوذ")
# Remove whole words, even fused spellings. Keep the adjacent words separate.
ADDITIONAL = re.compile("مثقال|مثفال|مثاقيل|ذهب|فضه|فضة|نقره|طلا|سنه|سنة|سنين|سنوات|حول|سال|اعوام")
ALSO = re.compile(PREFIX + "(?:زر|عام)(?:ها|ان|ا|ي)?")
MONEY = re.compile("الف|هزار|نوزده|پانصد|پنجصد|دويست|خمسم|ستمائ|عشر|اربعين|بيست|سيصد|چهارصد|هفتصد|شست|شصت|سبعين|ستين|مائتين|ماتين")
MORE = re.compile(PREFIX + "(?:الاف|تسعه|ثلاثه|ثمانيه|اربعه|خمسه|سته|سبعه|عشره|ثنتين|اثنتين|"
                  "احدي|اثني|ثلثين|ما[ئء]?[هة]|الوف|م[ئي][هة]|سوم|سيوم|مائه|چهل|"
                  "يكم|سي|دوم|سيم|هفتم|هشتم|دهم|نهم|هيجدهم|نوزدهم|اولي|اولين)(?:ا|و|ها|ي)?")
# The census uses the spelling tokens, with no editorial correction.
SENSES = {
    "gold":re.compile(PREFIX + "(?:ذهب|طلا|زر)(?:ا|ها|ان|ين|و|ه|ي|نوزده)?"),
    "silver":re.compile(PREFIX + "(?:فضة|فضه|نقره)(?:ا|ها|ان|ين|و|ه|ي|امروز)?"),
    "mithqal":re.compile("(?:كل)?" + PREFIX + "(?:مثقال|مثاقيل|مثفال)(?:ا|و|او|ين|ان|ها|ه|ي)?"),
    "year":re.compile(PREFIX + "(?:حول|عام|سنة|سنه|سال)(?:ا|ها|ي|ه|يها)?"),
    "dinar":re.compile(PREFIX + "(?:دينار|دنيار|دنانير)(?:ا|ها|ي|و)?"),
    "small":re.compile(PREFIX + "(?:حمص|نخود|نخوذ)(?:ا|ها|ي|و)?")
}
MOTIF = tuple(SENSES)+("ten_thousand","one_thousand")
PRICE = (
    re.compile("(?:عشره?(?:الف|الاف|الوف)|دههزار|10000)(?:دنيار|دينار)"),
    re.compile("(?:(?:الف|هزار|1000)(?:دنيار|دينار))")
)


@lru_cache(maxsize=160000)
def signs(w):
    return tuple(tag for tag,rx in SENSES.items() if rx.fullmatch(w))


@lru_cache(maxsize=160000)
def numeric(w):
    return bool(w.isdigit() or NUM.fullmatch(w) or LABEL.fullmatch(w)
                or ORDINAL.fullmatch(w) or QUANTITY.fullmatch(w)
                or NUMBER.fullmatch(w) or DENOM.search(w)
                or MONEY.search(w) or MORE.fullmatch(w))


def filtered(units,mode,cut=6):
    """Cut the same number of opening tokens per gate in all works.
    Also mask each number follower within paragraphs, including after gaps
    only if the marker itself is inside that run. Never join tokens.
    """
    z=0
    for a in units:
        skip=False
        for _,_,w in a:
            z+=1
            delete=skip or z<=cut or numeric(w)
            skip=bool(NUM.fullmatch(w) or NUMBER.fullmatch(w))
            if delete:
                continue
            if mode=="broad" and (ADDITIONAL.search(w) or ALSO.fullmatch(w) or signs(w)):
                continue
            yield w


def counts(words,feat):
    if feat=="words":
        return Counter(w for w in words if len(w)>=3)
    return Counter(w[j:j+4] for w in words for j in range(len(w)-3))


def address(t):
    return ".".join(map(str,t))


def parallel(groups):
    """All target gates are candidates, including empty feature vectors."""
    rs,alt=[],[]
    for mode,cut in (("narrow",6),("broad",6),("broad",10)):
        for feat in ("four","words"):
            if cut!=6 and feat!="four":
                continue
            data={k:{q:counts(filtered(items,mode,cut),feat) for q,items in gates.items()}
                  for k,gates in groups.items()}
            for left,right in permutations(LOOKUP,2):
                doc=data[right]
                size=len(doc)
                df=Counter(t for c in doc.values() for t in c)
                idf={t:1+log((1+size)/(1+n)) for t,n in df.items()}
                idf[None]=1+log(1+size)
                needle=data[left][LOOKUP[left]]
                v=vector(needle,idf,False)
                scores={q:product(v,vector(g,idf,False)) for q,g in doc.items()}
                known=LOOKUP[right]
                spot,tied,n,exact=rank(scores,known,scores)
                endings=[q for q in scores if q[1]==19]
                final,tie,z,_=rank(scores,known,endings)
                others=sorted((q for q in scores if q!=known),key=lambda q:(-scores[q],q))
                fields=[mode,cut,feat,left,right]
                rs.append(fields+[spot,tied,n,int(100*spot<=n),f"{exact:.10f}",final,tie,z,
                                  address(others[0]),f"{scores[others[0]]:.10f}",
                                  len(v),len(doc[known]),sum(not x for x in doc.values())])
                for q in [known]+others[:3]:
                    a=vector(doc[q],idf,False)
                    why=sorted((k for k in v if k in a),key=lambda k:(-a[k]*v[k],k))
                    alt.append(fields+[address(q),int(q==known),f"{scores[q]:.10f}",
                                      len(why)," ".join(why[:12])])
    return rs,alt

def prices(a):
    """Prefer a single long phrase to the nested thousand inside it."""
    forms=[w.replace("ة","ه") for _,_,w in a]
    used=set()
    for ix,rx in enumerate(PRICE):
        for i in range(len(a)):
            if i in used:
                continue
            for j in range(i,min(len(a),i+5)):
                if j in used:
                    break
                phrase="".join(forms[i:j+1])
                if re.fullmatch(PREFIX+rx.pattern+"و?",phrase):
                    used.update(range(i,j+1))
                    yield (MOTIF[6+ix],i,j)
                    break


def cues(a):
    present=defaultdict(list)
    for i,(_,_,w) in enumerate(a):
        for name in signs(w):
            present[name].append(i)
    if present["dinar"]:
        for name,i,j in prices(a):
            present[name].append(i)
    return {tag:v for tag,v in present.items() if v}


def width(d,req):
    if any(k not in d for k in req):
        return ""
    # Shortest window covering all the specified start points, inclusive.
    pos=sorted((i,k) for k in req for i in d[k])
    seen={}
    best=pos[-1][0]+1
    for i,k in pos:
        seen[k]=i
        if len(seen)==len(req):
            best=min(best,i-min(seen.values())+1)
    return best


def vec(d):
    return [len(d.get(k,())) for k in MOTIF]


def loc(a,j):
    return address(a[j][:2])


def example(a,i,j,pad=8):
    return " ".join(t[2] for t in a[max(i-pad,0):j+1+pad])


def trial():
    def seq(s):
        return list(tokenize([(3,s)],digits=True))
    a=seq("مثقال الذهب عشرة آلاف دينار و مثقال الفضة ألف دينار سنة")
    assert list(prices(a))==[("ten_thousand",2,4),("one_thousand",8,9)]
    assert width(cues(a),MOTIF[:4]+MOTIF[6:])==10
    assert width(cues(a),MOTIF)==""
    assert not list(filtered([seq("عشرة آلاف دنيار")],"narrow",0))
    assert list(prices(seq("عشر الف دینار"))) == [("ten_thousand",0,2)]
    assert list(prices(seq("عشرة الاف دنيار و بها تسعةعشر حمص من الفضة الف دينار")))[-1][0]=="one_thousand"
    b=seq("خمسمائة و اربعين مثقالا و عدد المتكبر عدد مجهول خمسماة حول مثقال ذهبنوزده و پنجاه دینار")
    assert list(filtered([b],"broad",0))==["و","و","و"]
    assert list(filtered([seq("عدد"),seq("مجهول")],"narrow",0))==["مجهول"]
    assert not list(filtered([seq("عدد مجهول")],"narrow",0))
    assert counts(["الذهب","فضة"],"four")==Counter(["الذه","لذهب"])
    assert width({"a":[0,3,9],"b":[6,11],"c":[8]},["a","b","c"])==4
    assert NUM.fullmatch("والعدد") and NAME.fullmatch("المتكبر")


def compute(root,dest):
    dest.mkdir(parents=True,exist_ok=True)
    sections=table(INDEX)
    groups=defaultdict(dict)
    records,phrases,explicit,metals,headers=[],[],[],[],[]
    total=defaultdict(Counter)
    need=MOTIF[:4]+MOTIF[6:]
    for k,fam,paras in corpus(root):
        source=k[:2]
        total[source]["texts"]+=1
        total[source]["paragraphs"]+=len(paras)
        keep=k in LOOKUP
        streams=list(parts(tokenize(paras,digits=True),False))
        work=Counter()
        if keep:
            for line in sections:
                if line["work"]!=k:
                    continue
                lo,hi=int(line["start"]),int(line["end"])
                q=int(line["unit"]),int(line["slot"])
                assert q not in groups[k]
                if q==LOOKUP[k]:
                    assert (lo,hi)==EXPECTED[k]
                windows=[a for a in streams if lo<=a[0][0]<=hi]
                groups[k][q]=windows
                tall=Counter()
                for a in windows:
                    tall.update(dict(zip(MOTIF,vec(cues(a)))))
                records.append([k,*q,lo,hi,sum(map(len,windows)),*[tall[c] for c in MOTIF],
                                int(all(tall[c] for c in need)),int(all(tall[c] for c in MOTIF))])
                if q==LOOKUP[k]:
                    for mode in ("narrow","broad"):
                        out=Counter(filtered(windows,mode))
                        headers.append([k,mode,sum(out.values())," ".join(sorted(set(out)))])
        for a in streams:
            total[source]["runs"]+=1
            total[source]["tokens"]+=len(a)
            d=cues(a)
            if d:
                work.update(dict(zip(MOTIF,vec(d))))
                if ("gold" in d and "silver" in d and ("mithqal" in d or "year" in d or "dinar" in d)
                    or "ten_thousand" in d or "one_thousand" in d):
                    metals.append([k,fam,loc(a,0),loc(a,-1),*vec(d),width(d,MOTIF[:4]),
                                   width(d,need),width(d,MOTIF)])
                for tag in ("metals","metals_weight","all_but_small","all"):
                    req={"metals":MOTIF[:2],"metals_weight":MOTIF[:3],
                         "all_but_small":need,"all":MOTIF}[tag]
                    if all(t in d for t in req):
                        total[source][tag]+=1
            for i,(_,_,w) in enumerate(a):
                if not NUM.fullmatch(w):
                    continue
                total[source]["markers"]+=1
                if i+1>=len(a):
                    continue
                total[source]["followers"]+=1
                m=NAME.fullmatch(a[i+1][-1])
                j=i+1
                if m is None and re.fullmatch(PREFIX+"(?:حرف|حروف|اسم)",a[j][-1]) and i+2<len(a):
                    m=NAME.fullmatch(a[i+2][-1])
                    j=i+2
                if m is not None:
                    phrases.append([k,fam,loc(a,i),loc(a,j),j-i,m[1],a[j][-1],
                                    " ".join(sorted(d)),example(a,i,j,10)])
            for i,j,v,typ,l,r in candidates(a,AMOUNTS):
                explicit.append([k,fam,loc(a,i),loc(a,j),v,typ,l,r,
                                 " ".join(sorted(d)),example(a,i,j,9)])
        if all(work[c] for c in need):
            total[source]["works_all_but_small"]+=1
    assert {k:len(v) for k,v in groups.items()}=={"BB00001":162,"BB00020":190,"BB00035":147}
    rs,alt=parallel(groups)
    keys="mask cut feature source target"
    tags=" ".join(MOTIF)
    col="texts paragraphs runs tokens markers followers metals metals_weight all_but_small all works_all_but_small"
    save(dest,"gold-counts.csv","author "+col,[[s,*[total[s][c] for c in col.split()]] for s in sorted(total)])
    save(dest,"gold-gates.csv","work unit slot first last tokens "+tags+" joint full",records)
    save(dest,"gold-masks.csv","work mask length retained_types",headers)
    save(dest,"gold-rank.csv",keys+" rank ties n passed score last_rank last_ties last_n rival rival_score query_size target_size empty",rs)
    save(dest,"gold-alternatives.csv",keys+" location intended score common largest_terms",alt)
    save(dest,"gold-cues.csv","work family first last "+tags+" min4 min6 min8",metals)
    save(dest,"gold-names.csv","work family first last distance name as_written signals context",phrases)
    save(dest,"gold-explicit.csv","work family first last value form left right signals context",explicit)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path,nargs="?")
    p.add_argument("dest",type=Path,nargs="?")
    args=p.parse_args()
    trial()
    if args.root:
        if not args.dest:
            p.error("output path required")
        compute(args.root,args.dest)
