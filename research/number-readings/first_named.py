"""Compare every Báb heading in the exegesis of Qur'an 103 with the fixed proposals."""
from pathlib import Path
from collections import Counter
import sys
from after import HERE, load, readzip, ab, inv, h, save, string, listnums
from first_scan import requests, find

# Independent spelling check, ordinary unvocalized Arabic, without the basmala.
TEXT="والعصر إن الإنسان لفي خسر إلا الذين آمنوا وعملوا الصالحات وتواصوا بالحق وتواصوا بالصبر"
# Paragraphs identified by reading the commentary headings, including the mid-paragraph 69th.
PARAS=(57,58,59,61,62,63,65,66,67,*range(69,86),*range(87,95),*range(96,122),
       124,*range(131,138),139,141,142,155,156)


def headings(words):
    sura=inv.normalize(TEXT).replace(" ","")
    assert len(PARAS)==len(sura)==73
    for k,n in enumerate(PARAS,1):
        w=words[n]
        z=[inv.normalize(t)for t in w]
        if k==1:j=5
        elif k==69:
            # The 69th marker occurs well past the opening of ¶139.
            phrase="الحرف التاسع و الستين حرف الالف".split()
            (start,)=(t for t in range(len(z))if z[t:t+len(phrase)]==phrase)
            j=start+len(phrase)-1
        else:j=max(i for i,u in enumerate(z[:7])if u in ("حرف","حروف"))+1
        stem=z[j][2:]
        assert z[j][:2]=="ال" and stem[0]==sura[k-1],(k,n,stem,sura[k-1])
        i=next((i for i,u in enumerate(z[:j]) if u in ("حرف","الحرف")),None)
        label=string(w[i+1:4 if k==1 else j-1]) if i is not None else ""
        yield dict(ordinal=k,paragraph=n,word=j+1,ordinal_text=label,letter_name=w[j],
                   letter=stem[0],explicit=int(bool(label)))


def scan(raw,out):
    words={int(a[1]):a[2:]for r in (raw/"forms.tsv").open()if r.startswith("BB00010\t")
           for a in [r.rstrip().split("\t")]}
    heads=list(headings(words))
    prev=load(HERE.parent/"nineteen-positions/list-commentary-headings.csv")
    assert [(row["paragraph"],row["letter_name_as_written"])for row in prev]==[
        (str(row["paragraph"]),row["letter_name"])for row in heads[:19]]
    start={};rawletters=[]
    for n in sorted(words):
        for i,t in enumerate(words[n],1):
            start[n,i]=len(rawletters)
            rawletters.extend(inv.normalize(t))
    chars="".join(rawletters)
    values=tuple(ab.get(c,0)for c in chars)
    encoded=bytes(x if 0<x<=90 else 0 for x in values)
    locations={}
    for a in heads:
        pos=start[a["paragraph"],a["word"]]
        locations[pos]="article",a;locations[pos+2]="name",a
        a.update(letters=chars[pos+2:pos+8],steps=string(values[pos+2:pos+8]),
                 next6=string(values[pos+8:pos+14]),start=pos+3)
    lo,hi=start[57,1],start[157,1]
    req=list(requests(HERE/"first-sample"))
    sites={(r["id"],r["arm"],r["index"]):r for r in readzip(HERE/"first-lookup/locations.csv.gz")
           if r["method"]=="letter" and r["source"]=="BB00010" and 57<=int(r["paragraph"])<=156}
    hits=[]
    for record in req:
        q=record["q"]
        for i in find(encoded[lo:hi+len(q)-1],q):
            t=lo+i
            kind,entry=locations.get(t,("elsewhere",{}))
            r=sites.pop((str(record["id"]),record["arm"],str(t+1)))
            hits.append(dict(proposal=r["id"],arm=r["arm"],n=len(q),site=r["site"],location=kind,
                         ordinal=entry.get("ordinal",""),paragraph=r["paragraph"],word=r["word"],letter=r["letter"],
                         steps=string(q),next6=string(listnums(r["steps"])[:6])))
    assert not sites
    table=[]
    for tag in ["name","article","elsewhere"]:
        for arm in ["actual","other"]:
            for n in (4,5,6):
                group=[r for r in hits if r["location"]==tag and r["arm"]==arm and r["n"]==n]
                table.append(dict(location=tag,starts=73 if tag!="elsewhere"else hi-lo-146,
                              arm=arm,n=n,proposals=sum(r["n"]==n and r["arm"]==arm for r in req),
                              matched=len({r["proposal"]for r in group}),sites=len(group)))
    out.mkdir()
    save(out/"names.csv",heads);save(out/"hits.csv",hits);save(out/"summary.csv",table)
    print(len(heads),Counter((r["arm"],r["location"])for r in hits))


if __name__=="__main__":scan(*map(Path,sys.argv[1:]))
