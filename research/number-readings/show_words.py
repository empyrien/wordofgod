"""Print source words and positions from a private original-text cache.

python3 -B show_words.py "$D/raw" moses
python3 -B show_words.py "$D/raw" keep 3 5 11 15 25
python3 -B show_words.py "$D/raw" exercise B01
python3 -B show_words.py "$D/raw" section 42
python3 -B show_words.py "$D/raw" paragraph 1855
python3 -B show_words.py "$D/raw" band 55
"""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_left
from itertools import accumulate
import argparse
from reverse import HERE,load,string,listnums,coord,starts,apply,GROUPS
from prepare import inv
from witness import total
from paragraphs import readzip
from six import gallery,online
from editions import reference,forms


def deltas(p):
    if not p or any(i<=j for i,j in zip(p,(0,*p))):
        raise ValueError("Give strictly increasing word numbers beginning at 1 or later.")
    return tuple(i-j for i,j in zip(p,(0,*p)))


def texts(root,pins):
    result=defaultdict(dict)
    with (root/"forms.tsv").open(encoding="utf8")as f:
        for line in f:
            if line.partition("\t")[0]in pins:
                pin,j,*words=line.rstrip().split("\t")
                result[pin][int(j)]=words
    assert set(pins)==set(result)
    return result


def take(words,idx):
    if any(j<1 or j>len(words)for j in idx):raise ValueError("A position is outside the text.")
    return string(words[j-1]for j in idx)


def show(label,words,idx):
    print(label,len(words),"words")
    print("Positions",string(idx)or "none")
    print(take(words,idx)or "No words")


def find(root,section,p):
    steps=deltas(p)
    w=texts(root,{"BH00001"})["BH00001"][section+1]
    show("Aqdas §"+str(section),w,p)
    print("Steps",string(steps))
    pat=bytes(steps)
    prefix=Counter()
    exact=[]
    vals={}
    with (root/"forms-index.tsv").open(encoding="utf8")as src:
        for line in src:
            iid,v,_=line.rstrip().split("\t")
            vals[int(iid)]=min(255,max(0,int(v)))
    with (root/"records.tsv").open(encoding="utf8")as src:
        for line in src:
            if not line.startswith(("BB","BH")):continue
            a=line.split()
            pin,fam=a[:2]
            if fam==GROUPS["BH00001"]["main"]:continue
            n=int(a[4])
            ends=list(map(int,a[5:5+n]))
            buf=bytes(vals[int(t)]for t in a[6+n:])
            for j in range(1,len(pat)+1):
                pref=pat[:j]
                if pref not in buf:break
                prefix[j]+=sum(1 for _ in starts(buf,pref))
            for i in starts(buf,pat):
                para,word,_=coord(buf,ends,i,False)
                loc,_,reason=apply(buf,i,len(w),"sum")
                assert loc[:len(p)]==p
                exact.append((pin,para,word,i+1,reason,loc))
    print("Matching starts through successive steps",string(prefix[j]for j in range(1,len(pat)+1)))
    print("Full sequences",len(exact))
    print("Natural stops at this exact selection",sum(z==p and msg!="unvalued" for *_,msg,z in exact))
    for pin,para,word,start,reason,positions in exact:
        print(pin,"¶",para,"word",word,"record word",start,reason,string(positions))


def getrow(table,number):
    return next(r for r in table if int(r["id"])==number)


