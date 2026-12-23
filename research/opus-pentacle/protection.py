"""Count cues, addresses and occurrences in the earlier protection prayer.

Run against local sources only. See protection-plan.md and protection-words-plan.md.
Edition keys are short descriptions. Hashes of the extracted bodies are stable
across changes in the site layout. No collection of prayers is redistributed.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from html import unescape
from itertools import combinations, permutations, product
import json
from pathlib import Path
import re

from mim import inclusion, normalize, keep_numbers, txt

HERE = Path(__file__).resolve().parent
EDITIONS = ("sadaat", "islam4u")
BIDI = dict.fromkeys(list(range(0x202a,0x202f))+[0x200e,0x200f,0x61c]+list(range(0x2066,0x206a)))
TARGETS = {"long":("BB00126",(8,)), "short":("BB00126",(9,)),
           "close":("BB00001",(1281,)), "discussion":("BB00001",range(1277,1281)),
           "declarations":("BB00312",range(1,73))}
MARK = re.compile("[وف]?ب?كل")
SHAY = ("شيء", "شئ", "شي")
WA = re.compile("واو")
COUNT = re.compile("كلم|لفظ|بيت|عدد|عطف|فصل|وصل")
NOUN = re.compile("اسم|اسما|الاسما|نام")
# Surface stems. No semantic verdict encoded.
STEMS = {"C":re.compile("^[وب]?(?:ال)?امر"), "K":re.compile("علم"),
         "P":re.compile("قدر|قدير"), "M":re.compile("ملك"), "B":re.compile("بدع")}
PROFILES = ("literal", "bound", "spelling", "both")


def digest(text):
    return sha256(text.encode("utf8")).hexdigest()


def sections(html, name):
    # The layouts are the ones used in research/five-attributes/score.py.
    plain = lambda s: unescape(re.sub("<[^>]*>", " ", s))
    if name == 'islam4u':
        p = re.split(r"\(\s*(\d+)\s*\)",plain(html))[1:]
        rows = list(zip(p[::2],p[1::2]))
    else:
        rows = [(n,plain(f)) for n,f in re.findall(
            r'<span class="ayah-num">(\d+)</span>(.*?)(?:<br[^>]*>|</p>)',html,re.S)]
    if [int(t[0]) for t in rows] != list(range(1,101)):
        raise ValueError(f"Check section markers for {name}")
    return dict((int(k),v) for k,v in rows)


def groups(raw, direction=False, supplied=False, coordinated=False):
    # 'supplied' only restores bracketed whole addresses. Single suggested
    # alternatives inside an address are not spliced into a new phrase.
    def choose(m):
        return m[1] if supplied and normalize(m[1]).startswith("يا ") else " "
    raw = re.sub(r"\[([^\]]+)\]",choose,raw)
    if direction:
        raw = raw.translate(BIDI)
    main = normalize(raw).partition("سبحانك يا لا اله")[0].strip()
    if supplied:
        main = main.replace("ياخالق ", "يا خالق ")
    lead,*addrs = (" "+main).split(" يا ")
    assert lead.strip() in ("","بسم الله الرحمن الرحيم","اللهم اني اسالك باسمك",
                            "اللهم اني اسئلك باسمك","بسم الله الرحمن الرحيم اللهم اني اسالك باسمك")
    if coordinated:
        # One double address. This convention does not suppress either noun.
        if len(addrs)>=2 and addrs[-2]=="حي" and addrs[-1].startswith("قيوم لا تاخذه"):
            addrs[-2:] = ["حي يا "+addrs[-1]]
    return addrs


def tokens(text, profile):
    if profile in ("spelling","both"):
        text = text.translate(BIDI)
    words = normalize(text).split()
    if profile in ("spelling","both"):
        words = ["شيء" if w in SHAY else w for w in words]
    if profile in ("bound","both"):
        # Split only initial waw with at least two following letters. Keep
        # standalone conjunctions everywhere in this sensitivity analysis.
        words = [p for w in words for p in (("و",w[1:]) if w[0]=="و" and len(w)>2 else (w,))]
    else:
        words = [w for w in words if w!="و"]
    return words


def matches(a,b):
    """Start and length of all longest exact stretches. Zero-based internally."""
    best=0
    where=[]
    right=defaultdict(list)
    for j,w in enumerate(b):
        right[w].append(j)
    for i,w in enumerate(a):
        for j in right.get(w,()):
            n=1
            while i+n<len(a) and j+n<len(b) and a[i+n]==b[j+n]:
                n+=1
            if n>best:
                best=n
                where=[]
            if n==best:
                where.append((i,j))
    return best,where


def comparisons(named, texts, out):
    keyrows=[]
    scores=[]
    for profile in PROFILES:
        adjusted = profile in ("spelling","both")
        for q,(pin,indices) in TARGETS.items():
            corpus = {i:tokens(texts[pin][i],profile) for i in indices}
            for name,sections in named.items():
                totals={}
                for section,fragment in sections.items():
                    best,spans=0,[]
                    for slot,addr in enumerate(groups(fragment,direction=adjusted),1):
                        a=tokens(addr,profile)
                        for i,b in corpus.items():
                            n,hits=matches(a,b)
                            if n>best:
                                best,spans=n,[]
                            if n and n==best:
                                spans.extend([[i,slot,h+1,j+1] for h,j in hits])
                    totals[section]=best
                    scores.append([name,profile,q,section,best," ".join("/".join(map(str,t)) for t in spans)])
                keyrows.append(dict(edition=name,profile=profile,source=q,
                                    score55=totals[55],best=max(totals.values()),
                                    as_good=sum(n>=totals[55] for n in totals.values()),
                                    distribution=dict(sorted(Counter(totals.values()).items())),
                                    winners=[i for i,n in totals.items() if n==max(totals.values())]))
    txt(scores,out,"address-scores.csv","edition profile query section longest paragraph_slot_addressStart_queryStart")
    return keyrows


def starts(words):
    return [j for j,w in enumerate(words[:-1]) if MARK.fullmatch(w) and words[j+1] in SHAY]


def places(words):
    d = defaultdict(list)
    for j,w in enumerate(words):
        for t,p in STEMS.items():
            if p.search(w):
                d[t].append(j)
    d["A"]=starts(words)
    return d


def ordered(pts):
    return any(x<y<z for x,y,z in product(pts["M"],pts["C"],pts["P"]))


def features(addrlist):
    words=[a.split() for a in addrlist]
    hits=[places(w) for w in words]
    points=defaultdict(list)
    for i,d in enumerate(hits,1):
        for t,ids in d.items():
            points[t].extend((i,x+1) for x in ids)
    runs=[i+1 for i in range(len(hits)-2) if all(h["A"] for h in hits[i:i+3])]
    direct=[i+1 for i,h in enumerate(hits) if all(h[t] for t in "AMCP")]
    wrap=ordered(points)
    return points, runs, direct, wrap


def measure(named,out):
    flags,census={},[]
    for name,sec in named.items():
        flags[name]={}
        for mode in ("literal","supplied","phrases"):
            data={k:groups(v,True,mode!="literal",mode=="phrases") for k,v in sec.items()}
            alladdr=[a for row in data.values() for a in row]
            tally=Counter(alladdr)
            counts=Counter()
            for k,addrs in data.items():
                pts,runs,direct,order=features(addrs)
                which="".join(t for t in "AMCPKB" if pts[t])
                counts.update("".join(r) for r in combinations(which,3))
                census.append([name,mode,k,len(addrs),len(set(addrs)),which,int(order),
                               " ".join(map(str,runs))," ".join(map(str,direct)),
                               *[" ".join(f"{i}/{j}" for i,j in pts[t]) for t in "AMCPKB"]])
            flags[name][mode]=dict(total=len(alladdr),different=len(tally),max_frequency=max(tally.values()),
                                 not_ten={k:len(a) for k,a in data.items() if len(a)!=10},
                                 triple_counts={"".join(t):counts["".join(t)] for t in combinations("AMCPKB",3)},
                                 addresses_sha256=digest(json.dumps(data,ensure_ascii=False,sort_keys=True)))
    txt(census,out,"addresses.csv","edition mode section units distinct observed MCP_order consecutive_A direct_AMCP A M C P K B")
    return flags

def numerals():
    forms = {"1001":1001,"2001":2001,"هزارويك":1001,"دوهزارويك":2001,
             "يكهزارويك":1001}
    for a in ("الف","الفا","الفان","الفين","الفي"):
        for b in ("واحد","واحدا","واحدة","واحده","احد","احدا","احدي"):
            for first,second in ((a,b),(b,a)):
                forms[first+"و"+second] = 1001 if a in ("الف","الفا") else 2001
    return forms


NUMBERS=numerals()
PREFIX=re.compile("^[فوب]?")
GLOSS=re.compile(r"اسم|نام")


def count_words(words):
    """Candidate numeral expressions, not an interpretation of the original."""
    for i,w in enumerate(words):
        if not any(k in w for k in ("1001","2001","الف","هزار","واحد","احد","دو","يك")):
            continue
        for j in range(i,min(i+5,len(words))):
            joined="".join(words[i:j+1])
            for body in (joined,PREFIX.sub("",joined,1)):
                # Also retain a number directly joined to اسم by the inventory.
                num = GLOSS.split(body,1)[0]
                if num in NUMBERS:
                    yield i,j,NUMBERS[num]
                    break


def count_scan(words):
    for i,j,n in count_words(words):
        hits=[q for q in range(max(0,i-12),min(len(words),j+13)) if NOUN.search(words[q])]
        if hits:
            yield "number-"+str(n),i,j,hits
    for i,w in enumerate(words):
        if "جوشن" in w:
            yield "coat",i,i,[]
        if WA.search(w):
            pts=[q for q in range(max(0,i-12),min(len(words),i+13)) if COUNT.search(words[q])]
            if pts:
                yield "waw",i,i,pts
        if "عطف" in w:
            pts=[q for q in range(max(0,i-3),min(len(words),i+4)) if "حرف" in words[q]]
            if pts:
                yield "link",i,i,pts


def triples(words):
    marks=starts(words)
    for j in range(len(marks)-2):
        p=marks[j:j+3]
        if p[2]-p[0]>22:
            continue
        vicinity=[[t for t in range(max(0,m-4),min(len(words),m+5))] for m in p]
        hits={}
        for order in permutations("CKP"):
            options = [[idx for idx in group if STEMS[name].search(words[idx])]
                       for group,name in zip(vicinity,order)]
            possible = [(x+1,y+1,z+1) for x,y,z in product(*options) if x<y<z]
            if possible:
                hits["".join(order)] = possible
        yield p,hits


def enumerate_texts(collection,out,contexts=False):
    selections={}
    mtable,ctable=[],[]
    counts={"BB":Counter(),"BH":Counter()}
    for pin,fam,paras in inclusion.readings(collection):
        if any(pin==p for p,_ in TARGETS.values()):
            selections[pin]=dict(paras)
        total=counts[pin[:2]]
        total["records"]+=1
        stream,where=[],[]
        for n,raw in paras:
            seq = keep_numbers(raw.translate(BIDI))
            where.extend((n,z) for z in range(1,len(seq)+1))
            stream.extend(seq)
        total["words_and_numerals"]+=len(stream)
        for label,i,j,cues in count_scan(stream):
            total[label]+=1
            ctable.append([pin,fam,label,*where[i],i+1,j+1," ".join(stream[i:j+1]),
                           " ".join(str(k+1) for k in cues)," ".join(stream[k] for k in cues)])
            if contexts:
                print(label,pin,where[i][0],i+1," ".join(stream[max(i-13,0):j+14]))
        # The reference sentence and the comparison use the consonantal forms.
        # Keep all actual word boundaries in the inventory order. RLM does not
        # create a second word out of a single hamza. No crossing records.
        total["all_things"]+=len(starts(stream))
        for p,hits in triples(stream):
            total["triples"]+=1
            total.update(hits.keys())
            mtable.append([pin,fam,*where[p[0]],*(i+1 for i in p),
                           p[2]-p[0],json.dumps(hits,separators=(",",":"),sort_keys=True)])
            if contexts and hits:
                print("orders",pin,where[p[0]][0],p[0]+1,",".join(hits),
                      " ".join(stream[max(0,p[0]-7):p[2]+8]))
    assert sum(row["records"] for row in counts.values())==12312
    assert len(selections["BB00312"])==72
    txt(sorted(ctable),out,"prayer-cues.csv",
        "pin family kind paragraph offset start end form cue_positions cues")
    txt(sorted(mtable),out,"all-things.csv",
        "pin family paragraph offset first second third span orders")
    return selections,counts


def trial():
    assert matches(["a","b","a"],["b","a","b","a"])==(3,[(0,1)])
    assert not list(triples("كل شيء كل انه كل شئ".split()))
    sample="كل شيء امره علمه بكل شئ و الي كل شيء قدرته".split()
    p,h=next(triples(sample))
    assert h['CKP']==[(3,4,11)] and p==[0,4,8]
    assert not list(triples(["كل","شيء"]*2+["اسم"]*19+["كل","شيء"]))
    assert list(count_scan("هزار و يك اسم".split()))[0]==("number-1001",0,2,[3])
    assert list(count_scan("اسماء الفين و واحد".split()))[0][0]=='number-2001'
    assert list(count_scan(["هزار","و","يك"]+["ب"]*12+["اسم"]))==[]
    assert list(count_scan(keep_numbers("عدد اسم ۲۰۰۱")))[0][0]=="number-2001"
    assert tokens("و الارض و ما كل شي\u200fء","both")==["و","الارض","و","ما","كل","شيء"]


def main(collection,files,out,contexts):
    trial()
    out.mkdir(parents=True,exist_ok=True)
    named={name:sections((files/(name+".html")).read_text(encoding="utf8"),name) for name in EDITIONS}
    report={"editions":measure(named,out)}
    selected,counts=enumerate_texts(collection,out,contexts)
    report["scan"]=counts
    report["comparison"]=comparisons(named,selected,out)
    (out/"protection.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path)
    parser.add_argument("html",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--contexts",action="store_true")
    a=parser.parse_args()
    main(a.collection,a.html,a.out,a.contexts)
