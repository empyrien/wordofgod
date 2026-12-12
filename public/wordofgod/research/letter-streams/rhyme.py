"""Search for the two halves of an alphabet without invocation markers."""
from read import Path,sys,json,records,normalize,paragraphs,Counter,defaultdict

first="بتثجحخدذرزسشص"
last="ضطظعغفقكلمنو"
examples={"BH01570","BB00166","BB00185"}


def chain(w,letters,after=None):
    best=()
    recent=[]
    for i,x in enumerate(w):
        if after is not None and i<after+3:continue
        if len(x)<3 or x[-1] not in letters:continue
        c=x[-1]
        if len({z for z in w[i:i+32] if len(z)>=3 and z.endswith(c)})<3:continue
        recent=[a for a in recent if a[-1][0]>=i-80]
        paths=[a for a in recent if a[-1][0]<=i-3 and letters.index(a[-1][1])<letters.index(c)]
        if not paths and after is not None and i>after+160:
            if not recent:break
            continue
        a=max(paths,key=len,default=())+((i,c),)
        recent.append(a)
        if len(a)>len(best):best=a
    return best


def summary(path):
    return [[i+1,c] for i,c in path]


def test(w,early):
    late=chain(w,last,early[-1][0])
    starts={c:i for i,c in late}
    def window(c):
        return w[starts[c]:starts[c]+32] if c in starts else []
    seq=iter(window("و"))
    return dict(late=summary(late),continued=len(late)>=8,
                qaf=" يوم الطلاق " in " "+" ".join(window("ق"))+" ",
                waw=all(x in seq for x in "العلو السمو المحو الصحو".split()))


def run(folder,full):
    counts=Counter()
    found={}
    for k,_,raw in records(folder):
        w=normalize(" ".join(paragraphs(raw))).split()
        a=chain(w,first)
        counts[len(a)]+=1
        if len(a)>=10 or k in examples:
            out=dict(early=summary(a),known=k in examples)
            print(k,len(a),''.join(c for i,c in a),a[0][0]+1,a[-1][0]+1)
            if full:
                out.update(test(w,a))
                print("late",len(out["late"]),out["continued"],out["qaf"],out["waw"])
            found[k]=out
    print(counts)
    return dict(counts=counts,found=found)


if __name__=="__main__":
    data=run(Path(sys.argv[1]),"--early" not in sys.argv)
    if "--early" not in sys.argv:
        f=Path(__file__).with_suffix(".json")
        buf=json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n"
        if "--create" in sys.argv:
            with f.open("x",encoding="utf8") as dest:dest.write(buf)
        else:assert f.read_text()==buf
