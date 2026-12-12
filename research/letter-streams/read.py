"""Discovery of potential long acrostics with a comparison text fixed by the corpus."""
from pathlib import Path
from collections import Counter, defaultdict
import sys, json, re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'partial-inventory'))
from inventory import records, normalize, paragraphs

MIN=14
FIELDS=("first","last","bare","second")


def texts(folder,part):
    for pin,_,raw in records(folder):
        kept=pin.startswith("BB") or pin[-1] in "0123456"
        if kept==(part=="development"):
            yield pin,[normalize(x).split() for x in paragraphs(raw)]


def catalog(source):
    # Store only a single pointer to each prefix, chaining the collisions.
    index={}
    back={}
    for i,(pin,ps) in enumerate(source):
        for j,w in enumerate(ps):
            s="".join(w)
            offset=0
            for k,token in enumerate(w[:-2]):
                frag=s[offset:offset+MIN]
                offset+=len(token)
                if len(frag)<MIN:break
                pos=(i,j,k)
                if frag in index:back[pos]=index[frag]
                index[frag]=pos
    return index,back


def series(ps):
    w=sum_lists(ps)
    for size in (1,2,3):
        if len(w)<MIN+size-1:continue
        base=defaultdict(list)
        for i,l in enumerate(zip(*(w[j:] for j in range(size)))):
            base[l].append(i)
        for key,places in base.items():
            if len(places)<MIN:continue
            marker=" ".join(key)
            yield marker,"after",[(p+size,w[p+size]) if p+size<len(w) else (-1,"") for p in places]
            yield marker,"before",[(p-1,w[p-1]) if p else (-1,"") for p in places]
    if len(ps)>=MIN:
        a,b=[],[]
        place=0
        for row in ps:
            a.append((place,row[0] if row else ""))
            place+=len(row)
            b.append((place-1,row[-1] if row else ""))
        yield "¶","start",a
        yield "¶","end",b


def sum_lists(ps):
    return [w for row in ps for w in row]


def letters(words):
    for mode,func in zip(FIELDS,(lambda w:w[:1],lambda w:w[-1:],
                      lambda w:w.removeprefix("ال")[:1],lambda w:w[1:2])):
        yield mode,"".join(func(w) or "-" for _,w in words)


def scan(src,targets):
    index,back=catalog(targets)
    counts=Counter()
    out=[]
    for pin,ps in src:
        for marker,side,words in series(ps):
            for mode,s in letters(words):
                counts["streams"]+=1
                counts["starts"]+=len(s)-MIN+1
                for k in range(len(s)-MIN+1):
                    first=s[k:k+MIN]
                    loc=index.get(first)
                    best=0
                    candidate=None
                    while loc is not None:
                        t,r,c=loc
                        target,paras=targets[t]
                        row=paras[r]
                        length=0
                        for j in range(c,len(row)):
                            w=row[j]
                            if not s.startswith(w,k+length):break
                            length+=len(w)
                            if length>=MIN and length>best and j>=c+2 and len(set(s[k:k+length]))>=7:
                                best=length
                                candidate=dict(id=pin,marker=marker,side=side,mode=mode,
                                    occurrence=k+1,positions=[a+1 for a,_ in words[k:k+length]],
                                    length=length,reference=[target,r+1,c+1],
                                    phrase=" ".join(row[c:j+1]))
                        loc=back.get(loc)
                    if candidate:out.append(candidate)
    return dict(counts=counts,hits=out)


def check():
    phrase="ان في هذا الكتاب سرا عظيما"
    text=[w for c in phrase.replace(" ","") for w in ("يا",c+"ان")]
    r=scan([("plant",[text])],[("ref",[phrase.split()])])
    assert any(x["phrase"]==phrase and x["mode"]=="first" and x["side"]=="after" for x in r["hits"])


if __name__=="__main__":
    check()
    source=list(texts(Path(sys.argv[1]),"development"))
    out=scan(source,source)
    print(out["counts"],len(out["hits"]))
    out["records"]=len(source)
    buf=json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n"
    dest=Path(__file__).with_name("development.json")
    if "--create" in sys.argv:
        with dest.open("x",encoding="utf-8") as f:f.write(buf)
    else:assert dest.read_text()==buf
