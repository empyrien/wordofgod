"""Trace the noticed steps back to ordinary words or consecutive written letters."""
from bisect import bisect_right
from collections import Counter,defaultdict
from itertools import accumulate,takewhile
from pathlib import Path
import sys
from prepare import inv,ab,GROUPS
from reverse import coord,apply,starts,string,save
from witness import variant,total
from clause_cards import pools,h,P,getwords
from paragraphs import savezip
from six import online

FOCUS="BH00031"
ALPHABET="بسماللهالاقدسالاعلي"
STEPS=tuple(ab[c] for c in ALPHABET)[4:16]
assert tuple(accumulate(STEPS[:6]))==P
assert len(ALPHABET)==19


def corpus(root):
    with (root/"forms.tsv").open(encoding="utf8")as fp:
        pin=None;w=[];ends=[]
        for line in fp:
            if not line.startswith(("BB","BH")):continue
            key,para,*words=line.rstrip().split("\t")
            if key!=pin:
                if pin:yield pin,GROUPS[pin]["main"],w,ends
                pin=key;w=[];ends=[]
            assert int(para)==len(ends)+1
            w.extend(inv.normalize(t)for t in words)
            ends.append(len(w))
        if pin:yield pin,GROUPS[pin]["main"],w,ends


def diff(p):
    return tuple(y-x for x,y in zip((0,*p),p))


