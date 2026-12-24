"""Two additional masked reading sheets. No choice of starts by scores."""
from paragraphs import *
from paragraph_cards import change
from forward_cards import written

def data(root,whichset):
    rows=readzip(HERE/"paragraphs/sites.csv.gz")
    filled=set();seen=set();out=[]
    bands=[a for a in load(HERE/"space/band-results.csv")if a["kind"]=="bands"]
    subset=[a for a in rows if int(a["n"])>=14] if whichset=="long" else [a for a in rows if which(a)==1]
    pins={r["target"] for r in subset}
    if whichset=="more":pins.update(a["target"]for a in bands)
    books={}
    for line in (root/"forms.tsv").open(encoding="utf8"):
        if line.partition("\t")[0]in pins:
            k,z,*w=line.rstrip("\n").split("\t")
            books[k,z]=w
    def add(group,label,site,k,p,idx,split=0):
        z=books[k,p]
        if split:z=z+books[k,str(int(p)+1)]
        text=string(z[i-1]for i in idx)
        order=f"long-list-v1/{label}/{site}"if group=="long"else f"two-further-sets-v1/{group}/{label}/{site}"
        out.append(dict(group=group,label=label,id=site,target=k,paragraph=p,positions=string(idx),
                        split=split,digest=h(text),text=text,order=h(order)))
    for a in subset:
        k,p,site=a["target"],a["paragraph"],a["id"]
        z=books[k,p]
        if whichset=="long":
            idx=listnums(a["positions"]);n=len(idx)
            text=tuple(z[j-1]for j in idx)
            if text in seen:continue
            seen.add(text)
            add("long","kept",site,k,p,idx)
            add("long","mixed",site,k,p,tuple(idx[j]for j in sorted(range(n),key=lambda i:h(f"long-words-v1/{n}/{i}"))))
            if (k,p)not in filled:
                filled.add((k,p))
                i=1+int(h(f"long-plain-v1/{k}/{p}"),16)%(len(z)-n+1)
                add("long","plain",site,k,p,tuple(range(i,i+n)))
        else:
            idx=listnums(a["positions"])[:N]
            add("alphabet","kept",site,k,p,idx)
            ix=next(order for arm,j,order in trials()if arm=="words" and j==1)
            add("alphabet","mixed",site,k,p,tuple(idx[j]for j in ix))
            i=1+int(h(f"new-plain-v1/{k}/{p}"),16)%(len(z)-N+1)
            add("alphabet","plain",site,k,p,tuple(range(i,i+N)))
    if whichset=="more":
        assert len(subset)==16 and len(bands)==89
        for site,a in enumerate(bands,1):
            k,p=a["target"],a["paragraph"]
            n=len(books[k,p])
            u,v=map(listnums,(a["positions"],a["next_positions"]))
            cut=len(u)
            add("bands","kept",site,k,p,u+tuple(n+j for j in v),cut)
            add("bands","mixed",site,k,p,change(u,"words")+tuple(n+j for j in change(v,"words")),cut)
            if (k,p)not in filled:
                filled.add((k,p))
                add("bands","plain",site,k,p,tuple(range(n-cut+1,n+len(v)+1)),cut)
    assert len(set(a["order"]for a in out))==len(out)
    out.sort(key=lambda x:x.pop("order"))
    return [dict(item=j,**a)for j,a in enumerate(out,1)]

def assign(whichset,root,dest):
    z=data(root,whichset)
    with dest.open("x",encoding="utf8")as f:
        for a in z:print(a["item"],a["text"],file=f)
    print(whichset,len(z),"masked",h(dest.read_text()))

def reveal(whichset,root,dest):
    z=data(root,whichset)
    marks=load(HERE/(whichset+"-marks.csv"))
    notes={int(r["item"]):r for r in marks}
    assert len(notes)==len(marks)and set(notes)<=set(range(1,len(z)+1))
    for a in z:
        note=notes.get(a["item"])
        text=a.pop("text")
        p=listnums(a["positions"])
        assert len(p)==len(text.split())
        a["decision"]=note["decision"]if note else "no"
        a["covered"]=0
        if note:
            assert a["decision"]in ("yes","unclear","no")
            if note["span"]:
                i,j=map(int,note["span"].split("-"))
                assert 1<=i<=j<=len(p)
                if a["decision"]=="yes":
                    assert j-i>=7
                    a["covered"]=int(not a["split"]or (i<=a["split"]-7 and j>=a["split"]+6))
            else:assert a["decision"]!="yes"
    save(dest,z)
    for arm in sorted(set((a["group"],a["label"])for a in z)):
        print(*arm,Counter(a["decision"]for a in z if (a["group"],a["label"])==arm),
              sum(a["covered"]for a in z if (a["group"],a["label"])==arm))

if __name__=="__main__":
    {"assign":assign,"reveal":reveal}[sys.argv[1]](sys.argv[2],*map(Path,sys.argv[3:]))
