"""Four readers of each of ten folios. See ink-witness-plan.md and ink-rules.md.

python3 -B ink_manuscript.py EMPTY_DEST
No texts outside the isolated replies and their calibration lines are read.
"""
from collections import Counter,defaultdict,namedtuple
from pathlib import Path
import sys,json,re
from star_ink import normalize,parse,confident,sha,CONTROL,closed,QUAL
import ink_pages
from pen_review import save,places

Word=namedtuple("Word","raw text clear leaf line")
B="بسمالله"
A="باللهالله"
MID="من ذلك".split()


def load(dest):
    folder=Path("ink-readings")
    m=json.loads((folder/"sheet.json").read_text())
    assert m["inputs"]==ink_pages.CHECKS
    roles={(g,k):(i,u) for g,k,i,u in ink_pages.assignment()}
    receipts=[]
    pages=defaultdict(list)
    for group,data in m["batches"].items():
        info=json.loads((folder/(group+".json")).read_text())
        assert set(data)==set(info)
        for name,entry in data.items():
            role=group+"-"+name
            record=info[name]
            assert record["model"]=="claude-opus-5-6" and record["status"]=="sealed"
            assert record["reads"]==record["images"]==2
            assert entry["prompt"]==record["prompt"]==sha(ink_pages.request(entry["items"]).encode())
            f=folder/(role+".tsv")
            assert sha(f.read_bytes())==record["response"]
            raw=parse(f)
            assert [x["id"]for x in raw]==sorted(entry["items"])
            leaf,ct=roles.pop((group,name))
            p={entry["items"][x["id"]]["pin"]:x for x in raw}
            assert set(p)=={leaf,ct}
            assert all(None not in x.values()and x["confidence"].lower()in QUAL for x in raw)
            receipts.append(dict(reader=role,leaf=leaf,certainty=p[leaf]["confidence"],control=ct,
                                 literal=int(closed(CONTROL[ct]) in closed(p[ct]["text"])),
                                 clear=int(closed(CONTROL[ct]) in "".join(confident(p[ct]["text"])))))
            pages[leaf].append((role,p[leaf]["text"]))
    assert not roles and len(receipts)==40 and all(len(p)==4 for p in pages.values())
    save(dest,"receipts",receipts)
    return pages


def tokens(text,i,j):
    depth=0
    for w in text.split():
        unsure=depth>0 or bool(re.search(r"[\[\]?؟…]",w))
        depth+=w.count("[")-w.count("]")
        norm=normalize(w)
        for k in norm.split():
            yield Word(w,k,"" if unsure else k,i,j)
    assert depth==0


def lines(i,text):
    # Keep each marginal phrase apart, including a reader's alternatives after the page.
    rows=text.split("/")
    n=18 if i==505 else 17
    main=[l.split("MARGIN")[0]for l in rows if l.split("MARGIN")[0].strip()][:n]
    assert len(main)==n
    if i in (505,507):
        # The catchword may be followed by a MARGIN token within the same line.
        assert len(rows[n].split("MARGIN")[0].split())<=2
        marginal=("/".join(rows[n:]).split("MARGIN",1)+[""])[1]
    elif i==508:
        marginal="/".join(rows[n:])
    else:
        marginal=""
    body=[w for j,t in enumerate(main,1)for w in tokens(t,i,j)]
    return body,marginal.replace("MARGIN"," ")


def openings(x):
    # Mark each full invocation on the page where it starts, not where it ends.
    count=Counter()
    place=[]
    whole=""
    for w in x:
        whole+=w.text
        place.extend([(w.leaf,w.line)]*len(w.text))
    for what,p in (("first",B),("other",A),("single","بسم"),("sin","عددالسين")):
        for t in re.finditer(p,whole):
            leaf,line=place[t.start()]
            count[leaf,what]+=1
    return count


def intro(data,labels,k):
    # Exclude the two previous prose lines and هو but retain the header.
    body=[w for w in data[505][0]if w.line>=4]+data[506][0]+data[507][0]+[w for w in data[508][0]if w.line<=3]
    m=Counter()
    separate=Counter()
    marginal=Counter()
    for i in range(505,509):
        m.update(openings([w for w in body if w.leaf==i]))
        separate.update(openings(data[i][0]))
        marginal.update(openings(list(tokens(data[i][1],i,-1))))
    s=openings(body)
    out=[]
    for i in range(505,509):
        out.append(dict(column=k,leaf=i,role=labels[i],bism=s[i,"single"],bismAllah=s[i,"first"],
                        biAllahAllah=s[i,"other"],biAllahOnPage=m[i,"other"],
                        main_sin=separate[i,"sin"],margin_bism=marginal[i,"first"],
                        margin_other=marginal[i,"other"],margin_sin=marginal[i,"sin"]))
    return out


