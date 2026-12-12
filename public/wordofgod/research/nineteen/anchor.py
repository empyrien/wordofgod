"""Look for known ordered letters at recurring words without paragraph boundaries."""
from collections import Counter,defaultdict
from prayers import Path, sys, records, normalize, paragraphs, save, FORMULA, np
from counts import ABC
from comparisons import comparison_files
from colors import COLORS

TARGETS={"alphabet":ABC,"prayers":FORMULA,"basmala":"بسماللهالرحمنالرحيم"}
MERGE={"كله","كلها"}


def empty():
    return {mode:{k:dict(windows=0,best=None,scores=Counter(),hits=[]) for k in TARGETS}
            for mode in ("merged","single")}


def apply(t,pin,w,key,positions):
    if len(positions)<19:return
    seq="".join((w[j-1][1:2] or "-") if j else "-" for j in positions)
    array=np.frombuffer(seq.encode("utf-32-le"),dtype="<u4")
    for name,target in TARGETS.items():
        width=len(target)
        if len(seq)<width:continue
        v=t[name]
        count=len(seq)-width+1
        score=np.zeros(count,dtype=np.int8)
        for j,c in enumerate(target):
            score+=array[j:j+count]==ord(c)
        v["windows"]+=count
        v["scores"].update({k:n for k,n in enumerate(np.bincount(score).tolist()) if n})
        def info(i):
            return dict(id=pin,marker=key,start=int(i)+1,token=positions[i]+1,stream=seq[i:i+width],
                        matches=int(score[i]))
        z=int(score.argmax())
        if v["best"] is None or score[z]>v["best"]["matches"]:
            v["best"]=info(z)
        v["hits"].extend(info(int(i)) for i in np.flatnonzero(score>=width-2))


def analyze(folder,external):
    controls={}
    data={k:empty() for k in ("colors","BB","BH","comparison")}
    def record(pin,w,g):
        marks=defaultdict(list)
        merged=[]
        for j,x in enumerate(w):
            marks[x].append(j)
            if x in MERGE:merged.append(j)
        apply(data[g]["merged"],pin,w,"كله / كلها",merged)
        for key,pos in marks.items():
            if len(pos)>=19:apply(data[g]["single"],pin,w,key,pos)
        if g=="colors":
            a=[w[j-1] for j in merged[:28]]
            assert len(a)==28
            seq="".join(x[1] for x in a)
            controls[COLORS[pin]]=dict(id=pin,markers=len(merged),words=a,stream=seq,
                miss=[i for i,(x,y) in enumerate(zip(ABC,seq),1) if x!=y])
    for pin,_,raw in records(folder):
        w=" ".join(normalize(p) for p in paragraphs(raw)).split()
        record(pin,w,"colors" if pin in COLORS else pin[:2])
    for pin,ps in comparison_files(external):
        record(pin," ".join(ps).split(),"comparison")
    consensus=""
    diverse=[]
    for i,c in enumerate(ABC):
        words=[r["words"][i] for r in controls.values()]
        common=Counter(x[1] for x in words).most_common()
        consensus+=common[0][0] if len(common)==1 or common[0][1]>common[1][1] else "-"
        if len({x for x in words if x[1]==c})>=3:diverse.append(i+1)
    for g,r in data.items():
        for mode,t in r.items():
            print(g,mode,[(v["windows"],v["best"] and v["best"]["matches"],len(v["hits"])) for v in t.values()])
    print(consensus,diverse)
    return dict(groups=data,controls=controls,consensus=consensus,three_or_more=diverse,targets=TARGETS)


if __name__=="__main__":
    save("anchor.json",analyze(Path(sys.argv[1]),Path(sys.argv[2])))
