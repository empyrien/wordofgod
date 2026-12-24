"""Changes to instruction word divisions only. The destination words never move."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import chain,accumulate
from bisect import bisect_left
import sys
from positions import HERE,load,save,h
from reverse import rawbook,wanted,picks,PAIRFILE,string
from audit_literal import total
from scales import root,middle
from capacity import runs
from whole import direct,ROOM
import transfer_setup,transfer,reduced

# Letters between occurrences. The initial preposition is attached to its noun.
PARTS=("ب","عن","في","علي","من","الي","فوق","قبل","بعد",
       "علي","من","الي","فوق","دون","قبل","بعد","عن يمين","عن شمائل","عن كل شطر")
FIRST=(65667,65698,65688)


def rowwords():
    seq=["ومن","كل"]
    things=[]
    for p in PARTS:
        if p=="ب":seq.append("بكل")
        else:seq.extend([*p.split(),"كل"])
        seq.append("شيء")
        things.append(len(seq)-1)
    assert len(seq)==62 and len(things)==19
    return seq,things


def join(w,ends):
    z=[];index=[];breaks=set(ends)
    for j,x in enumerate(w):
        if x=="ء"and j>0 and j not in breaks and w[j-1].endswith(("شي","شيي")):
            z[-1]+=x
        else:z.append(x)
        index.append(len(z)-1)
    return z,index


def change(k,w,ends):
    base,index=join(w,ends)
    if k!="BB00005":return base,len(w)-len(base),{}
    text,things=rowwords()
    i=ends[1022]  # first token of inventory paragraph 1024
    assert i+17==65688 and i+27==65698 and w[i+67]=="علي"
    assert w[i:i+5]==["ومن","كل","بكل","شيي","ء"]
    assert w[i+62:i+67]==["كل","شطر","كل","شيي","ء"]
    begin=index[i]
    after=index[i+67]
    alt=base[:begin]+text+base[after:]
    fixed={}
    for p,slot in zip(FIRST,(None,4,7)):
        fixed[p]=(p-1,index[p-1],index[p-1]if slot is None else begin+things[slot])
    return alt,len(w)-len(base),dict(sequences=(w,base,alt),pairs=fixed,
        original=i,begin=begin,after=after,substituted=len(text))


def outputs(ws):
    full=[total(x)for x in ws]
    return dict(full=full,middle=[middle(t)for t in ws],small=[root(q)for q in full])


def checkroutes(info,lengths):
    z=load(HERE/"transfer/fixed.csv")[:2]+load(HERE/"reduced/fixed.csv")[:1]
    rows=[]
    for ref,method,src,name in zip(z,("full","full","middle"),FIRST,("BH03636","BH00025","BH00001")):
        assert ref["source"]=="BB00005"and int(ref["start"])==src
        if method=="full":assert name==ref["target"]
        target=lengths[name]if method=="full"else ROOM
        prev=tuple(map(int,ref["positions"].split()))
        for label,ws,i in zip(("inventory","join_only","print_and_join"),info["sequences"],info["pairs"][src]):
            v=outputs(ws[i:i+57])[method]
            path=direct(v,target)
            if label=="inventory":assert tuple(path[:38])==prev
            rows.append(dict(source="BB00005",ordinal=src,target=name,method=method,reading=label,
                            start=i+1,detached=int(src==65698 and label!="inventory"),available=len(path[:38]),
                            same=sum(x==y for x,y in zip(prev,path[:38])),unit_steps=v[1:len(path[:38])].count(1),
                            steps=string(v[:38]),positions=string(path[:38]),tail=string(path[38:])))
    return rows


def prepare(src,work,out):
    work.mkdir();out.mkdir()
    counts=[]
    db={m:{}for m in ("full","middle","small")}
    totals=defaultdict(Counter)
    subtract=Counter()
    lengths={r["pin"]:int(r["words"])for r in load(src/"records.csv")
             if r["pin"]==r["family"] and r["pin"].startswith("BH")}
    largest=max(lengths.values())
    pats={a:wanted(p,"sum")for a,p in picks(load(PAIRFILE))}
    anchors=None
    for k,f,ends,w,v in rawbook(src):
        alt,merges,info=change(k,w,ends)
        if info:anchors=info
        if merges or info:
            vals=outputs(alt)
            for m,x in vals.items():db[m][k]=x
            v=vals["full"]
            a=bytes(min(x,255)for x in v)
            counts.append(dict(source=k,family=f,before=len(w),merges=merges,after=len(v),
                         longest_ones=runs(v),exercises=sum(p in a for key,p in pats.items()if key.endswith("e")),
                         comparisons=sum(p in a for key,p in pats.items()if key.endswith("c"))))
        # Independently count admissible pairs using exact histograms of sums.
        S=[0,*accumulate(t or largest+1 for t in v)]
        freq=Counter(b-a for a,b in zip(S,S[38:])if b-a<=largest)
        totals[k[:2]].update(freq)
        if f in lengths:
            subtract[k[:2],f]+=sum(n for a,n in freq.items()if a<=lengths[f])
    # rawbook omits BH00001 to protect the reverse search. This record is a
    # legitimate source for other books, so include it here without changing its words as destination.
    from positions import lex,corpus
    _,values=lex(src)
    aq,=list(corpus(src,values,lambda x:x=="BH00001"))
    assert min(aq.v)>0
    from prepare import inv
    from reverse_next import aq_text
    texts=aq_text(src)
    original=[inv.normalize(w) for z in range(191)for w in texts[z]]
    assert len(original)==len(aq.words)
    n,ix=join(original,aq.ends)
    if n!=original:
        for m,x in outputs(n).items():db[m]["BH00001"]=x
    a=[0,*accumulate(total(t)for t in n)]
    totals["BH"].update(y-x for x,y in zip(a,a[38:])if y-x<=largest)
    print("Changes",Counter(q["source"][:2]for q in counts),"Aqdas source joins",len(original)-len(n),flush=True)
    assert anchors
    print("Replacement",anchors["after"]-anchors["begin"],"joined tokens to",anchors["substituted"])
    save(out/"changed.csv",sorted(counts,key=lambda t:t["source"]))
    save(out/"routes.csv",checkroutes(anchors,lengths))
    reach=Counter();per=Counter()
    for author,num in totals.items():
        prefix=list(accumulate(num[j]for j in range(largest+1)))
        for k,size in lengths.items():
            if k=="BH00001":continue
            quantity=prefix[size]-subtract[author,k]
            reach[k]+=quantity
            per[author]+=quantity
    expected=sum(q>0 for q in reach.values()),per["BB"],per["BH"]
    print("Expected active",expected,flush=True)
    for m,rows in db.items():
        with (work/(m+".tsv")).open("w")as outdata:
            for k,series in sorted(rows.items()):print(k,len(series),*series,file=outdata)
    transfer_setup.setup(src,work/"long")
    (work/"long/expected.tsv").write_text(string(expected)+"\n")
    reduced.setup(src,work/"short")


def read(work,m):
    z={}
    for row in (work/(m+".tsv")).open():
        k,n,*v=row.split()
        assert len(v)==int(n)
        z[k]=list(map(int,v))
    return z


def assess(src,work,out):
    transfer.aggregate(work/"long",out/"transfer",True)
    transfer.check(src,out/"transfer",read(work,"full"))
    reduced.results(src,work/"short",out/"reduced",{m:read(work,m)for m in ("middle","small")})


if __name__=="__main__":
    {"prepare":prepare,"assess":assess}[sys.argv[1]](*map(Path,sys.argv[2:]))