def main(root,out):
    out.mkdir()
    first=tuple(inv.normalize(x)for x in getwords(root))
    selected=[first[j-1]for j in P]
    orders=[bytes(diff(p))for p in pools()[0]]
    patterns={s[:j]for s in orders for j in range(1,7)}
    literal=bytes(STEPS[:6])
    assert literal in orders and len(orders)==60
    checks=[(i,j,tuple(selected[i:i+j]))for j in range(2,7)for i in range(7-j)]
    tokens=Counter();n=Counter();occ=[];bands=[];before=[]
    families=defaultdict(set);counts=Counter()
    for k,f,w,ends in corpus(root):
        without=f!=FOCUS
        flat=" "+" ".join(w)+" "
        for i,j,z in checks:
            # Space on both sides prevents partial-word matches.
            key=" "+" ".join(z)+" "
            hits=list(starts(flat,key))
            if hits:
                for group in (("all","other")if without else ("all",)):
                    q=(group,i,j)
                    counts[q]+=len(hits)
                    families[q].add(f)
        if not without:continue
        v=[total(t)for t in w]
        if k=="BB00381":
            for name,x in variant(k,ends,w):
                i=318 if name!="joined"else 314
                values=[total(q)for q in x]
                p,c,why=apply(values,i,318,"sum")
                bands.append(dict(edition=name,first_index=i+1,unit_at_start=x[i],first_twelve=string(values[i:i+12]),
                            first_covered=sum(1 for _ in takewhile(lambda t:t[0]==t[1],zip(values[i:],STEPS))),
                            positions=string(p),end=why,next_unit=c+1,unused=string(values[c:c+12])))
        char="".join(w)
        stop=list(accumulate(map(len,w)))
        for unit,values in [("word",v),("letter",[ab.get(t,0)for t in char])]:
            flat=bytes(min(max(0,x),255)for x in values)
            tokens[unit]+=len(flat);tokens[unit,"texts"]+=1
            for pat in patterns:
                i=flat.find(pat)
                if i<0:continue
                # All occurrences including overlaps.
                ct=flat.count(pat)if len(pat)==1 else sum(1 for _ in starts(flat,pat))
                n[unit,pat]+=ct
                if len(pat)==6:families[unit,pat].add(f)
            for j in starts(flat,literal):
                if unit=="letter":
                    wi=bisect_right(stop,j)
                    li=j-(stop[wi-1]if wi else 0)
                else:wi=j;li=0
                para,word,_=coord(w,ends,wi,False)
                invoc=unit=="letter"and j>=4 and char[j-4:j+15]==ALPHABET
                name=unit=="letter"and w[wi]=="الله"and li==1
                nxt=values[j+6:j+12]
                matched=tuple(values[j:j+12])==STEPS
                q=j+6
                end=("exhausted"if q==len(values)else "unvalued"if values[q]<=0 else
                     "past"if values[q]+97>318 else "continues")
                occ.append(dict(unit=unit,source=k,family=f,in_earlier=int(f!="BH00001"),
                     start=j+1,paragraph=para,word=word,letter=li+1 if unit=="letter"else "",
                     at_word_start=int(not li),from_allah=int(name),full_invocation=int(invoc),
                     multi=int(all(len(t)>1 for t in w[j:j+6]))if unit=="word"else "",
                     next_steps=string(nxt),same_twelve=int(matched),stop=end))
            for j in starts(flat,bytes(map(ab.__getitem__,ALPHABET))):
                wi=bisect_right(stop,j) if unit=="letter"else j
                para,word,_=coord(w,ends,wi,False)
                parstart=(ends[para-2]if para>1 else 0)
                before.append(dict(unit=unit,source=k,family=f,start=j+1,paragraph=para,word=word,
                              letter=j+1-(stop[wi-1]if wi else 0) if unit=="letter"else "",
                              boundary=int((j==(stop[parstart-1]if parstart else 0))if unit=="letter"else word==1),
                              exact=int((char[j:j+19]if unit=="letter"else "".join(w[j:j+19]))==ALPHABET)))
    rows=[];overall=[]
    for unit in ("word","letter"):
        for j,pat in enumerate(orders,1):
            rows.append(dict(unit=unit,order=j,actual=int(pat==literal),steps=string(pat),
                        **{"n"+str(i):n[unit,pat[:i]]for i in range(1,7)},families=len(families[unit,pat])))
        z=[r for r in occ if r["unit"]==unit]
        assert len(z)==n[unit,literal]
        overall.append(dict(unit=unit,active_records=tokens[unit,"texts"],tokens=tokens[unit],matches=len(z),
             records=len({r["source"]for r in z}),families=len({r["family"]for r in z}),
             multi=sum(r["multi"]for r in z)if unit=="word"else "",
             at_start=sum(r["at_word_start"]for r in z),from_allah=sum(r["from_allah"]for r in z),
             twelve=sum(r["same_twelve"]for r in z),specific_invocation=sum(r["full_invocation"]for r in z),
             natural=sum(r["stop"]in ("past","exhausted")for r in z),orders_found=sum(bool(n[unit,v])for v in orders)))
    save(out/"orders.csv",rows)
    save(out/"summary.csv",overall)
    save(out/"whole-band.csv",before)
    savezip(out/"locations.csv.gz",occ)
    save(out/"forms.csv",bands)
    save(out/"overlap.csv",[dict(group=g,first=i+1,last=i+j,words=j,hits=counts[g,i,j],families=len(families[g,i,j]))
         for i,j,_ in checks for g in ("all","other")])
    print(overall)


def second(root,folder,out):
    out.mkdir()
    cases=[]
    with (root/"forms.tsv").open(encoding="utf8")as f:
        w=next(line.rstrip().split("\t")[2:]for line in f if line.startswith("BH02222\t2\t"))
    a,ref=next((a,t)for a,t in online(folder,"BH02222")if a=="638812966")
    for name,anchor,t,jumps in [("inventory","2",w,(0,14)),("reference",a,ref,(0,27,41))]:
        for i in jumps:
            addr=[i+j for j in accumulate(STEPS)if i+j<=len(t)]
            z=[t[j-1]for j in addr]
            cases.append(dict(source="BH02222",edition=name,anchor=anchor,size=len(t),offset=i,
                              positions=string(addr),digest=h(string(z)),six=h(string(z[:6]))))
    assert cases[0]["six"]==cases[-2]["six"] and cases[1]["six"]==cases[-1]["six"]
    save(out/"other.csv",cases)


if __name__=="__main__":
    (main if len(sys.argv)==3 else second)(*map(Path,sys.argv[1:]))
