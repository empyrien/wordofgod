"""Test the Persian verb following 'number' and the words of the eleven lines.

Run with no arguments for synthetic checks. With arguments supply the root
containing collection/, prayers/ and plates/japa16.html, and the output path.
Source locations retain the original paragraph and one-based word numbers.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from html.parser import HTMLParser
from itertools import groupby, product
from pathlib import Path
import argparse
import json
import re
import unicodedata

from reduced import NUM, value, short, parts, tokenize, inclusion, save
from precedents import commentary, devotional

HERE = Path(__file__).resolve().parent
ARTICLE = ("written","bare")
WORDS = ("فرض","مقت")
# Strict marker is imported from reduced. Other markers are for description only.
PREFIX = r"[وف]?(?:[بل]?(?:ال)?|لل)"
WANTED = re.compile(PREFIX+r"(فرض|مقت)")
NUMBER = re.compile(PREFIX+r"(?:عدد|تعداد|اعداد|شمار|شماره|مقدار)")
INHERIT = re.compile("ارث|ميراث|مواريث|ورث|وارث|تورث|موروث")
AMOUNTS = """يك دو سه چهار پنج شش هفت هشت نه ده يازده دوازده سيزده چهارده پانزده
شانزده هفده هجده هيجده نوزده بيست سي چهل پنجاه شصت هفتاد هشتاد نود صد يكصد
دويست سيصد چهارصد پانصد ششصد هفتصد هشتصد نهصد هزار دوهزار هزاران
واحد واحدة احد احدي اثنين اثنان ثلاثة ثلاث اربعة اربع خمس خمسة ست ستة سبع سبعة
ثمان ثمانية تسع تسعة عشر عشرة عشرين عشرون ثلاثين ثلاثون اربعين اربعون خمسين خمسون
ستين ستون سبعين سبعون ثمانين ثمانون تسعين تسعون مائة مئة مائتين مئتين الف الفين
سهم سهام اسهم حصه حصة حصص قسم اقسام قسمت مبلغ قدر نصف نيم ثلث ربع سدس سبع ثمن
تسع عشر""".split()
QUANTITY = re.compile(PREFIX+"(?:"+"|".join(AMOUNTS)+")")
RUN = re.compile("عدد(?:فرض|المقت|مقت)")
FRAMES = ("عددفرض","عددالمقت","عددمقت")
FIG = range(1,20)
LINE = range(1,12)
GRID = tuple(product(FIG,LINE))
OLD = (540,480,420,360,300,240,180)
NEW = (1080,390,330,270,210,150,90)
INTEREST = set(OLD+NEW+(2520,90))
SOURCE = HERE.parent/"abjad-weights"
MACHINE = HERE.parent/"machine"


def admin(root):
    """Use the AB catalogue inclusion rule. Tokenize raw text to preserve digits."""
    rows = commentary.ab_catalog(root)
    seen = set()
    for archive in commentary.SNAPSHOT["sha256"]:
        if archive.startswith("original-"):
            for name,raw in commentary.contents(root,archive):
                k = name.removesuffix(".txt")
                if k in rows:
                    assert k not in seen
                    seen.add(k)
                    yield k,k,list(enumerate(commentary.paragraphs(raw),1))


def corpus(root):
    yield from inclusion.readings(root/"collection")
    yield from admin(root/"collection")
    for pin,rows in groupby(devotional(root/"prayers"),key=lambda t:t[0]):
        yield pin,pin,[(n,t) for _,n,t in rows]


class Published(HTMLParser):
    """Recheck the saved publisher's table, exact text first, before use."""
    def __init__(self):
        super().__init__()
        self.record = None
        self.lines = []

    def handle_starttag(self,tag,attrs):
        if tag=="p":
            self.record=[]

    def handle_data(self,data):
        if self.record is not None:
            self.record.append(data)

    def handle_endtag(self,tag):
        if tag=="p" and self.record is not None:
            one=" ".join("".join(self.record).split())
            if one.startswith("الهيكل ") and len(re.findall(r"\S+\s+[٠-٩]+",one))==11:
                self.lines.append(one)
            self.record=None


def number(word):
    return value(word)+word.count("ء")