def litany(data,labels,k):
    words=[w for i in range(509,515)for w in data[i][0]]
    x=[w.text for w in words]
    spots=places(x,MID)
    a=max(j for j in range(spots[0])if x[j]=="قل")
    # The last triple gives way to the prose, even though the prose also has قل.
    b=spots[-1]+5
    assert words[a].leaf==509 and words[b-1].leaf==514
    calls=[j for j in range(a,b)if x[j]=="قل"]
    out=[]
    nosubject=[]
    for j in calls:
        nxt=next((v for v in calls if v>j),b)
        if not any(j<i<nxt for i in spots):
            nosubject.append(dict(column=k,part="opening",leaf=words[j].leaf,line=words[j].line,
                                  words=" ".join(x[j:nxt])))
    for i in spots:
        v=words[i+2]
        if v.text=="قل"or x[i+2:i+4]==MID:
            nosubject.append(dict(column=k,part="interior",leaf=words[i].leaf,line=words[i].line,
                                  words=" ".join(x[i:i+4])))
            continue
        j=next((u for u in calls if u>i),b)
        before=max(u for u in calls if u<i)
        followers=words[i+3:j]
        rec=dict(column=k,role=labels[v.leaf],item=len(out)+1,leaf=v.leaf,line=v.line,
                 prefix=" ".join(x[before:i]),word=v.text,clear=v.clear,raw=v.raw,
                 other=" ".join(z.text for z in followers),length=len(followers),
                 no_al=int(not v.text.startswith("ال")))
        for j in (0,1):
            w=followers[j] if len(followers)>j else None
            rec["next"+str(j+1)]=w.text if w else ""
            rec["sure"+str(j+1)]=w.clear if w else ""
        out.append(rec)
    tally=[]
    for i in range(509,515):
        run=[w for w in words[a:b]if w.leaf==i]
        tally.append(dict(column=k,leaf=i,role=labels[i],qul=sum(w.text=="قل" for w in run),
                          interior=sum(words[j].leaf==i for j in spots),subjects=sum(z["leaf"]==i for z in out),
                          unknown=sum(z["leaf"]==i and not z["clear"]for z in out)))
    return out,tally,nosubject


def vote(rows,key):
    c=Counter(z[key]for z in rows if z[key])
    return next((w for w,n in c.most_common() if n>=3),"")


def merge(allrows):
    sizes=[len(c)for c in allrows]
    print("Measured lengths",sizes)
    assert len(set(sizes))==1
    out=[]
    for i,rows in enumerate(zip(*allrows),1):
        assert {x["item"] for x in rows}=={i}
        assert len(set((x["leaf"],x["line"])for x in rows))==1
        a=rows[0]
        z=dict(item=i,leaf=a["leaf"],line=a["line"])
        for key in ("word","clear","next1","sure1","next2","sure2"):
            z[key]=vote(rows,key)
        for n,w in enumerate(rows,1):
            z["reader"+str(n)]=w["raw"]
        out.append(z)
    return out


def run(dest):
    dest.mkdir()
    pages=load(dest)
    first=[];cards=[];faults=[];counts=[]
    for j in range(4):
        data={i:lines(i,sorted(v)[j][1])for i,v in pages.items()}
        labels={i:sorted(v)[j][0] for i,v in pages.items()}
        first.extend(intro(data,labels,j+1))
        card,tally,unfilled=litany(data,labels,j+1)
        cards.append(card)
        counts.extend(tally)
        faults.extend(unfilled)
        print("Introductions before resolving changes",*[sum(x[k]for x in first[-4:])for k in
              ("bism","bismAllah","margin_bism","biAllahAllah","margin_other","main_sin","margin_sin")])
        print("Openings, interiors, word slots",*[sum(x[k]for x in tally)for k in ("qul","interior","subjects")])
    for name,seq in (("openings",first),("refrains",counts),("no-subject",faults),
                     ("detail",[x for c in cards for x in c])):
        save(dest,name,seq)
    manuscript=merge(cards)
    save(dest,"readings",manuscript)
    print("Majorities, including and excluding marked doubts",
          sum(bool(x["word"]) for x in manuscript),sum(bool(x["clear"])for x in manuscript))


if __name__=="__main__":
    run(Path(sys.argv[1]))
