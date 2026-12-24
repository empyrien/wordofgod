"""Retain physically motivated variants and the numerical example separately."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations
import sys
from scales import middle,root
from reverse import starts,string,load,save,rawbook,PAIRFILE,wanted,picks,apply,complete
from audit_literal import total,ABC
from audit_one import scan
from capacity import capacity,runs
from whole import direct


def variant(k,ends,w):
    yield "inventory",w
    def begin(n):return ends[n-2]
    def par(n):return w[begin(n):ends[n-1]]
    if k=="BB00005":
        i=begin(1426)+4
        assert w[i:i+8]==["اب","ج","و","ه","و","ز","ح","ط"]
        assert len(par(1426))==32
        for mode,r in (("page_clusters",["اب","ج","د","ه","وز",*ABC[7:]]),
                    ("separate_waw_zay",["اب",*ABC[2:]]),("single_letters",list(ABC))):
            assert "".join(r)==ABC
            yield mode,w[:i]+r+w[i+27:]
    if k=="BB00381":
        z=[par(a) for a in (8,9,10)]
        # The inventory presents separated letters followed by ordinary words.
        assert all(len(row)>19 and all(len(t)==1 for t in row[:19])for row in z)
        yield "bands",w[:begin(8)]+[t for row in z for t in row[:19]]
        yield "joined",w[:begin(8)]+[t for row in z for t in row[19:]]
    if k=="BB00677":
        nxt=begin(20)
        assert w[nxt+23:nxt+27]==["وه","م","لا","ي"]
        berlin=w[:nxt+23]+["و","ه","لا","ي"]+w[nxt+27:]
        yield "berlin_20",berlin
        assert len(par(27))==24
        yield "berlin_20_plus_ideal_27",berlin[:begin(27)]+list(ABC)+berlin[ends[26]:]
    if k=="BH00027":
        i=begin(117)+11
        assert w[i:i+10]==["و","الف","و","با","و","ش","و","ص","و","خا"]
        for mode,opening in (("separate",["و","ا","با"]),("together",["و","ابا"])):
            for code,ch in (("sad","ص"),("dad","ض")):
                yield mode+"_"+code,w[:i]+opening+["و","ش","و",ch,"و","خا"]+w[i+10:]


def main(src,dst):
    from continue_mass import bank
    size=len(bank(src)[0])
    samples=[]
    phrase=[]
    ex=(5,6,4,10)
    orders=[bytes(p)for p in permutations(ex)]
    patterns={lab:wanted(p,"sum")for lab,p in picks(load(PAIRFILE))}
    counts=Counter();texts=Counter();exact=Counter()
    for k,f,ends,words,vals in rawbook(src):
        for method,numbers in (("full",vals),("middle",map(middle,words)),("small",map(root,vals))):
            s=bytes(min(i,255)for i in numbers)
            for z in orders:
                n=0
                for i in starts(s,z):
                    if z==bytes(ex):exact[method,tuple(words[i:i+4])]+=1
                    n+=1
                counts[method,z]+=n
                texts[method,z]+=int(n>0)
        if k not in {"BB00005","BB00381","BB00677","BH00027"}:continue
        assert list(map(total,words))==vals
        for reading,w in variant(k,ends,words):
            for unit,v in (("full",list(map(total,w))),("length",list(map(len,w)))):
                s=bytes(min(x,255)for x in v)
                maximum=max(b for _,b,size in capacity(v,52))
                for arm in "ec":
                    perfect=nearly=0
                    for lab,pat in patterns.items():
                        if lab[-1]!=arm:continue
                        perfect+=sum(1 for _ in starts(s,pat))
                        nearly+=sum(1 for _ in scan(s,pat))
                    samples.append(dict(source=k,reading=reading,unit=unit,arm=arm,
                        positions=len(w),maximum=maximum,ones=runs(v),prefixes=perfect,one_away=nearly))
                if unit!="full"or k not in ("BB00005","BH00027"):continue
                start=(88811 if k=="BB00005"else 7458)-1
                a,i,_=apply(v,start,52,"sum")
                b,j,_=apply(v,i,63,"sum")
                c,_,_=apply(v,j,26,"sum")
                full=direct(v[start:start+38],size)
                phrase.append(dict(source=k,reading=reading,start=start+1,units=string(v[start:start+15]),
                   paragraph3=string(a),paragraph4=string(b),paragraph5=string(c),continuous=string(full)))
    rows=[dict(method=m,steps=string(z),example=int(z==bytes(ex)),starts=counts[m,z],
          records=texts[m,z],at_least=sum(counts[m,u]>=counts[m,z]for u in orders))
          for m in ("full","middle","small")for z in orders]
    dst.mkdir()
    save(dst/"variants.csv",samples)
    save(dst/"readings.csv",phrase)
    save(dst/"four-orders.csv",rows)
    print("Example",[r for r in rows if r["example"]])
    print("Distinct normalized word sequences",len(exact),"highest frequencies",sorted(exact.values(),reverse=True))
    print("All full prefixes",sum(r["prefixes"]for r in samples))


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
