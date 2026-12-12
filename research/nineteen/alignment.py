"""After the test, split by invocations and line up the two Friday prayers."""
from prayers import Path, sys, records, normalize, paragraphs, LETTERS, save
from mirror import ORDER
from counts import ABC
from collections import Counter


def analyze(folder):
    result={}
    for pin in ORDER:
        _,_,raw=next(records(folder,pin))
        groups=[]
        for i,p in enumerate(paragraphs(raw),1):
            w=normalize(p).split()
            starts=[0]+[j for j,x in enumerate(w) if j and x=="سبحانك"]+[len(w)]
            for a,b in zip(starts,starts[1:]):
                r=w[a:b]
                mark=next((j for j,x in enumerate(r[:-1]) if x=="ذات" and r[j+1] in LETTERS),None)
                if mark is None:continue
                z=next(j for j,x in enumerate(r) if x in ("التي","الذي"))
                name=r[z-1]
                letter=LETTERS[r[mark+1]]
                faith=next(j for j,x in enumerate(r) if x in ("يؤمن","يوءمن","يوٴمن"))
                groups.append(dict(p=i,start=a+1,cue=r[mark+1],letter=letter,word=name,
                      initial=name[1],match=letter==name[1],negated=r[faith-1]=="لم",
                      attribute_first=z<mark,verb=r[mark-2]))
        print(pin,len(groups),Counter(x["verb"] for x in groups),sum(x["match"] for x in groups))
        result[pin]=groups
    ordered=lambda data,f:"".join(a[f] for a in data)
    counts={}
    for pin in ORDER[:3]:
        data=result[pin]
        assert ordered(data,"letter")==ABC
        assert all(x["negated"]!=x["attribute_first"] for x in data)
        for k in ("initial","word"):
            day=[x[k] for x in result[ORDER[0]]]
            q=[x[k] for x in data]
            counts[pin+"_"+k]=[sum(a==b for a,b in zip(day,q[i:]+q[:i])) for i in range(28)]
            print(pin,k,counts[pin+"_"+k][0],max(counts[pin+"_"+k][1:]))
    return dict(groups=result,shifts=counts)


if __name__=="__main__":
    save("alignment.json",analyze(Path(sys.argv[1])))
