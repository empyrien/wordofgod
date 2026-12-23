"""Recover contiguous neighboring alternatives and changes of possessives.

The second search never reads the names, calendar or alternative lexicon.
All coordinates are one-based in the spelling of the source panel.
"""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import argparse

from epithet import NOUN,build,candidates,inputs,loc,positions,read_at,txt,values

TESTED=sorted(i for i in NOUN if i+1 in NOUN)
SEEN=set("BB00011 BB00678 BB00404 BB00005 BB00004 BB00003 BB00007 BB00029".split())
GRID=tuple(product([1,-1],repeat=2))


def patterns(seq,centers=TESTED):
    for j in range(len(seq)-1):
        a,b=seq[j].name,seq[j+1].name
        i=min(abs(a),abs(b))
        if abs(abs(a)-abs(b))!=1 or i not in centers:
            continue
        f=1 if abs(b)>abs(a) else -1
        ix=j if f==1 else j+1
        def unit(k):
            q=ix+f*k
            return seq[q].name if 0<=q<len(seq) else None
        l,r=unit(-1)==i-1,unit(2)==i+2
        swapped=unit(-1)==i-2 and unit(-2)==i-1
        if not (l or r):
            continue
        pre=2 if (l and unit(-2)==i-2) or swapped else int(l)
        post=2 if r and unit(3)==i+3 else int(r)
        idx=sorted((ix-f*pre,ix+f*(1+post)))
        cell="".join("+" if unit(k)>0 else "-" for k in (0,1))
        yield (i,cell,f,int(l),int(r),int(not swapped and pre==post==2),
               int(swapped and post==2),seq[idx[0]:idx[1]+1])


def alternate_sultan(table):
    updated=table.copy()
    for s,tag in table.items():
        if tag!=13:
            continue
        t=s.replace("قدرة","سلطنة").replace("قدرت","سلطنت")
        assert t!=s and t not in table
        updated[t]=17
    return updated


def unjoin(x):
    # A written conjunction may also be part of the noun. A match cannot
    # arise from removing every letter of either partner.
    if x and x[0] in "وف":
        yield x[1:]
    yield x


def spell(x):
    return (x[:-1]+"ت" if x.endswith("ة") else x).replace("ؤ","ء").replace("ئ","ء")


def same(a,b):
    if len(b)<2:
        return False
    return any(spell(x)==spell(b) for x in unjoin(a))


def two(w,i):
    """Yield every eligible match beginning at i. The right stem has a possessive."""
    x=w[i]
    if i+1<len(w):
        y=w[i+1]
        if x.endswith("ك") and y.endswith("ي") and same(x[:-1],y[:-1]):
            yield "21",i+2,"possessive"
    for step in (1,2):
        if i+step>=len(w) or (step==2 and w[i+1]!="عند"):
            continue
        y=w[i+step]
        if step==2 and x.endswith("ك") and y.endswith("ي") and same(x[:-1],y[:-1]):
            yield "21",i+step+1,"possessive"
        if not y.endswith("ك"):
            continue
        if x.endswith("ي") and same(x[:-1],y[:-1]):
            yield "12",i+step+1,"possessive"
        elif same(x,y[:-1]):
            yield "12",i+step+1,"bare"


def chain(w,extra=False):
    """Maximal runs in one direction. Separately, preserve the printed refrain in BB00011."""
    begin={}
    previous=set()
    steps={}
    for i in range(len(w)):
        for mode,end,kind in two(w,i):
            assert (mode,i) not in begin
            begin[mode,i]=(end,kind)
    for mode,i in begin:
        end,kind=begin[mode,i]
        j=end
        if extra:
            for pad in (["ما","لي","وما"],["وما","لي"],["وما"]):
                if w[end:end+len(pad)]==pad and (mode,end+len(pad)) in begin:
                    j=end+len(pad)
                    break
        steps[mode,i]=j
        previous.add((mode,j))
    for mode,i in begin:
        if (mode,i) in previous:
            continue
        j=i
        group=[]
        while (mode,j) in begin:
            end,kind=begin[mode,j]
            group.append((j,end,kind))
            j=steps[mode,j]
        if len(group)>=6:
            yield i,j,mode,group


