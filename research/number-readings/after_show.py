"""Reconstruct the words without placing the full text in the repository.

Run from research/number-readings. Give the prepared folder and the pinned
XHTML volume, then one of:
  site 2341                 Every step from that occurrence, to the end
  path 12 1                 One path and its sources (lengths 12, 15, 18)
  find 40 50 70 1 30 1      Starts with this sequence following the first six
  next                      The available next letters at word 97
  context 60 97             Printed words around these positions
Add --pi for the inventory target and --paragraph to stop at the paragraph.
"""
from pathlib import Path
from collections import defaultdict
from argparse import ArgumentParser
from after import (HERE, targets, h, readzip, load, P, phrase, inv, string,
                   listnums, ab, land, SEARCH, FOCUS)
from after_review import get


def context(w,p,r=3):
    return string((f"[{w[j-1]}]" if j==p else w[j-1]) for j in range(max(1,p-r),min(len(w),p+r)+1))


def source(root,t):
    p=int(t["paragraph"])
    with (root/"forms.tsv").open(encoding="utf8")as f:
        words=next(s.rstrip().split("\t")[2:]for s in f if s.startswith(t['source']+"\t"+str(p)+"\t"))
    i=int(t["word"])
    print(t["id"],t["source"],"¶",p,"word",i,"letter",t["letter"],context(words,i,5))
    print(f'https://portlandiator.github.io/PI_browser/?id={t["source"]}&paragraph={p}&lang=original')


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("raw",type=Path)
    parser.add_argument("volume",type=Path)
    parser.add_argument("mode",choices=("site","path","find","next","context"))
    parser.add_argument("ids",type=int,nargs="*")
    parser.add_argument("--pi",action="store_true")
    parser.add_argument("--paragraph",action="store_true")
    opt=parser.parse_args()
    book=targets(opt.raw,opt.volume)["pi" if opt.pi else "lib"]
    if opt.paragraph:book=book[:318 if opt.pi else 802]
    print("First six",string(P),phrase(book,P))
    hits=readzip(HERE/"after/sites.csv.gz")
    if opt.mode=="site":
        num,=opt.ids
        assert 1<=num<=len(hits)
        t=hits[num-1]
        assert int(t["id"])==num
        source(opt.raw,t)
        print("By letter",t["anchor"],t["next12"])
        steps=SEARCH+listnums(t["steps"])
        p=P+listnums(t["positions"])
        assert p==P+land(steps[6:])
        shown=[]
        for i,(v,j) in enumerate(zip(steps,p),1):
            if j>len(book):
                print("Past boundary",i,v,j)
                break
            print(i,"+"+str(v),j,book[j-1],context(book,j))
            shown.append(j)
        else:print(t["stop"],t["unused"])
        print("Reading",phrase(book,shown))
    elif opt.mode=="path":
        length,num=opt.ids
        paths,key,packets=get(length)
        assert 1<=num<=len(paths)
        t=paths[num-1]
        print("Steps",t["steps"])
        ids=listnums(t["sites" if length==15 else "source_ids"])
        print("Source IDs",len(ids),string(ids))
        for k in ("actual","rival","mix"):
            p=P+listnums(t[k])
            print(k,string(p))
            if max(p)>len(book):print("Beyond boundary");continue
            print(phrase(book,p))
    elif opt.mode=="find":
        dx=tuple(opt.ids)
        for t in hits:
            if listnums(t["steps"])[:len(dx)]==dx:
                print(t["id"],t["source"],t["paragraph"],t["word"],t["letter"],t["next12"])
    elif opt.mode=="next":
        codes=defaultdict(list)
        for t in hits:
            if t["source"]!=FOCUS:codes[listnums(t["steps"])[0]].append(t)
        for step,rows in sorted(codes.items()):
            p=97+step
            print(step,p,book[p-1] if p<=len(book) else "outside",len(rows),sum(t["source"].startswith("BB")for t in rows))
    else:
        for p in opt.ids:
            assert 1<=p<=len(book)
            print(p,context(book,p,6))


if __name__=="__main__":main()