def tables(html):
    old=json.loads((MACHINE/"fifth.json").read_text())
    between=json.loads((MACHINE/"between.json").read_text())
    ool=json.loads((SOURCE/"table.json").read_text())
    if html is not None:
        c=Published()
        c.feed(unicodedata.normalize("NFC",html.read_text()))
        digest=sha256(("\n".join(c.lines)+"\n").encode()).hexdigest()
        assert digest==ool["source_sha256"]==between["digest"]
        assert [[int(n) for n in re.findall("[٠-٩]+",s)] for s in c.lines]==ool["rows"]
    x,y={},{}
    for f,l in GRID:
        r=between["lines"][l-1]
        n,v=r["words"][f-1],r["sums"][f-1]
        assert number(n)==v
        x[f,l]=(n,ool["rows"][f-1][l-1],v)
        q=old["pi"][f-1]
        if l<=len(q["names"]):
            m,w=q["names"][l-1],q["values"][l-1]
            assert number(m)==w
            y[f,l]=(m,q["figures"][l-1],w)
    assert len(x)==209 and len(y)==203
    assert set(x)-set(y)=={(10,j) for j in range(6,12)}
    return {"OOL":x,"PI":y},old["base"]


def loc(item):
    return str(item[0])+"."+str(item[1])


def span(a,offsets):
    return " ".join(loc(a[j])+"."+a[j][2] for j in offsets)


def near(i,n,r):
    return (j for j in range(max(0,i-r),min(i+r+1,n)) if i!=j)


def amounts(w):
    return w.isdigit() or NUMBER.fullmatch(w) or QUANTITY.fullmatch(w)


def stripped(a):
    """Word-boundary diagnostic. Retain real starts and ends, never score twice."""
    seq=[]
    def fragments(block):
        if not block:
            return
        full="".join(i[-1] for i in block)
        found=list(RUN.finditer(full))
        if not found:
            return
        positions=[(j,k) for j,u in enumerate(block) for k in range(len(u[-1]))]
        for m in found:
            i,s=positions[m.start()]
            j,e=positions[m.end()-1]
            yield [loc(block[i]),s,loc(block[j]),len(block[j][-1])-e-1,
                   m.group()," ".join(t[-1] for t in block[i:j+1]),
                   " ".join(t[-1] for t in block[max(0,i-3):j+4])]
    for item in a:
        if item[-1].isdigit():
            yield from fragments(seq)
            seq=[]
        else:
            seq.append(item)
    yield from fragments(seq)


def single(a,i,focus):
    n=len(a)
    left=a[i-1][-1] if i else ""
    right=a[i+1][-1] if i<n-1 else ""
    amount=span(a,[j for j in near(i,n,6) if amounts(a[j][-1])])
    estate=span(a,[j for j in near(i,n,40) if INHERIT.search(a[j][-1])])
    return [loc(a[i]),focus,a[i][-1],int(a[i][-1]==focus),
            left,right,int(bool(NUM.fullmatch(left))),int(bool(NUMBER.fullmatch(left))),
            int(right=="شود"),amount,estate]


def context(a,i,r=4):
    return " ".join(w for n,x,w in a[max(0,i-r):i+1+r])


@lru_cache(None)
def families(pin):
    if pin in inclusion.GROUPS:
        return inclusion.GROUPS[pin]["main"]
    return pin


def eligible(a,i):
    return bool(i>0 and not a[i][-1].isdigit() and NUM.fullmatch(a[i-1][-1]))


def forms(w):
    return (("written",w),("bare",short(w)))


def scan(root,mat):
    tablewords={t[0] for grid in mat.values() for t in grid.values()}
    allterms=defaultdict(lambda:defaultdict(dict))
    primary=defaultdict(lambda:defaultdict(list))
    counted,placed,joined,signals,stats=[],[],[],[],Counter()
    records=set()
    for pin,fam,raw in corpus(root):
        assert pin not in records and families(pin)==fam
        records.add(pin)
        prefix=pin[:2]
        stats[prefix,"records"]+=1
        marks=[]
        for a in parts(tokenize(raw,digits=True),False):
            stats[prefix,"tokens"]+=len(a)
            joined.extend([pin,fam,*r] for r in stripped(a))
            for i,item in enumerate(a):
                w=item[2]
                if INHERIT.search(w):
                    marks.append((loc(item),w))
                match=WANTED.fullmatch(w)
                if match:
                    placed.append([pin,fam,*single(a,i,match[1]),context(a,i)])
                if not pin.startswith(("BH","BB")):
                    continue
                e=eligible(a,i)
                if e:
                    stats[prefix,"number"]+=1
                for policy,name in forms(w):
                    if name not in tablewords:
                        continue
                    if pin.startswith("BH"):
                        allterms[policy][name].setdefault(pin,loc(item))
                        if e:
                            primary[policy][name].append((pin,loc(item)))
                    if e:
                        estate=span(a,[j for j in near(i,len(a),40) if INHERIT.search(a[j][-1])])
                        counted.append([pin,fam,loc(item),policy,name,w,a[i-1][-1],
                                        a[i+1][-1] if i+1<len(a) else "",estate,context(a,i,7)])
        if marks:
            signals.append([pin,fam,len(marks)," ".join(k+"."+w for k,w in marks)])
            stats[prefix,"keyword_records"]+=1
    return stats,signals,placed,joined,counted,primary,allterms


