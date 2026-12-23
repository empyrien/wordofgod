"""Compare the fixed five-name prediction against unaltered copies first.

Requires the existing reader receipts only. See letter-variants-plan.md.
python3 -B letter_copies.py EMPTY_DEST
"""
from collections import Counter,defaultdict
from pathlib import Path
import json,sys
from four_stems import GUESS,SIDE
from star_ink import CONTROL,closed,confident,parse,sha,QUAL
import four_images
from ink_manuscript import tokens,vote
from pen_review import save

LABEL=("Princeton 3","Princeton 13","Bayanic","Qismati")


def get():
    folder=Path("four-readings")
    sheet=json.loads((folder/"sheet.json").read_text())
    assert sheet["inputs"]==four_images.CHECKS
    pairs={(g,k):(i,u)for g,k,i,u in four_images.assignment()}
    for g,items in sheet["batches"].items():
        info=json.loads((folder/(g+".json")).read_text())
        assert set(info)==set(items)
        for role,a in items.items():
            i,u=pairs.pop((g,role))
            r=info[role]
            assert r["status"]=="sealed" and r["reads"]==r["images"]==2 and r["model"]=="claude-opus-5-6"
            expected=four_images.request(a["items"]).replace("For a whole page keep",
                       "For a whole page or any multi-line excerpt (including sections separated by white space) keep")
            assert sha(expected.encode())==r["prompt"]==a["prompt"]
            tag=g+"-"+role
            f=folder/(tag+".tsv")
            assert sha(f.read_bytes())==r["response"]
            data=parse(f)
            assert [y["id"]for y in data]==sorted(a["items"])
            assert all(None not in z.values()and z["confidence"].lower()in QUAL for z in data)
            q={a["items"][z["id"]]["pin"]:z for z in data}
            assert set(q)=={u,i}
            ok=closed(CONTROL[u]) in "".join(confident(q[u]["text"]))
            yield i,tag,q[i]["text"],dict(witness=LABEL[i],reader=tag,control=u,clear_control=int(ok),
                                           confidence=q[i]["confidence"])
    assert not pairs


def read(i,tag,text):
    lines=text.split("/")
    words=[]
    removed=[]
    for j,l in enumerate(lines,1):
        row=list(tokens(l,i,j))
        # The single line beneath p. 83 is the catchword for p. 84.
        if i==2 and len(row)==1 and 1<j<len(lines):
            removed.append(row[0].raw)
            continue
        words.extend(row)
    x=[v.text for v in words]
    ix=[k for k in range(4,len(x)-1)if x[k-4:k-1]==["تعالي","الله","من"] and x[k-1] in ("ذلك","ذالك")]
    allrows=[]
    for j,k in enumerate(ix,1):
        y,z=words[k:k+2]
        allrows.append(dict(witness=LABEL[i],reader=tag,row=j,lines="%d-%d"%(y.line,z.line),head=y.text,
                       clear=y.clear,following=z.text,clear_following=z.clear,
                       pair=y.text+" "+z.text,clear_pair=(y.clear+" "+z.clear) if (y.clear and z.clear)else ""))
    return allrows,removed


def run(dest):
    dest.mkdir()
    receipts=[];entries=[]
    buckets=defaultdict(list)
    for i,tag,text,receipt in get():
        rows,removed=read(i,tag,text)
        entries+=rows
        receipt.update(frames=len(rows),catchword=" ".join(removed))
        receipts.append(receipt)
        buckets[i].append(rows)
    save(dest,"receipts",receipts)
    save(dest,"readers",entries)
    votes=[];scores=[]
    for i,group in sorted(buckets.items()):
        sizes=[len(q)for q in group]
        print(LABEL[i],"frame counts",sizes)
        assert len(group)==4 and min(sizes)>=5
        for j in range(max(sizes)):
            qs=[q[j]for q in group if len(q)>j]
            v=dict(witness=LABEL[i],row=j+1)
            for key in ("head","clear","following","clear_following","pair","clear_pair"):
                v[key]=vote(qs,key)
            votes.append(v)
            if j<5:
                for key,a,b in [("head","head","clear"),("following","following","clear_following"),
                                ("pair","pair","clear_pair")]:
                    guess={"head":GUESS[j],"following":SIDE[j],"pair":GUESS[j]+" "+SIDE[j]}[key]
                    scores.append(dict(witness=LABEL[i],row=j+1,part=key,predicted=guess,read=v[a],clear=v[b],
                                       inclusive=int(v[a]==guess),strict=int(v[b]==guess)))
        for column in ("head","following","pair"):
            t=[q for q in scores if q["part"]==column and q["witness"]==LABEL[i]]
            print(column,*(sum(q[k]for q in t) for k in ("inclusive","strict")))
    save(dest,"order",votes);save(dest,"forecasts",scores)
    variant=[]
    for q in votes:
        for key,values in (("fourth",["السذج المتساذج","السزج المتسازج","السرج المتسارج"]),
                           ("fifth",["اليقت المتياقت","اليقن المتياقت","النقب المتناقب"])):
            for w in values:
                if q["head"]==w.split()[0] or q["following"]==w.split()[1]:
                    variant.append(dict(witness=q["witness"],kind=key,position=q["row"],hypothesis=w,
                                        observed=q["pair"],inclusive=int(q["pair"]==w),strict=int(q["clear_pair"]==w)))
    save(dest,"variants",variant)


if __name__=="__main__":
    run(Path(sys.argv[1]))
