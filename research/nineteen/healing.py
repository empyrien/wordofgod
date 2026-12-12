"""Count full structural units, not selected lines, in the 2 normalized texts."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import sys,xml.etree.ElementTree as ET
from prayers import normalize,save,records,paragraphs,abjad


def official(path):
    collection=ET.parse(path).find(".//{*}body")[0][0]
    section,=[s for s in collection if s.find(".//{*}a[@id='281762148']") is not None]
    ps=section.findall(".//{*}p")
    return ([p.find("{*}a[@class='sf']").get("id") for p in ps],
            [normalize("".join(p.itertext())) for p in ps])


def count(ps):
    assert ps[0].startswith("هو الشافي ") and ps[1].startswith("بك يا علي ")
    first=next(i for i,s in enumerate(ps) if s.startswith("يا قاتل "))
    end=next(i for i,s in enumerate(ps) if s.startswith("سبحانك اللهم "))
    grams=[s.split() for s in ps]
    full=grams[1:first]
    refrain="انت الكافي و انت الشافي و انت الباقي يا باقي".split()
    assert all(t[-10:]==refrain for t in full)
    groups={"intro":grams[:1],"full_invocations":full,"coda":grams[first:end],
            "before_supplication":grams[:end],"supplication_and_end":grams[end:],"whole":grams}
    result={}
    for name,group in groups.items():
        w=sum(group,[])
        result[name]=dict(tokens=len(w),split_refrain=len(w)+w.count("وانت"),
                          joined=len(w)-w.count("و"),waws=w.count("و"))
    return dict(parts=result,widths=[len(t) for t in grams],full=first-1,
                words_with_muqtadir=sorted(set(w for t in grams for w in t if "قتدر" in w)))


def audit(folder,edition):
    anchors,ps=official(edition)
    all_numbers=Counter()
    matched=[]
    for pin,_,raw in records(folder):
        if pin=="BH00870":
            pi=[normalize(p) for p in paragraphs(raw)]
        for i,p in enumerate(paragraphs(raw),1):
            w=normalize(p).split()
            for j,token in enumerate(w[:-1]):
                if token in ("عدد","بعدد") and abjad(w[j+1]) in (744,775):
                    matched.append([pin,i,j+1,token,w[j+1]])
                if pin.startswith("BB") and j>0 and w[j-1:j+1]==["علي","عدد"]:
                    all_numbers[w[j+1]]+=1
    a,b=count(ps),count(pi)
    names=["مقتدر","المقتدر"]
    assert a==b and [a["parts"][s]["tokens"] for s in ("full_invocations","before_supplication")]==list(map(abjad,names))
    assert len(pi)==len(ps)
    delta=[dict(p=i,pi=x,brl=y) for i,(r,t) in enumerate(zip(pi,ps),1)
           for x,y in zip(r.split(),t.split()) if x!=y]
    return dict(official_sha256=sha256(edition.read_bytes()).hexdigest(),
                official_anchors=anchors,normalized_sha256=sha256("\n".join(ps).encode()).hexdigest(),
                official=a,pi=b,differences=delta,
                values={k:[abjad(c) for c in k] for k in names},after_number=matched,
                bab_ala_adad={w:[n,abjad(w)] for w,n in all_numbers.items()})


if __name__=="__main__":
    out=audit(Path(sys.argv[1]),Path(sys.argv[2]))
    print(out["official"],out["after_number"],len(out["differences"]))
    save("healing.json",out)
