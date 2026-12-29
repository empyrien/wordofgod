"""Find independent openings before checking the written name.
python3 -B numbered_body.py RAW PREP BRL PAGE_SEEK OUT
"""
from numbered_wide import books,official,targets,read,write,sys,Path,letters,checksum
from numbered_score import COD,CLO,groups,total
from itertools import chain,islice
from collections import defaultdict
from bisect import bisect_right
from postal import seek


def formulate(bk):
    qs=[]
    for h,t,e,rows in bk:
        for r in rows:
            if r['arm']!='primary':continue
            i=r['at']
            for k in range(61):
                if k and not t.startswith(('بسم','هوال','يا','اللهم','الهي'),i+k):continue
                s=t[i+k:i+k+100]
                if len(s)<100:break
                qs.append((r,k,s))
                if k or s.startswith(('بسم','هوال','يا','اللهم','الهي')):break
    return qs


def result(h,t,e,r,k,s,d,a,b):
    p=bisect_right(e,(a,10**10))
    u=bisect_right(e,(b-1,10**10))
    return dict(id=r['id'],skip=k,target=h,first=e[p][1],start_para=e[p][2],last=e[u][1],
                end_para=e[u][2],a=a,b=b,edits=d,accepted=int(d<=15),sha256=checksum(s))


def compare(it,prog,qs):
    failures={}
    for block in iter(lambda:list(islice(it,120)),[]):
        ans=seek(prog,[t for _,t,_ in block],[s for r,k,s in qs])
        for h,t,e in block:
            for r,k,s in qs:
                hits=next(ans)
                if r['volume']==h:continue
                for lo,hi,d,a,b in hits:
                    if d<=15:
                        yield result(h,t,e,r,k,s,d,a,b)
                    elif d<failures.get((r['id'],k),{}).get('edits',101):
                        failures[r['id'],k]=result(h,t,e,r,k,s,d,a,b)
        assert next(ans,None)is None
    yield from failures.values()


def run(raw,prep,brl,prog,out):
    bk=list(books(prep));qs=formulate(bk)
    rs=list(compare(chain(targets(raw,bk),official(brl)),prog,qs))
    write(out/'numbered-bodies.csv',rs)
    print(len(qs),len(rs))
    for r,k,s in qs:
        good=[x for x in rs if x['id']==r['id']and x['skip']==k and x['accepted']]
        print(r['id'],k,len(good),[(x['target'],x['first'],x['edits'])for x in good][:5])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
