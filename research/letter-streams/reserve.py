"""Other records and a transparent run-length check. Reference words stay fixed."""
from read import Path,sys,json,texts,series,letters,catalog,MIN,Counter,check
from itertools import groupby


def runs(s,words,strict):
    out=[]
    pos=[]
    for c,group in groupby(enumerate(s),key=lambda x:x[1]):
        ix=[j for j,_ in group]
        pos.append(words[ix[0]][0]+1)
        out.append(c if not strict or len(ix)>1 else "-")
    return "".join(out),pos


def scan(src,targets,index,back,is_dev):
    count={k:Counter() for k in (["collapsed","strict"] if is_dev else ["original","collapsed","strict"])}
    out=[]
    for pin,ps in src:
        for marker,side,words in series(ps):
            for mode,raw in letters(words):
                for rule,z in count.items():
                    if rule=="original":
                        s,positions=raw,[a+1 for a,_ in words]
                    else:
                        s,positions=runs(raw,words,rule=="strict")
                    if len(s)<MIN:continue
                    z["streams"]+=1
                    z["starts"]+=len(s)-MIN+1
                    for k in range(len(s)-MIN+1):
                        first=s[k:k+MIN]
                        loc=index.get(first)
                        best=0
                        while loc is not None:
                            t,r,c=loc
                            target,paras=targets[t]
                            row=paras[r]
                            length=0
                            for j in range(c,len(row)):
                                w=row[j]
                                if not s.startswith(w,k+length):break
                                length+=len(w)
                                if length>=MIN and length>best and j>=c+2 and len(set(s[k:k+length]))>=7:
                                    best=length
                                    candidate=dict(id=pin,marker=marker,side=side,rule=rule,mode=mode,
                                        occurrence=k+1,positions=positions[k:k+length],length=length,
                                        reference=[target,r+1,c+1],phrase=" ".join(row[c:j+1]))
                            loc=back.get(loc)
                        if best:out.append(candidate)
    print(count,Counter(r["rule"] for r in out),len(out))
    return dict(counts=count,hits=out)


if __name__=="__main__":
    check()
    assert runs("aabbccccd",list(enumerate("aabbccccd")),True)==("abc-",[1,3,5,9])
    base=list(texts(Path(sys.argv[1]),"development"))
    idx,links=catalog(base)
    for name in ("reserve","repetitions"):
        dev=name=="repetitions"
        src=base if dev else list(texts(Path(sys.argv[1]),"reserve"))
        out=scan(src,base,idx,links,dev)
        out["records"]=len(src)
        buf=json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n"
        dest=Path(__file__).with_name(name+".json")
        if "--create" in sys.argv:
            with dest.open("x",encoding="utf-8") as f:f.write(buf)
        else:assert dest.read_text()==buf