def links(runs):
    for a in runs:
        for b in runs:
            if a[2]!=b[2] and 0<=b[0]-a[1]<=16:
                yield a,b


def check():
    w="وذكري عند ذكرك وما بهائي عند بهائك وعظمتي عند عظمتك ورضاء عند رضائك".split()
    assert list(two(w,0))==[("12",3,"possessive")]
    assert list(two(w,4))==[("12",7,"possessive")]
    assert list(two(w,10))==[("12",13,"bare")]
    assert list(two("وعظمتك عظمتي".split(),0))==[("21",2,"possessive")]
    before=("عظمة عند عظمتك "*7+"بدل واجعل "+"وعزتك عزتي "*6).split()
    assert len(list(links(list(chain(before)))))==1
    for s,t in GRID:
        for v in (1,-1):
            row=[12,13,s*14,t*15,16,17][::v]
            seq=next(candidates(enumerate(row)))
            assert any(k==14 and f==v and l and r and full and not swap
                       for k,cell,f,l,r,full,swap,sub in patterns(seq))
    seq=next(candidates(enumerate([13,12,14,15,16,17])))
    assert any(k==14 and swap and not full for k,cell,f,l,r,full,swap,sub in patterns(seq))


def run(root,out):
    base=build()[0][0]
    tables=(base,alternate_sultan(base))
    rows=[]
    body=[]
    pairs=[]
    found=[]
    count=Counter()
    groups=set()
    for details,w,at in inputs(root):
        group,part,key,family=details
        k=group,part
        groups.add(k)
        if group in ("BB","BH"):
            for mode in ("consecutive","refrain"):
                runs=list(chain(w,mode=="refrain"))
                for start,end,rule,members in runs:
                    pairs.append([*details,mode,rule,len(members),loc(at,start),loc(at,end-1),
                                  sum(x[2]=="bare" for x in members),values(loc(at,x[0]) for x in members)])
                for a,b in links(runs):
                    change=w[a[1]:b[0]]
                    found.append([*details,mode,a[2],b[2],len(a[3]),len(b[3]),loc(at,a[0]),loc(at,b[0]),
                                  int("بدل" in change),int("واجعل" in change),values(change)])
        for setting,table in (("literal",tables[0]),("sultan",tables[1])):
            for seq in candidates((j,table.get(t)) for j,t in enumerate(w)):
                for i,cell,f,l,r,both,swap,part_seq in patterns(seq):
                    start=part_seq[0].positions[0]
                    end=part_seq[-1].positions[-1]
                    row=[*details,setting,i,cell,f,int(key in SEEN or family in SEEN),l,r,both,swap,
                         loc(at,start),loc(at,end),positions(at,part_seq),read_at(w,part_seq)]
                    rows.append(row)
                    if i==14 or cell!="++":
                        body.append(row+[values(w[max(0,start-3):end+4])])
                    flag="both" if l and r else "first" if l else "last"
                    count[k,setting,i,cell,f,flag]+=1
                    count[k,setting,i,cell,f,"six"]+=both
                    count[k,setting,i,cell,f,"swapped"]+=swap
    out.mkdir(parents=True,exist_ok=True)
    common="group part pin family "
    names=common+"setting slot cell direction seen left right six swap start end places terms"
    txt(rows,out,"grids.csv",names)
    txt(body,out,"near.csv",names+" context")
    txt(pairs,out,"possessives.csv",common+"mode direction length start end bare first_places")
    txt(found,out,"changeover.csv",common+"mode first second len1 len2 start1 start2 change make bridge")
    columns="both first last six swapped"
    txt([[*k,y,i,c,d,*[count[k,y,i,c,d,m] for m in columns.split()]]
         for k in sorted(groups) for y,i,c,d in product(("literal","sultan"),TESTED,("++","+-","-+","--"),(1,-1))],
        out,"grid-totals.csv","group part setting slot cell direction "+columns)
    print(len(rows),len(body),len(pairs),len(found))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    check()
    if args.work:
        run(args.work,args.out)
