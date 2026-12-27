"""Same flanks, remaining digits. The official anthology is a separate reading.
python3 -B numbered_wide.py RAW PREP BRL DOUBLE_SIDE OUT
"""
from numbered_match import books,read,write,origins,targets,search,checksum,sys,Path,W,defaultdict
from heading import anthology,letters


def official(brl):
    for i,pp,_ in anthology(brl):
        t='';e=[]
        for j,(label,line)in enumerate(pp,1):
            s=letters(line)
            if s:
                t+=s
                e.append((len(t),j,j))
        if t:yield f'BRL{i:03d}',t,e


def collect(inputs,prog,qs):
    batch=[];size=0;letters_n=0;records=0
    for h,t,e in inputs:
        batch.append((h,t,e));records+=1;size+=len(t);letters_n+=len(t)
        if size>=2400000:
            yield from search(batch,prog,qs)
            batch=[];size=0
    if batch:yield from search(batch,prog,qs)
    print(len(qs),sum(len(x)for x in qs.values()),records,letters_n,flush=True)


def run(raw,prep,brl,prog,out):
    bk=list(books(prep));qs=origins(bk,out)
    rest=defaultdict(list)
    for h,d,e,rs in bk:
        for r in rs:
            if r['full']and r['arm']=='other':
                a=r['at'];s=d[a-W:a];t=d[a:a+W]
                assert checksum(s+'|'+t)==r['sha256']
                rest[s,t].append(r)
    full=list(collect(targets(raw,bk),prog,rest))
    for x,t in rest.items():qs[x].extend(t)
    full.extend(collect(official(brl),prog,qs))
    print(len(full),flush=True)
    write(out/'numbered-extended.csv',full)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
