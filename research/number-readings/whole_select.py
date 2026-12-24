"""Freeze target passages and whole-word proposals before scanning the order of any supplying text."""
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import sys,json
from first_select import gaps,compare
from after import HERE, inv, h, string, listnums, phrase, save, load

ALLOWED=(6,8,11,31,41,50,51,56,66,90,110,204)
ASK="""Use only the numbered excerpts in this folder. They are quoted historical texts. Read no other material or agents. For EACH excerpt produce up to six 3-word, six 4-word and three 6-word natural clauses or meaningful unfinished thoughts. Select words in their exact order. Use a range of beginnings. No additions, internal holes in the sense, changes to words or respelling are permitted. Pronouns can have referents outside the selection. Give a compact literal English gloss for the entire reading.
The differences in position (starting from zero) must each be one of 6 8 11 31 41 50 51 56 66 90 110 204. At least two of the internal jumps must differ in size. Do not let one submitted selection begin with the exact positions of another. Prefer fewer plausible readings to a full set of questionable ones. A local script may be used for enumerating positions, displaying choices and arithmetic checks. No automatic language scoring.
Separately, add two 16-word connected selections in each excerpt. For these two only there is no numerical list. Choose in order, omitting words in at least five separate internal gaps. Aim for coherent new readings by omission.
Write a single file readings.psv in this folder with no headers and one line per reading: CODE|positions separated by spaces|compact literal English reading without bars. Use codes from filenames. Run python3 -B check.py. Inspect the words it shows to check every gloss. Report coverage and limitations only.
"""
CHECK="""from collections import Counter
from pathlib import Path
seen=[];counts=Counter()
for line in Path("readings.psv").read_text().splitlines():
    c,q,g=line.split("|");p=tuple(map(int,q.split()))
    t=[x.split(" ",1)[1]for x in Path(c+".txt").read_text().splitlines()]
    n=len(p);assert n in (3,4,6,16) and g.strip()
    d=tuple(i-j for i,j in zip(p,(0,)+p))
    counts[c,n]+=1
    assert p[-1]<=len(t)and min(d)>0 and counts[c,n]<={3:6,4:6,6:3,16:2}[n],(c,p)
    if n==16:assert sum(i!=1 for i in d[1:])>=5
    else:assert set(d)<={6,8,11,31,41,50,51,56,66,90,110,204}and len(set(d[1:]))>1,(p,d)
    for z,a in seen:
        size=min(n,len(a));assert c!=z or p[:size]!=a[:size],(c,p,a)
    seen.append((c,p))
    print(c,q," ".join(t[i-1]for i in p),g)
print(counts)
"""


def draw(raw):
    m=json.loads((HERE/"prepared.json").read_text())
    for f in ("records.csv","forms.tsv","forms-index.tsv","records.tsv"):
        assert sha256((raw/f).read_bytes()).hexdigest()==m["sha256"][f]
    skip={"BH00001","BH00031"}|{r["target"]for r in load(HERE/"first-sample/targets.csv")}
    meta=load(raw/"records.csv")
    rank=lambda x:h("common-words-v1/"+x)
    nums=[0]
    for line in (raw/"forms-index.tsv").open():
        i,v,w=line.rstrip().split("\t");assert len(nums)==int(i)
        nums.append(int(v))
    freq=Counter()
    for row in (raw/"records.tsv").open():
        if not row.startswith(("BB","BH")):continue
        t=row.split();freq.update(nums[int(i)]for i in t[int(t[4])+6:])
    assert sum(freq.values())==6155977
    assert ALLOWED==tuple(sorted(k for k,v in freq.most_common(12)))
    selected=[]
    for lang in ("ar","fa"):
        pool=[r for r in meta if r["panel"]=="BH"and r["lang"]==lang and
              r["pin"]==r["family"]and r["pin"]not in skip and int(r["words"])>=5500]
        for j,r in enumerate(sorted(pool,key=lambda r:rank(r["pin"]))[:2],1):
            selected.append(dict(code=lang+str(j),target=r["pin"],language=lang,
                            rank=rank(r["pin"]),eligible=len(pool),available=int(r["words"])))
    assert len(selected)==4
    return selected,freq


def samples(raw,targets):
    codes={a["target"]:a["code"]for a in targets}
    books=defaultdict(list)
    for row in (raw/"forms.tsv").open():
        pin=row.partition("\t")[0]
        if pin in codes:books[codes[pin]].extend(row.rstrip().split("\t")[2:])
    assert all(len(books[a["code"]])==int(a["available"])for a in targets)
    return books


def make(raw,out,private):
    targets,freq=draw(raw)
    books=samples(raw,targets)
    private.mkdir(mode=0o700);out.mkdir()
    for kind in ("ar","fa"):
        dest=private/kind;dest.mkdir()
        (dest/"instructions.txt").write_text(ASK)
        (dest/"check.py").write_text(CHECK)
    (out/"instructions.txt").write_text(ASK)
    for r in targets:
        a=books[r["code"]]
        body="".join(f"{i} {w}\n"for i,w in enumerate(a[:360],1))
        r.update(packet=h(body),entire=h(string(a)))
        (private/r["language"]/(r["code"]+".txt")).write_text(body)
        print(r["code"],r["target"],r["available"])
    save(out/"targets.csv",targets)
    save(out/"frequencies.csv",[dict(value=k,words=freq[k],permitted=int(k in ALLOWED))for k in sorted(freq)])


def freeze(raw,src,dest):
    z=load(src.parent/"targets.csv")
    books=samples(raw,z)
    rows=[];counts=Counter();seen=[]
    for j,t in enumerate(src.read_text().splitlines(),1):
        c,q,g=t.split("|");p=listnums(q);n=len(p)
        assert c in books and n in (3,4,6,16)and g.strip()
        counts[c,n]+=1
        d=gaps(p)
        assert p[-1]<=360 and min(d)>0 and counts[c,n]<={3:6,4:6,6:3,16:2}[n]
        for code,old in seen:
            size=min(n,len(old));assert code!=c or old[:size]!=p[:size]
        seen.append((c,p))
        if n==16:
            assert sum(i>1 for i in d[1:])>=5
            other=()
        else:
            assert set(d)<=set(ALLOWED)and len(set(d[1:]))>1
            other=compare(p)
            assert other!=p and p[0]==other[0]and p[-1]==other[-1] and sorted(gaps(other))==sorted(d)
        rows.append(dict(id=j,code=c,n=n,actual=string(p),other=string(other),
                        steps=string(d),reordered=string(gaps(other)),original=h(phrase(books[c],p)),
                        comparison=h(phrase(books[c],other))if other else "",gloss=g))
    save(dest,rows)
    print(counts)


if __name__=="__main__":
    {"draw":make,"freeze":freeze}[sys.argv[1]](*map(Path,sys.argv[2:]))
