"""Register choices BEFORE examining demonstrative returns. Use Python 3.9+.
python3 -B pen_index.py COLLECTION EMPTY_DIR
No program of this study scores a return in this step. See pen-transfer-plan.md.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv, sys
from hashlib import sha256
from pathlib import Path

from ending import modes, inclusion
from five_numbers import keys, candidates

MAIN = inclusion.GROUPS["BB00005"]["main"]
COUNTS = {"عدد", "وعدد", "فعدد", "بعدد", "وبعدد", "فبعدد"}
ALPHABET="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
# Some stems end in an optional final hamza. Eye, thousand, etc. are
# deliberately kept as ambiguities. Some single written letters are particles.
NAMES="""الف باء/با جيم دال هاء/ها واو زاء/زاي/زا حاء/حا طاء/طا ياء/يا
كاف لام ميم نون سين عين فاء/فا صاد قاف راء/را شين تاء/تا ثاء/ثا خاء/خا
ذال ضاد ظاء/ظا غين""".split()
VALUES=list(range(1,10))+list(range(10,100,10))+list(range(100,1000,100))+[1000]
assert len(VALUES)==len(ALPHABET)==len(NAMES)==28
NAMED={"ال"+name:v for s,v in zip(NAMES,VALUES)for name in s.split("/")}
SHORT={n[2:]:v for n,v in NAMED.items()}
ALL={**NAMED,**SHORT,**dict(zip(ALPHABET,VALUES))}
CAPS=("article","wide")
PROFILES=("literal","nouns","any")
SPELLINGS=("attach","fold")


def save(out,name,columns,rows):
    with (out/(name+".csv")).open("x",encoding="utf8",newline="")as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def fingerprint(words):
    return sha256((" ".join(words)).encode()).hexdigest()


def locate(j,rows,ends):
    i=bisect_right(ends,j)
    return rows[i][0],1+j-(ends[i-1] if i else 0)


def series(rows):
    offsets,ends=keys(rows)
    w=[x for _,v in rows for x in v]
    before_break={k-2 for k in ends}
    breaks=set(ends)
    cues=[j for j,x in enumerate(w[:-1]) if x in COUNTS and w[j+1] in ALL and j+1 not in breaks]
    c={"article":[j for j in cues if w[j+1] in NAMED],"wide":cues}
    runs=[]
    for pair,slots in candidates(offsets,45,False):
        if len(slots)<5 or any(j in before_break for j in slots):
            continue
        opts=[w[j+2] for j in slots]
        diff=len(set(opts))
        det=sum(x.startswith("ال") and len(x)>=4 for x in opts)
        if diff<3:
            continue
        methods=["any"]
        if diff>=4 and 2*diff>=len(slots) and 5*det>=4*len(slots):
            methods.append("nouns")
            if pair==("من","ذلك"):
                methods.append("literal")
        runs.append((slots[0],pair,slots,methods,diff,det))
    runs.sort()
    return w,ends,c,runs


def assignments(cues,runs):
    for cap in CAPS:
        offsets=cues[cap]
        for group in PROFILES:
            seen=set()
            for start,pair,slots,methods,diff,det in runs:
                if group not in methods:
                    continue
                k=bisect_left(offsets,start-1)-1
                if k<0 or offsets[k]<start-400:
                    continue
                j=offsets[k]
                first=int(j not in seen)
                seen.add(j)
                yield cap,group,j,first,pair,slots,diff,det


def panel(pin,family,spell,rows,tables):
    w,ends,cues,runs=series(rows)
    one=(pin[:2],pin,family,int(family==MAIN),spell)
    for j in cues["wide"]:
        tables["numerals"].append((*one,j+1,*locate(j,rows,ends),w[j],w[j+1],ALL[w[j+1]],int(w[j+1] in NAMED)))
    totals=Counter()
    for cap,group,j,first,pair,slots,diff,det in assignments(cues,runs):
        label=cap,group
        options=[w[i+2] for i in slots]
        start,end=slots[0],slots[-1]
        ordinal=ALL[w[j+1]]
        k=ordinal-1
        totals[label,"selected"]+=1
        if first:
            totals[label,"chosen"]+=1
            if ordinal<=len(slots):
                totals[label,"possible"]+=1
        if ordinal<=len(slots):
            z=slots[k]+2
            target=(z+1,*locate(z,rows,ends),w[z])
        else:
            target=("","","","")
        tables["predictions"].append((*one,cap,group,first,j+1,start-j,w[j+1],ordinal,
            " ".join(pair),start+1,*locate(start,rows,ends),end+1,*locate(end,rows,ends),
            len(slots),diff,det,*target,fingerprint(options)," ".join(str(i+1)for i in slots)))
    for cap in CAPS:
        for group in PROFILES:
            label=(cap,group)
            table=tables["counts"][pin[:2],int(family==MAIN),spell,cap,group]
            table.update(records=1,cues=len(cues[cap]),series=sum(group in item[3] for item in runs),
                         matching=totals[label,"selected"],chosen=totals[label,"chosen"],in_range=totals[label,"possible"])


def sweep(source,out):
    from collections import defaultdict
    out.mkdir()
    tables=dict(numerals=[],predictions=[],counts=defaultdict(Counter))
    for pin,family,paras in inclusion.readings(source):
        for spell,rows in modes(paras):
            if spell in SPELLINGS:
                panel(pin,family,spell,rows,tables)
    head="author pin family familiar spell "
    save(out,"numerals",head+"i p w marker sign ordinal article",tables["numerals"])
    save(out,"predictions",head+"cap group first cue distance sign ordinal pair start p1 w1 last p2 w2 n diff definite target tp tw guess hash positions",tables["predictions"])
    labels="records cues series matching chosen in_range"
    save(out,"counts","author familiar spell cap group "+labels,
         ((*k,*(a[c]for c in labels.split()))for k,a in sorted(tables["counts"].items())))
    save(out,"sums","file sha256",[(file.name,sha256(file.read_bytes()).hexdigest())for file in sorted(out.glob("*.csv"))])


def checks():
    assert NAMED["السين"]==60 and NAMED["الهاء"]==5 and ALL["ق"]==100
    rows=[(1,("عدد","القاف","عدد","الهاء"))]
    rows.extend((i+2,("قل","من","ذلك","ال"+c+"ب","فيه"))for i,c in enumerate("ابجده"))
    w,ends,c,r=series(rows)
    x=[a for a in assignments(c,r) if a[:2]==("article","nouns")]
    assert len(x)==1 and x[0][2:4]==(2,1) and x[0][4]==("من","ذلك")
    assert locate(x[0][5][-1]+2,rows,ends)==(6,4)
    assert w[x[0][5][4]+2]=="الهب"
    assert not series([(1,("عدد",)),(2,("السين",))])[2]["article"]
    assert not series(rows[:-1])[3]
    assert not series(rows[:-1]+[(7,("من","ذلك")),(8,("الهب",))])[3]
    s=[(1,("عدد","الهاء")+("بعيد",)*398)]+[(i,t[1:])for i,t in rows[1:]]
    assert next(assignments(*series(s)[2:]))[2]==0
    s[0]=(1,s[0][1]+("بعيد",))
    assert not list(assignments(*series(s)[2:]))
    assert "العين" in NAMED and "عين" not in NAMED and "عين" in ALL


if __name__=="__main__":
    checks()
    if len(sys.argv)>1:
        sweep(Path(sys.argv[1]),Path(sys.argv[2]))
