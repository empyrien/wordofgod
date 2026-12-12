"""Test the sequence at the shared attribute Will, without stemming or skipped words."""
from litany import HERE,Path,records,paragraphs,normalize,sys,Counter,json,re

# Nouns and directly attested orthographic or possessive inflections.
BASE={
  "بهاء":"بهاء بهائك بهاءك بهايك", "جلال":"جلال جلالك", "جمال":"جمال جمالك",
  "عظمة":"عظمه عظمة عظمت عظمتك","نور":"نور نورك","رحمة":"رحمه رحمة رحمت رحمتك",
  "كلمات":"كلمات كلماتك","كمال":"كمال كمالك","اسماء":"اسماء اسمائك اسماءك اسمايك","عزة":"عزة عزه عزت عزتك عزك",
  "مشية":"مشية مشيه مشيت مشيتك مشيئة مشيئه مشيئت مشيئتك",
  "ارادة":"ارادة اراده ارادت ارادتك","قدر":"قدر قدرك","قضاء":"قضاء قضاٴ قضا قضاءك قضاؤك قضائك قضاك",
  "بداء":"بداء بداٴ بدا بدائك بداؤك بداءك بداك","اذن":"اذن اذنك","اجل":"اجل اجلك",
  "كتاب":"كتاب كتابك","علم":"علم علمك","قدرة":"قدرة قدره قدرت قدرتك"}
OPEN=set(list(BASE)[:10])
TABLE={}
for label,forms in BASE.items():
    for form in forms.split():
        for pre in ("","ب","ال","بال"):
            for conj in ("","و"):
                tok=conj+pre+form
                # The unusual literal واو prefix to اذن etc is covered explicitly here.
                assert TABLE.setdefault(tok,label)==label


def windows(ps):
    words=[(i+1,t) for i,p in enumerate(ps) for t in p.split()]
    for j,(n,t) in enumerate(words):
        if TABLE.get(t)!="مشية":continue
        before=sorted(OPEN.intersection(TABLE.get(q) for _,q in words[max(0,j-24):j]))
        pos=j
        part=[]
        for slot in range(10):
            if pos>=len(words):break
            if slot and words[pos][1]=="و":
                pos+=1
                if pos>=len(words) or words[pos][1].startswith("و"):break
            w=words[pos][1]
            part.append((TABLE.get(w),w,pos+1))
            pos+=1
        yield n,j+1,part,before


def run(f):
    counts=Counter()
    rows=[]
    orders={}
    for extra in (False,True):
        for reverse in (False,True):
            title=("extra" if extra else "plain")+("_reversed" if reverse else "")
            items="مشية ارادة قدر قضاء".split()+(["بداء"] if extra else [])
            items+=["اجل","اذن"] if reverse else ["اذن","اجل"]
            orders[title]=items+["كتاب"]
    for pin,m,raw in records(f):
        group="cycle" if pin.startswith("BB") and m["Title"].startswith("Du'a'-i-Salavat-i-") else pin[:2]
        counts[group+"_records"]+=1
        ps=[normalize(s) for s in paragraphs(raw)]
        for n,j,part,before in windows(ps):
            labels=[x[0] for x in part]
            counts[group+"_anchors"]+=1
            if labels[1:3]==["علم","قدرة"]:counts[group+"_direct"]+=1
            for shape,v in orders.items():
                if labels[:len(v)]!=v:continue
                extended=labels[len(v):len(v)+2]==["علم","قدرة"]
                counts[group+"_"+shape]+=1
                if extended:counts[group+"_return"]+=1
                if extended and len(before)>=4:counts[group+"_both"]+=1
                rows.append(dict(pin=pin,paragraph=n,position=j,group=group,pattern=shape,
                                 earlier=before,found=part[:len(v)+2],returns=extended))
    assert TABLE["وقدرك"]=="قدر" and TABLE["وقدرتك"]=="قدرة"
    assert any(t["pin"]=="BB00404" and t["returns"] for t in rows)
    assert any(t["pin"]=="BB00257" and t["returns"] for t in rows)
    print(counts)
    for t in rows[:22]:print(t["pin"],t["paragraph"],t["pattern"],len(t["earlier"]),t["returns"])
    return dict(counts=counts,orders=orders,all_matches=rows)


if __name__=="__main__":
    dest=HERE/"joint.json"
    s=json.dumps(run(Path(sys.argv[1])),sort_keys=True,ensure_ascii=False,indent=2)+"\n"
    if "--create" in sys.argv:
        with dest.open("x",encoding="utf8") as f:f.write(s)
    else:assert s==dest.read_text()