def rollup(rows):
    keys=["all","exact","number","context_number","before_shavad","quantity6",
          "inheritance40","number_and_shavad","number_and_inheritance40"]
    groups=defaultdict(list)
    for r in rows:
        for style in ("prefix","literal"):
            if style=="literal" and not r[5]:
                continue
            for sign,name in zip((True,r[5],r[8],r[9],r[10],r[11],r[12],
                                  r[8] and r[10],r[8] and r[12]),keys):
                if sign:
                    groups[r[0][:2],r[3],style,name].append(r)
    for panel,word,style,condition in product(sorted({r[0][:2] for r in rows}),
                                               WORDS,("literal","prefix"),keys):
        a=groups[panel,word,style,condition]
        yield [panel,word,style,condition,len(a),len({r[0] for r in a}),len({r[1] for r in a})]


def check():
    a=list(parts(tokenize([(3,"اول عدد فرض شود دوم مقدر ارث … ميراث المقت"),
                            (4,"والمقت ۵ عددالمقت")],digits=True),False))
    assert WANTED.fullmatch("فللمقت") and WANTED.fullmatch("وبالفرض")
    assert not any(WANTED.fullmatch(v) for v in ("مقتدر","افرض","فريضه","المقتدر","فرضها","فرضت"))
    assert single(a[0],2,"فرض")[6:9]==[1,1,1]
    assert "ارث" in single(a[0],2,"فرض")[-1]
    assert [r[4] for u in a for r in stripped(u)]==["عددفرض","عددالمقت"]
    assert eligible(a[0],2) and not eligible(a[2],0)
    assert short("المقت")=="مقت" and number("مقت")==540 and number("فرض")==1080
    assert not list(stripped([(1,1,"عدد"),(1,2,"23"),(1,3,"فرض")]))
    assert list(stripped([(1,1,"وعددفر"),(1,2,"ضها")]))[0][1:5]==[1,"1.2",2,"عددفرض"]
    assert [f for f,w in forms("المقت") if w=="مقت"]==["bare"]
    assert not INHERIT.search("مقت")
    assert len(list(rollup([["BB00001","f",*single(a[0],2,"فرض"),""]])))==36
    x,_=tables(None)
    assert len(x["PI"])==203

def inventory(root,out):
    out.mkdir(parents=True,exist_ok=True)
    m,_=tables(root/"plates/japa16.html")
    totals,signals,placed,joined,counted,primary,allterms=scan(root,m)
    assert (totals["BB","number"],totals["BH","number"])==(848,205)
    save(out,"fard-total.csv","panel measure n",
         ([p,k,n] for (p,k),n in sorted(totals.items())))
    save(out,"fard-signals.csv","pin family n markers",signals)
    save(out,"fard-concordance.csv","pin family place word form exact left right after_number "
         "after_any_number shavad quantities inheritance context",placed)
    save(out,"fard-joined.csv","pin family first prefix last suffix target form context",joined)
    save(out,"fard-counts.csv","panel word form select n works families",rollup(placed))
    save(out,"fard-numbered.csv","pin family place policy name form previous next "
         "inheritance context",counted)
    entries=[]
    for policy in ARTICLE:
        for name,sources in sorted(allterms[policy].items()):
            for pin,where in sorted(sources.items()):
                entries.append([policy,name,pin,families(pin),where])
    save(out,"fard-present.csv","policy name pin family first",entries)
    # All positions in primary are retained in fard-numbered.csv above.
    for policy in ARTICLE:
        for name,positions in primary[policy].items():
            assert all(k in allterms[policy][name] for k,x in positions)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    check()
    if args.root:
        if not args.out:
            parser.error("Please supply the results directory.")
        inventory(args.root,args.out)
