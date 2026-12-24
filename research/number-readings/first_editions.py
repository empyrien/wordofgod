"""Check the selected locations against the same wording and published paragraph starts."""
from collections import Counter
from pathlib import Path
import sys
from after import HERE, load, readzip, save, savezip, listnums, inv, phrase, h, string
from first_cards import destinations
from library import volume

# Paragraph identifier, selected word index, start of a seven-word verification phrase.
ANCHORS={"ar2":("716760837",826,1),"fa3":("018785032",136,1),"fa1":("685567089",1,8)}


def editions(raw,vol):
    pi=destinations(raw)
    seq=[];coord=[]
    for aid,(lib,n,para)in volume(vol):
        for i,t in enumerate(para):
            seq.append(t);coord.append((lib,n,i+1,aid))
    flat="".join(inv.normalize(t)for t in seq)
    aligned={};starts=[]
    for code in sorted(pi):
        w=pi[code]
        anchors=[]
        for k in (0,7,15,24,34,43):
            q=inv.normalize(string(w[k:k+7])).replace(" ","")
            anchors.append(flat.count(q))
        row=dict(code=code,seven_word_hits=string(anchors),book="",paragraph="",aid="",word="",tablet_paragraphs="",
                 volume_available="",pi_available=len(w),first_normal_difference="",first_split="")
        if code in ANCHORS:
            aid,j,k=ANCHORS[code]
            at=next(t for t,(_,_,i,a)in enumerate(coord)if i==j and a==aid)
            lib,n,_,_=coord[at]
            end=next((m for m in range(at,len(seq))if coord[m][0]!=lib),len(seq))
            z=seq[at:end]
            assert inv.normalize(string(z[k-1:k+6]))==inv.normalize(string(w[k-1:k+6]))
            assert anchors[0 if k==1 else 1]==1
            assert len(w)>1500 and abs(len(z)-len(w))<=5
            aligned[code]=dict(same=z,published=seq[at-j+1:end])
            first=next((i for i,(a,b)in enumerate(zip(w,z),1)if inv.normalize(a)!=inv.normalize(b)),"")
            split=next((i for i,(a,b)in enumerate(zip(w,z),1)if
                    inv.normalize(a)!=inv.normalize(b) and (inv.normalize(w[i-1]+w[i])==inv.normalize(b)
                    or inv.normalize(z[i-1]+z[i])==inv.normalize(a))),"")
            row.update(book=lib,paragraph=n,aid=aid,word=j,tablet_paragraphs=coord[end-1][1],
                       volume_available=len(z),first_normal_difference=first,first_split=split)
        starts.append(row)
    return pi,aligned,starts


def compare(raw,vol,out):
    pi,aligned,starts=editions(raw,vol)
    rows=[]
    def add(code,seed,path,arm,more,p):
        for method,w in aligned[code].items():
            d=pi[code];norm=lambda w:inv.normalize(phrase(w,p))
            valid=max(p)<=len(w)
            changes=[i for i in p if i>len(w)or inv.normalize(w[i-1])!=inv.normalize(d[i-1])]
            rows.append(dict(code=code,seed=seed,path=path,arm=arm,more=more,start=method,
                        fits=int(valid),same=int(valid and not changes),changed=string(changes),
                        pi=h(norm(d)),volume=h(norm(w))if valid else ""))
    for a in load(HERE/"first-sample/frozen.csv"):
        if a["code"]in aligned:add(a["code"],a["id"],"0","actual","0",listnums(a["actual"]))
    for r in readzip(HERE/"first-agreement/items.csv.gz"):
        if r["code"]in aligned:
            add(r["code"],r["seed"],r["path"],r["arm"],r["more"],listnums(r["positions"]))
    table=[]
    for code in sorted(aligned):
        for start in ("same","published"):
            for more in ("0","6","12"):
                for arm in (("actual","rival")if more!="0"else ("actual",)):
                    z=[a for a in rows if (a["code"],a["more"],a["arm"],a["start"])==(code,more,arm,start)]
                    table.append(dict(code=code,start=start,more=more,arm=arm,count=len(z),
                                fits=sum(x["fits"]for x in z),same=sum(x["same"]for x in z)))
    out.mkdir()
    save(out/"starts.csv",starts);save(out/"counts.csv",table)
    savezip(out/"results.csv.gz",rows)
    save(out/"six.csv",[a for a in rows if a["seed"]in ("20","71","72")and a["arm"]=="actual"])


if __name__=="__main__":compare(*map(Path,sys.argv[1:]))
