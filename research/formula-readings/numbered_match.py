"""Locate the corresponding writing without telling the comparator the number.
python3 -B numbered_match.py RAW PREP DOUBLE_SIDE OUT
"""
from numbered_names import books,W,read,write,Path,sys,Counter,defaultdict
from postal import inventory
from itertools import accumulate,groupby
from bisect import bisect_right
from hashlib import sha256
import subprocess


def checksum(x):return sha256(x.encode()).hexdigest()


def origins(allbooks,out):
    rows=[x for h,d,e,rs in allbooks for x in rs]
    frozen=read(out/'numbered-sites.csv')
    assert [{k:str(v)for k,v in r.items()}for r in rows]==frozen
    refs=defaultdict(list)
    for h,d,e,rs in allbooks:
        for r in rs:
            if not r['full']or r['arm']=='other':continue
            a=r['at'];s=d[a-W:a];t=d[a:a+W]
            assert checksum(s+'|'+t)==r['sha256']
            refs[s,t].append(r)
    return refs


def targets(raw,allbooks):
    for h,d,e,rs in allbooks:yield h,d,e
    for h,ps in inventory(raw):
        if not h.startswith('BH')or not ps:continue
        ends=accumulate(len(z)for _,_,z in ps)
        yield h,''.join(z for _,_,z in ps),[(j,p,k)for j,(p,k,z)in zip(ends,ps)]


def best(cells):
    # Merge neighbouring candidate ends for one occurrence. Keep all ties.
    cluster=[];end=-1000
    for x in sorted(cells):
        if x[0]-end>24 and cluster:
            yield from ties(cluster);cluster=[]
        end=x[0];cluster.append(x)
    if cluster:yield from ties(cluster)


def ties(cluster):
    least=min(c+d for a,b,c,d in cluster)
    keep=[c for c in cluster if c[2]+c[3]==least]
    for t in keep:yield *t,len(keep),len(cluster)


def search(block,program,refs):
    q=list(refs)
    items={h:(t,e)for h,t,e in block}
    syms=sorted(set(''.join(a+b for a,b in q)+''.join(t for h,t,e in block)))
    assert len(syms)<=93
    tr=str.maketrans(''.join(syms),''.join(chr(i+33)for i in range(len(syms))))
    text=str(len(q))+'\n'+''.join(a.translate(tr)+' '+b.translate(tr)+'\n'for a,b in q)
    text+=''.join(h+' '+t.translate(tr)+'\n' for h,t,e in block)
    out=subprocess.run([str(program.resolve())],input=text,capture_output=True,text=True,check=True).stdout
    rows=(l.split()for l in out.splitlines())
    for (h,k),g in groupby(rows,lambda l:tuple(l[:2])):
        t,e=items[h]
        cells=[tuple(map(int,z[2:]))for z in g]
        for r in refs[q[int(k)]]:
            if r['volume']==h:continue
            for i,j,u,v,ties,n in best(cells):
                a=bisect_right(e,(i,10**10))
                b=bisect_right(e,(max(i,j-1),10**10))
                yield dict(id=r['id'],target=h,first=e[a][1],start_para=e[a][2],
                           last=e[b][1],end_para=e[b][2],a=i,b=j,dl=u,dr=v,
                           ties=ties,options=n,length=j-i,sha256=checksum(t[i:j]))


def run(raw,prep,program,out):
    allbooks=list(books(prep))
    refs=origins(allbooks,out)
    hits=[];size=0;batch=[];total=0;words=0
    for h,t,e in targets(raw,allbooks):
        total+=1;words+=len(t);size+=len(t);batch.append((h,t,e))
        if size>=1200000:
            hits.extend(search(batch,program,refs));batch=[];size=0
    if batch:hits.extend(search(batch,program,refs))
    print(len(refs),sum(map(len,refs.values())),total,words,len(hits))
    write(out/'numbered-locations.csv',hits)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
