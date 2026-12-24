"""Compare every count and winner against a direct implementation on made-up data."""
import random
from pathlib import Path
import subprocess
import sys
import tempfile
from positions import (METHODS, SLOTS, load, corpus, names, train, lex, eligible,
                       positions, score, stream, check_openings)
from layout import orders


def toy(d):
    rng=random.Random(142)
    n=87
    with (d/"codes.tsv").open("w") as f:
        for i in range(1,n+1):
            print(i,(i if i<=45 else (i-1)%31+1) if i<n else -1,i%17+1,i%14+1,file=f)

    def writefile(f,pin,language,words,pieces=None,family="",split=1):
        if pieces is None:
            pieces=[*range(23,len(words),23),len(words)]
        print(pin,family or pin,language,split,len(pieces),*pieces,len(words),*words,file=f)

    with (d/"records.tsv").open("w") as f:
        pattern=list(range(1,24))+[8,4,8,9,3,33]
        for i in range(10):
            w=(pattern*10)[i:]+rng.choices(range(1,n),k=400)
            writefile(f,f"AB{i:05}","fa",w,split=i%4)
        for i,size in enumerate((1100,800,520,88,67,46,45,18,11,3,0,250,46,41,65)):
            w=rng.choices(range(1,n),k=size)
            if i==0:
                w=pattern*40
            if i==4:w[17]=n
            if i==12:w=[5,6,4,10]+w[4:]
            if i==13:w=[26]*len(w)
            writefile(f,f"BB{i:05}","ar",w,family="BB00001" if i==11 else "")
        for i,size in enumerate((2000,1400,1200,1050,751,901,632,19,0,49,205,450,380,515,2100,100,1150,1100)):
            w=rng.choices(range(1,n+1),k=size)
            pieces=None
            if i==0:w=pattern*70
            if i==5:pieces=[*range(20,140,20),120,*range(140,900,20),size]
            writefile(f,f"BH{i:05}",("ar","fa","-")[i%3],w,pieces=pieces,
                      family="BH00002" if i==14 else "")
    (d/"names.tsv").write_text(" ".join(str(rng.randrange(1,43))for _ in range(361)))
    with (d/"trials.tsv").open("w") as f:
        for trial,perm in enumerate(orders()):
            print(trial,*perm,file=f)


def compare(d,out):
    features,values=lex(d)
    model=train(d,features,values)
    sources={}
    target={}
    for b in corpus(d,values):
        if b.pin!=b.fam:continue
        if b.pin.startswith("BB"):sources[b.pin]=b.v
        if b.pin.startswith("BH"):target[b.pin]=b
    sources["names"]=names(d)
    got=load(out/"census.csv")
    sel=load(out/"shortlist.csv")
    allorders=list(orders())
    n=0
    for trial in range(len(sel)//32):
        for m in METHODS:
            scores={}
            for group in ("books","names"):
                cnt=[0,0,0,0]
                for s,source in sources.items():
                    if (s=="names")!=(group=="names"):continue
                    for key,dest in target.items():
                        path=[i for i,k in positions(m,stream(source,allorders[trial],m=="choice"),dest)]
                        cnt[0]+=1
                        cnt[1]+=int(len(path)>=12)
                        cnt[2]+=int(len(path)>=24)
                        n+=1
                        if not eligible(path):continue
                        cnt[3]+=1
                        words=tuple(dest.words[j]for j in path[:12])
                        scores[s,key]=score(words,model)
                c=got.pop(0)
                assert [str(trial),m,group,*map(str,cnt)]==list(c.values()),(c,cnt)
            srcs=[];dests=[]
            for slot in SLOTS:
                ok=[(-q,s,t)for (s,t),q in scores.items() if
                    (s=="names" and slot=="names") or (s!="names" and slot!="names" and
                    s not in srcs and t not in dests and (slot=="all"or slot==target[t].lang))]
                if ok:
                    q,s,t=min(ok)
                    expected=[s,t,str(-q)]
                    srcs.append(s);dests.append(t)
                else:expected=["","",""]
                r=sel.pop(0)
                assert list(r.values())==[str(trial),m,slot]+expected,(trial,r,expected)
    assert not got and not sel
    p=list(positions("sum",[5,6,4,10],target["BH00000"]))
    assert [i+1 for i,k in p]==[5,11,15,25]
    print("All",n,"combinations, denominators and winners agree.")


def main(exe):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        toy(d)
        subprocess.run([exe/"train",d],check=True)
        for threads in (1,4):
            dest=d/str(threads)
            dest.mkdir()
            subprocess.run([exe/"opening",d,dest,"10",str(threads)],check=True)
            if threads==1:
                compare(d,dest)
                check_openings(d,dest,dest)
            else:
                for f in ("shortlist.csv","census.csv"):
                    assert (d/"1"/f).read_bytes()==(dest/f).read_bytes()
        print("Single-thread and multi-thread results are identical.")


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
