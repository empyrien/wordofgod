"""A marked example of interleaving. See interleaved-plan.md.
python3 -B interleaved.py DOWNLOADED NEW_PROCESSED NEW_OUTPUT
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from fractions import Fraction
import csv,re,sys,json,unicodedata
from shorter import put

FILES={"lumah":"aed79ce0ebc0720ae18e5f0dd0577efd58ba29158e7845481291f4f2077164e6",
"rawdaS":"e67a49871267fa299ce2211d8f82d8dc409c73267f7d6beeca0a20d44aa8df08",
"rawdaZ":"a309bfed26587848734386b16c8e4008ad74e16291e90303323a85012e3160b5"}
B=300;START=306;NEXT=2059
PAGE=re.compile(r"PageV[0-9]+P[0-9]+|ms[0-9]+")
ALIF=str.maketrans("أإآٱىی","اااايي")


def clean(s):
    r=unicodedata.normalize("NFKC",PAGE.sub(" ",s)).translate(ALIF)
    new=[]
    for c in r:
        if c=="ـ" or unicodedata.category(c).startswith("M"):continue
        if c in "()" or ("\u0600"<=c<="\u06ff" and c.isalpha()):new.append(c)
        else:new.append(" ")
    return "".join(new)


def read(base,name):
    blob=(base/name).read_bytes()
    assert sha256(blob).hexdigest()==FILES[name]
    lines=blob.decode("utf-8-sig").splitlines()
    j=lines.index("#META#Header#End#")
    return [(i,clean(s))for i,s in enumerate(lines,1)if i>j+1]


def flatten(lines):
    return [(s,n,j)for n,line in lines for j,s in enumerate(re.findall("[^ ()]+",line),1)]


def annotated(lines):
    # No judgement about the scope of a broken mark. Only a literal left
    # bracket followed by a right bracket with no intermediate mark counts.
    words=[];loc=[];kept=[];left=None;stats=Counter()
    for n,line in lines:
        j=0
        for t in re.findall(r"[()]|[^ ()]+",line):
            if t=="(":
                if left is not None:stats["restarted"]+=1
                left=len(words)
            elif t==")":
                if left is None:stats["unopened"]+=1;continue
                stats["closed"]+=1
                kept[left:]=[True]*(len(words)-left)
                left=None
            else:
                j+=1;words.append(t);loc.append((n,j));kept.append(False)
    stats["unclosed"]=int(left is not None)
    return words,loc,kept,dict(stats)


def six(prefix,offset):
    return prefix[offset:offset+6]


def evaluation(words,m,table):
    # A six-word stretch must omit at least one intervening word.
    pick=[j for j,b in enumerate(m) if b]
    for a in range(B):
        split=0
        while split<len(pick) and pick[split]+a<B:split+=1
        pos=[j+a-B for j in pick[split:]]+[j+a for j in pick[:split]]
        seq=tuple(words[j]for j in pos)
        opportunities=0;hits=0;details=[]
        for j in range(len(pos)-5):
            if pos[j+5]==pos[j]+5:continue
            opportunities+=1
            parents=table.get(six(seq,j))
            if parents:
                hits+=1
                if a==0:details.append((j,pos[j:j+6],parents))
        yield a,opportunities,hits,details


def verify():
    a=annotated([(1,clean(" ( ويجب تغسيل كل ) ميت ( مسلم أو بحكمه ) "))])
    assert a[0]==["ويجب","تغسيل","كل","ميت","مسلم","او","بحكمه"]
    assert a[2]==[True]*3+[False]+[True]*3
    words=a[0]+["-"]*(B-7);mask=a[2]+[False]*(B-7)
    table={tuple(s for s,t in zip(words,mask)if t):[1]}
    v=list(evaluation(words,mask,table))
    assert v[0][:3]==(0,1,1)
    # A separate implementation checks every rotation on an uneven mask.
    f=[str(j%11) for j in range(B)];g=[j%8 in (0,1,2,4,7) for j in range(B)]
    vals=[v for v,k in zip(f,g)if k]
    m={tuple(vals[i:i+6]):[i]for i in range(0,120,7)}
    for t,opp,h,_ in evaluation(f,g,m):
        idx=[j for j in range(B) if g[(j-t)%B]]
        target=[tuple(f[j]for j in idx[q:q+6])for q in range(len(idx)-5)if idx[q+5]-idx[q]>5]
        assert (opp,h)==(len(target),sum(k in m for k in target))


def calc(base,proc,out):
    verify()
    proc.mkdir();out.mkdir()
    setup=[]
    for name in FILES:
        text=read(base,name)
        pretty="\n".join(" ".join(re.findall("[^ ()]+",s))for n,s in text)+"\n"
        f=proc/(name+".txt")
        f.write_text(pretty,encoding="utf-8")
        setup.append(dict(name=f.name,raw=FILES[name],first=text[0][0],lines=len(text),
                          words=len(pretty.split()),output=sha256(f.read_bytes()).hexdigest()))
        if name=="lumah":original=flatten(text)
    put(out,"sources",setup)
    table=defaultdict(list)
    for j in range(len(original)-5):
        table[tuple(z[0]for z in original[j:j+6])].append(j)
    vals,where,mask,gaps=annotated([(n,s)for n,s in text if n>=START])
    assert where[0][0]==START and vals[:2]==["كتاب","الطهارة"]
    assert "الصلاة"in [v for v,(n,j)in zip(vals,where)if n==NEXT]
    print("Grouping",gaps,len(vals),sum(mask),len(vals)%B,flush=True)
    (out/"boundaries.json").write_text(json.dumps(dict(unbalanced=gaps,words=len(vals),
          marked=sum(mask),trailing=len(vals)%B,first=START,next=NEXT),sort_keys=True,indent=2)+"\n")
    d=defaultdict(lambda:[[0,0]for _ in range(B)])
    blocks=[];matches=[]
    for b in range(0,len(vals)-B+1,B):
        start=where[b][0];end=where[b+B-1][0]
        key="first"if end<NEXT else "rest"if start>=NEXT else "straddles"
        sel=mask[b:b+B]
        data=list(evaluation(vals[b:b+B],sel,table))
        for a,k,h,t in data:
            d[key][a][0]+=k;d[key][a][1]+=h
        _,op,count,detail=data[0]
        hi=max(h for a,k,h,t in data[1:])
        total=sum(h for a,k,h,t in data[1:])
        blocks.append(dict(part=key,block=b//B+1,word=b+1,first=start,last=end,kept=sum(sel),testable=op,
            matches=count,shift_mean=total/(B-1),shift_max=hi,over_mean=int((B-1)*count>total),
            over_max=int(count>hi),tied_max=int(count==hi)))
        for ord_,ids,origins in detail:
            line=lambda p:".".join(map(str,p))
            matches.append(dict(part=key,block=b//B+1,rank=ord_+1,gaps=ids[-1]-ids[0]-5,
                 positions=" ".join(str(b+i+1)for i in ids),
                 readings=" ".join(line(where[b+i])for i in ids),
                 base_words=" ".join(str(j+1)for j in origins),
                 base_lines=" ".join(line(original[j][1:])for j in origins)))
    put(out,"blocks",blocks);put(out,"found",matches)
    agg=[];tally=[]
    for label,c in sorted(d.items()):
        for a,(o,h)in enumerate(c):
            agg.append(dict(part=label,shift=a,opportunities=o,hits=h,share=h/o if o else ""))
        part=[x for x in blocks if x["part"]==label]
        ob=c[0][1];op=c[0][0];cs=[h for o,h in c[1:]]
        tally.append(dict(part=label,blocks=len(part),opportunities=op,hits=ob,proportion=ob/op if op else "",
            mean=sum(cs)/(B-1),maximum=max(cs),shift_proportion=sum(cs)/sum(o for o,h in c[1:])if sum(o for o,h in c[1:])else "",
            equal_or_greater=sum(h>=ob for h in cs),usable=sum(bool(v["testable"])for v in part),
            helped=sum(v["over_mean"]for v in part),above_all=sum(v["over_max"]for v in part)))
        print(tally[-1])
    put(out,"rotations",agg);put(out,"result",tally)


if __name__=="__main__":
    if len(sys.argv)==1:verify()
    else:calc(*map(Path,sys.argv[1:]))
