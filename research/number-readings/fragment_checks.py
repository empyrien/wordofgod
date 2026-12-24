"""Cross-edition, continuous-reading and ordinary-language checks for five leads."""
from collections import Counter,defaultdict
from itertools import permutations,accumulate
from pathlib import Path
import sys
from sections import h,save,load,listnums,string,HERE,apply,rawbook,corpus,train,score,lex,edges
from editions import targets,folded
from audit_literal import total
from whole import direct
from fragment_cards import cases

# 191 and 488 added after rereading all uncertain samples, separate from the first three.
KEYS=("42","191","488","559","655")


def instructions(x,ends,w):
    i=int(x["start"])-1
    v=[total(y) for y in w[i:i+64]]
    assert tuple(v[:int(x["n"])])==listnums(x["steps"])
    yield "inventory",v
    if x["id"]=="42":
        assert w[i:i+8]==list("هوزحطيكل")
        yield "printed_letters",v
        yield "printed_cluster",[v[0],v[1]+v[2],*v[3:]]
    if x["id"]=="559":
        j=ends[7]
        assert i==j
        assert all(len(t)==1 for u in (j,ends[8])for t in w[u:u+19])
        yield "bands",[total(t) for u in (j,ends[8])for t in w[u:u+19]]
        yield "connected",[total(t)for u in (7,8)for t in w[ends[u]+19:ends[u+1]]]
    if x["id"]=="191":
        assert w[i:i+8]=="و احباي او و اما از احباي او".split()
        yield "reference_source",v
    if x["id"]=="488":
        assert w[i:i+10]=="و زاء و واو و هاء و دال و جيم".split()
        yield "unexpanded",[total(t.rstrip("ء"))for t in w[i:i+10]]+v[10:]
    if x["id"]=="655":
        assert w[i-1:i+12]=="طاء و حاء و زاء و واو و هاء و دال و جيم".split()
        yield "unexpanded",[total(t.rstrip("ء"))for t in w[i:i+12]]+v[12:]
        yield "named_with_and",[total(t[0])for t in w[i:i+12]]
        yield "whole_list",[total(t[0])for t in w[i-1:i+12:2]]


def readings(src,data,rows):
    chosen=defaultdict(list)
    for a in rows:
        if a["id"]in KEYS:chosen[a["source"]].append(a)
    traces=[];flat=[]
    for k,_,ends,w,_ in rawbook(src):
        if k not in chosen:continue
        for a in chosen[k]:
            first=int(a["section"])
            for source,v in instructions(a,ends,w):
                for edition,book in data.items():
                    p=0
                    for j,seg in enumerate(("positions","following","thereafter")):
                        size=len(book[first+j])
                        i=p
                        idx,p,status=apply(v,i,size,"sum")
                        if source=="inventory" and edition=="inventory":assert idx==listnums(a[seg])
                        terms=[book[first+j][pos-1]for pos in idx]
                        traces.append(dict(id=a["id"],input=source,edition=edition,
                            section=first+j,size=size,begin=i+1,steps=string(v[i:i+len(idx)]),
                            consumed=p-i,next_number=v[p-1]if status=="past"else "",stop=status,
                            positions=string(idx),digest=h(string(terms))))
                    n=sum(len(book[t])for t in range(first,191))
                    path=direct(v[:38],n)
                    body=[word for sec in range(first,191)for word in book[sec]]
                    flat.append(dict(id=a["id"],input=source,edition=edition,section=first,length=len(path),
                        steps=string(v[:len(path)]),positions=string(path),digest=h(string(body[i-1]for i in path))))
    assert {r["id"]for r in flat}==set(KEYS)
    assert len(traces)==3*len(flat)
    # Independently check surface variants put in the masked review.
    for x in cases(src):
        if x["arm"]!="variant":continue
        sec=int(x["section"])
        r=next(t for t in traces if t["input"]==("inventory"if sec==14 else "unexpanded")
               and t["edition"]=="reference"and t["section"]==sec)
        assert r["digest"]==h(string(data["inventory"][sec][i-1]for i in listnums(x["positions"])))
    return sorted(traces,key=lambda q:int(q["id"])),sorted(flat,key=lambda q:int(q["id"]))


def overlaps(src,d,selected):
    patterns=defaultdict(list)
    for v in selected:
        key=v["id"]
        t=folded(d[int(v["section"])][j-1]for j in listnums(v["positions"]))
        for n in range(2,len(t)+1):
            for i in range(len(t)+1-n):
                patterns[" "+string(t[i:i+n])+" "].append((key,i+1,n))
    counts=Counter()
    docs=Counter()
    first={}
    vocab={int(t[0]):t[2]for t in (x.rstrip().split("\t")for x in (src/"forms-index.tsv").open())}
    with (src/"records.tsv").open()as f:
        for line in f:
            z=line.split();k=z[0];u=" "+string(vocab[int(x)]for x in z[6+int(z[4]):])+" "
            arm="target"if k=="BH00001"else "source"if k in ("BB00005","BH01964","BB00381","BH00331")else k[:2]
            for patt in patterns:
                j=u.find(patt)
                if j<0:continue
                docs[patt,arm]+=1
                if (patt,arm)not in first:first[patt,arm]=(k,u[:j+1].count(" "))
                while j>=0:
                    counts[patt,arm]+=1
                    j=u.find(patt,j+1)
    for pat,spans in patterns.items():
        for key,i,n in spans:
            for arm in ("target","source","BB","BH","AB"):
                total=counts[pat,arm];doc=docs[pat,arm]
                a,b=first.get((pat,arm),("",""))
                yield dict(id=key,first=i,length=n,in_records=arm,occurrences=total,records=doc,example=a,word=b)


def allorders(src,selected):
    codes,values=lex(src)
    b=next(corpus(src,values,lambda k:k=="BH00001"))
    orders={};requests=set()
    for q in selected:
        j=int(q["section"]);name=q["id"]
        section=b.words[b.ends[j-1]:b.ends[j]]
        p=listnums(q["positions"])
        t=tuple(section[i-1]for i in p)
        v=listnums(q["steps"])
        orders[name,"steps"]=[tuple(section[i-1]for i in accumulate(x))for x in sorted(set(permutations(v)))]
        orders[name,"words"]=sorted(set(permutations(t)))
        orders[name,"real"]=[t]
        for arm in ("words","steps"):
            for a in orders[name,arm]:requests.update(edges(a))
    link=train(src,codes,values,requests)
    for name in KEYS:
        real=score(orders[name,"real"][0],link)
        for arm in ("steps","words"):
            vals=[score(u,link) for u in orders[name,arm]]
            yield dict(id=name,kind=arm,actual=real,as_high=sum(q>=real for q in vals),
                       ties=vals.count(real),orders=len(vals),maximum=max(vals))


def main(src,html,dst):
    rows=load(HERE/"sections/paths.csv")
    chosen=[x for x in rows if x["id"]in KEYS]
    data,_=targets(src,html)
    seq,flat=readings(src,data,rows)
    overlap=list(overlaps(src,data["inventory"],chosen))
    ranks=list(allorders(src,chosen))
    dst.mkdir()
    save(dst/"sections.csv",seq)
    save(dst/"continuous.csv",flat)
    save(dst/"overlap.csv",overlap)
    save(dst/"orders.csv",ranks)
    print("Orders",ranks)
    print("Strongest copied spans",[(i,max((r["length"]for r in overlap if r["id"]==i and r["records"]),default=0))for i in KEYS])


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
