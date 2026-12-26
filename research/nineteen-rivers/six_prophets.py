"""The two columns of the comparison and maximal common substrings of the prayer.
python3 -B six_prophets.py RAW PREP OLDER_TSV OUT [QURAN_JSON]
"""
from short_promise import all_books,fold,write,re,Path,sys,Counter,defaultdict
from positions import raw_text
from bisect import bisect_right,bisect_left
from itertools import accumulate

ID='BB00023'
P=35
NAMES=['ادم','نوح','ابراهيم ابرهيم ابرهم ابراهم','موسي موسا','عيسي عيسا','محمد']
STAGES=['نطفه','علقه','مضغه','عظام استخوانها استخوان','لحم','روح']
ALT='مضعه'


def lex(src):
    return {p+q+t+r:i for i,z in enumerate(src,1) for t in z.split()
            for p in ('','و','ف') for q in ('','ب','ل') for r in ('','ا')}


PRE=lex(NAMES)
LAT=lex([' '.join(y+x for y in ('','ال') for x in z.split())for z in STAGES])
EXT=lex([' '.join(y+x for y in ('','ال') for x in (z+(' '+ALT if i==2 else '')).split())
         for i,z in enumerate(STAGES)])


def chains(steps,link,maximum):
    """Maximal consecutive ranks from every possible first item, shortest continuation.
    One event consists of start, end and rank. A label can only consume one event.
    """
    for j,(x,y,k) in enumerate(steps):
        run=[(x,y,k)]
        for i in range(j+1,len(steps)):
            t,u,s=steps[i]
            if t-x>maximum:break
            if s==run[-1][2]+1 and t>run[-1][1] and u-x<=maximum:run.append((t,u,s))
        if len(run)>=link:yield run


def together(a,b,d):
    steps=[]
    z=[i for i,k in b]
    for x,k in a:
        lo=bisect_right(z,x)
        for y,v in b[lo:bisect_right(z,x+d)]:
            if v==k:
                steps.append((x,y,k))
                break
    return steps


def pairs(w,ref,m,rows):
    ns=[(i,PRE[t])for i,t in enumerate(w)if t in PRE]
    body=[(i,EXT[t])for i,t in enumerate(w)if t in EXT]
    if len(ns)<4 and len(body)<4:return
    cols=[('names',[(x,x,k) for x,k in ns],6),('body',[(x,x,k)for x,k in body],6),
          ('normal',together(ns,body,12),4),('reverse',together(body,ns,12),4)]
    for kind,obs,min_n in cols:
        for r in chains(obs,min_n,320):
            x=r[0][0];y=r[-1][1]
            rows['chains'].append(dict(**m,kind=kind,start=ref(x),end=ref(y),span=y-x,
                stages=''.join(str(z)for a,b,z in r),
                from_word=' '.join(str(a+1) for a,b,z in r),to_word=' '.join(str(b+1)for a,b,z in r),
                strict=int(all((kind=='names' or w[b if kind=='normal' else a] in LAT)
                               for a,b,z in r))))
    # Minimal spans covering four different names and four different stages.
    last=[{},{}];prev=-1
    for j,c,k in sorted((i,c,k)for c,rr in enumerate((ns,body))for i,k in rr):
        last[c][k]=j
        if min(map(len,last))<4:continue
        lo=min(sorted(a.values())[-4] for a in last)
        if lo<=prev:continue
        prev=lo
        if j-lo>320:continue
        rows['wide'].append(dict(**m,first=ref(lo),end=ref(j),word=lo+1,span=j-lo,
           names=''.join(str(v) for a,v in ns if lo<=a<=j),
           stages=''.join(str(v)for a,v in body if lo<=a<=j)))


def frame(raw):
    words=raw_text(raw,ID)
    return {label:''.join(fold(t) for i in (k,k+1) for t in words[i]).replace('ة','ه')
            for k,label in [(148,'before'),(150,'prayer'),(152,'after')]}


def parallel(s,t):
    """Every >=35 character match includes at least one whole 17-letter tile."""
    step=P//2
    seen=set()
    for j in range(0,len(s)-step+1,step):
        z=s[j:j+step]
        k=t.find(z)
        while k!=-1:
            a=j;b=k;end=j+step
            while a and b and s[a-1]==t[b-1]:a-=1;b-=1
            while end<len(s) and b+end-a<len(t) and s[end]==t[b+end-a]:end+=1
            if end-a>=P and (a,b) not in seen:
                yield a,b,end-a
                seen.add((a,b))
            k=t.find(z,k+1)


def study(raw,prep,old,out,q=Path('.work/quran.json')):
    key=frame(raw);rows=defaultdict(list)
    print({k:len(x)for k,x in key.items()})
    for base,w,ref in all_books(raw,prep,old,q):
        w=[x.replace('ة','ه') for x in w]
        info={k:base[k]for k in ('author','work','family')}
        pairs(w,ref,info,rows)
        if info['work']==ID:continue
        text=''.join(w)
        for tag,s in key.items():
            spans=list(parallel(s,text))
            if not spans:continue
            edge=list(accumulate(map(len,w),initial=0))
            for a,b,n in spans:
                j=bisect_right(edge,b)-1;u=bisect_left(edge,b+n)-1
                rows['prayer'].append(dict(**info,part=tag,source=a+1,letters=n,
                     start=ref(j),end=ref(u),word=j+1,offset=b-edge[j]))
    for k,r in rows.items():
        write(out/('prophets-'+k+'.csv'),' '.join(r[0]),r)
        print(k,len(r),Counter((z['author'],z.get('part',z.get('kind',''))) for z in r))


if __name__=='__main__':study(*map(Path,sys.argv[1:]))