def route(root,kind,number,html=None):
    separate=False
    if kind=="section":
        r=getrow(load(HERE/"sections/paths.csv"),number)
        target="BH00001";part=int(r["section"])+1
    elif kind=="paragraph":
        r=getrow(readzip(HERE/"paragraphs/sites.csv.gz"),number)
        target=r["target"];part=int(r["paragraph"])
    elif kind in ("band","moses"):
        r=dict(gallery()[number],source="BB00381")
        target=r["target"];part=int(r["paragraph"])
        separate=True
    else:raise ValueError(kind)
    pin=r["source"];start=int(r["start"])
    books=texts(root,{pin,target})
    a=books[pin]
    ends=list(accumulate(map(len,a.values())))
    src=[x for paragraph in a.values()for x in paragraph]
    if separate:
        src=src[:ends[6]]+[t for j in (8,9,10)for t in a[j][:19]]
        assert all(len(inv.normalize(t))==1 for t in src[314:])
        first=8+(start-315)//19
        within=1+(start-315)%19
        print("Separate letters only, counting each band once")
    else:
        first=bisect_left(ends,start)+1
        within=start-(ends[first-2]if first>1 else 0)
    print("Source",pin,"¶",first,"word",within)
    directions=src[start-1:]
    v=[total(inv.normalize(t))for t in directions]
    dest=books[target]
    print("Inventory",target,"¶",part)
    p,c,reason=apply(v,0,len(dest[part]),"sum")
    assert p==listnums(r["positions"])
    print("Used",string(directions[:len(p)]))
    print("Steps",string(v[:len(p)]))
    print("End",reason,"next step",v[len(p)] if len(v)>len(p)else "unavailable")
    show("Selected",dest[part],p)
    if kind=="moses":
        print("First six only, selected for discussion after viewing")
        print(take(dest[part],p[:6]))
        for x,j in enumerate(p[:6]):
            print("Letter",directions[x],"step",v[x],"skipped",v[x]-1,"word",j,
                  string(dest[part][j-3:j-1]),"["+dest[part][j-1]+"]",string(dest[part][j:j+2]))
        print("Next six",take(dest[part],p[6:12]))
    if part+1 in dest:
        following,_,_=apply(v,c,len(dest[part+1]),"sum")
        assert following==listnums(r.get("following",r.get("next_positions","")))
        show("Following paragraph",dest[part+1],following)
    else:print("Last paragraph")
    continuous=[x for j,body in dest.items()if j>=part for x in body]
    full,_,_=apply(v,0,len(continuous),"sum")
    print("Next six without a reset",take(continuous,full[len(p):len(p)+6])or "none")
    if html:
        if target=="BH00001":
            raw,ids=reference(html)
            seq=forms(raw[part-1]);anchor=ids[part-1]
        elif target in ("BH00031","BH00431","BH00746"):
            a=next(t["anchor"]for t in load(HERE/"nearby/editions.csv")if t["target"]==target and t["edition"]=="reference")
            assert part=={"BH00031":16,"BH00431":9,"BH00746":13}[target]
            anchor,seq=next((i,z)for i,z in online(html.parent,target)if i==a)
        else:raise ValueError("Supply --reference only for one of the published comparisons.")
        pos,_,_=apply(v,0,len(seq),"sum")
        show("Reference "+anchor,seq,pos)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    commands=parser.add_subparsers(dest="kind",required=True)
    cmd=commands.add_parser("keep")
    cmd.add_argument("section",type=int,choices=range(1,191),metavar="SECTION")
    cmd.add_argument("words",type=int,nargs="+")
    cmd=commands.add_parser("exercise")
    cmd.add_argument("exercise",help="B01 or all")
    cmd.add_argument("--control",action="store_true")
    for k in ("moses","band","section","paragraph"):
        cmd=commands.add_parser(k)
        if k!="moses":cmd.add_argument("site",type=int)
        cmd.add_argument("--reference",type=Path)
    args=parser.parse_args()
    if args.kind=="keep":find(args.root,args.section,tuple(args.words))
    elif args.kind=="exercise":
        print("Constructed exercise or matched control. These are not quotations.")
        w=texts(args.root,{"BH00001"})["BH00001"][4]
        rows=[r for r in load(HERE/"aqdas-review/fifty-pairs.csv")if
              (r["arm"]=="comparison")==args.control and args.exercise.lower()in ("all",r["id"].lower())]
        if not rows:parser.error("Exercise ID absent from frozen fifty")
        for a in rows:
            p=listnums(a["positions"])
            show(a["id"]+" "+a["arm"],w,p)
            print("Steps",string(deltas(p)))
    else:
        route(args.root,args.kind,55 if args.kind=="moses"else args.site,args.reference)


if __name__=="__main__":main()
