"""Find dispersed whole-word sequences spelled elsewhere in their own text."""
from read import Path,sys,json,records,normalize,paragraphs,series,letters,MIN,Counter,defaultdict,sum_lists
from itertools import groupby


def sources(ps):
    for marker,side,terms in series(ps):
        for mode,s in letters(terms):
            pos=[(i+1,) for i,w in terms]
            yield marker,side,mode,s,pos
            if not any(a==b for a,b in zip(s,s[1:])):
                continue
            groups=[(c,tuple(terms[j][0]+1 for j,_ in group)) for c,group in groupby(enumerate(s),key=lambda a:a[1])]
            yield marker,side,mode+"-collapsed","".join(c for c,p in groups),[p for c,p in groups]


def destinations(ps):
    w=sum_lists(ps)
    for size in (1,2,3):
        where=defaultdict(list)
        for j,key in enumerate(zip(*(w[t:] for t in range(size)))):
            where[key].append(j)
        for key,loc in where.items():
            if len(loc)<3:continue
            yield " ".join(key),"after",[j+size if j+size<len(w) else -1 for j in loc]
            yield " ".join(key),"before",[j-1 for j in loc]
    if len(ps)<3:return
    for t in (0,1,-2,-1):
        n=0
        ix=[]
        for row in ps:
            ix.append(n+t%len(row) if -len(row)<=t<len(row) else -1)
            n+=len(row)
        yield "¶",str(t),ix


def find(pin,ps,count):
    ix=defaultdict(list)
    words=sum_lists(ps)
    for m,d,name,s,pos in sources(ps):
        starts=len(s)+1-MIN
        if starts<=0:continue
        count["sources"]+=1
        count["candidate_starts"]+=starts
        for i in range(starts):
            first=s[i:i+MIN]
            if "-" not in first:ix[first].append((m,d,name,s,pos,i))
    if not ix:return
    count["searchable"]+=1
    for key,side,indices in destinations(ps):
        count["lists"]+=1
        for j in range(len(indices)-2):
            prefix=""
            for u in range(j,len(indices)):
                t=indices[u]
                if t<0 or len(words[t])<2:break
                prefix+=words[t]
                if len(prefix)>=MIN:break
            if len(prefix)<MIN:continue
            count["list_starts"]+=1
            candidates=ix.get(prefix[:MIN],())
            if not candidates:continue
            seen=set(prefix)
            while len(seen)<7 and u+1<len(indices):
                u+=1
                t=indices[u]
                if t<0 or len(words[t])<2:break
                prefix+=words[t]
                seen.update(words[t])
            if len(seen)<7:continue
            for m,d,name,s,pos,i in candidates:
                if not s.startswith(prefix,i):continue
                best=None
                length=0
                used=set()
                target=set()
                for u in range(j,len(indices)):
                    t=indices[u]
                    if t<0 or len(words[t])<2 or not s.startswith(words[t],i+length):break
                    target.add(t+1)
                    for locs in pos[i+length:i+length+len(words[t])]:
                        used.update(locs)
                    if not target.isdisjoint(used):break
                    length+=len(words[t])
                    if length>=MIN and u>=j+2 and len(set(s[i:i+length]))>=7:
                        best=dict(pin=pin,read=[m,d,name],read_locations=pos[i:i+length],
                                  target=[key,side],target_locations=[p+1 for p in indices[j:u+1]],
                                  phrase=" ".join(words[p] for p in indices[j:u+1]),length=length)
                if best:yield best


if __name__=="__main__":
    data={}
    for author in ("BB","BH"):
        count=Counter()
        hits=[]
        for pin,_,raw in records(Path(sys.argv[1]),author):
            count["records"]+=1
            ps=[normalize(s).split() for s in paragraphs(raw)]
            hits.extend(find(pin,ps,count))
        print(author,count,len(hits),Counter(x["pin"] for x in hits).most_common(15),flush=True)
        if author=="BB":
            assert any(x["pin"]=="BB00038" and x["phrase"]=="فرد حي قيوم حكم عدل قدوس" for x in hits)
        data[author]=dict(counts=count,hits=hits)
    buf=json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n"
    f=Path(__file__).with_suffix(".json")
    if "--create" in sys.argv:
        with f.open("x",encoding="utf8") as dest:dest.write(buf)
    else:assert f.read_text()==buf
