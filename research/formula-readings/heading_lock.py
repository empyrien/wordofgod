"""Use only 94-letter introductions to register new headings. No endings are scored.
python3 -B heading_lock.py RAW PREP ADDITIONAL_XHTML OUT
"""
from collections import defaultdict,Counter
from functools import cache
from itertools import groupby
import re,sys,random
from heading import read,letters,num,anthology,opening,paras,Path,write

SIZE=94
LIM=9
term=cache(letters)


def cuts(tokens,max_offset=None):
    # (source coordinate, word with punctuation)
    t=[];a=[];z='';last_number=''
    intro=0
    for p,w in tokens:
        n=num(w)
        # A digit run may be attached to the start or end of another token.
        for block in re.split(r'(\d+)',n):
            if not block:continue
            if block.isdecimal():
                last_number=block;continue
            v=term(block)
            if not v:continue
            if v.startswith(('ب','ه')):
                a.append((intro,p,int(last_number=='152'),int(last_number=='669')))
            last_number=''
            t.append(v);intro+=len(v)
            if max_offset and intro>=max_offset+SIZE:break
        if max_offset and intro>=max_offset+SIZE:break
    z=''.join(t)
    for offset,p,flag,other in a:
        if max_offset and offset>=max_offset:continue
        x=z[offset:offset+SIZE]
        key=opening(x)
        if key!='other':yield offset,p,flag,other,key,x


def archive(prep):
    for r in sorted(read(prep/'witness-manifest.tsv','\t'),key=lambda x:int(x['witness'])):
        v=int(r['witness'])
        if v==28:continue
        parts=[];page=0
        for k,t in enumerate(paras(Path(r['docx']))):
            s=num(t)
            z=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',s)
            if z:page=int(z[1]or z[2]);s=s[z.end():]
            for j,w in enumerate(s.split()):parts.append(((page,k,j+1),w))
        for a,(p,k,w),m,c,h,q in cuts(parts):
            yield dict(volume=v,page=p,paragraph=k,word=w,offset=a,header=m,other=c,opening=h),q
        term.cache_clear()


def inventory(raw):
    for h,g in groupby((s for s in (raw/'forms.tsv').open()if s.startswith('BH')),key=lambda s:s[:7]):
        z=((p,w)for p,s in enumerate(g)for w in s.split()[2:])
        for a,_,_,_,_,q in cuts(z,150):
            if len(q)==SIZE:yield h,a,q


def official(file):
    for i,ps,_ in anthology(file):
        z=((k,w)for k,s in ps for w in s.split())
        for a,_,_,_,_,q in cuts(z):
            if len(q)==SIZE:yield str(i),a,q


def cost(a,b):
    pe=defaultdict(int)
    for i,x in enumerate(a):pe[x]|=1<<i
    d=len(a);last=1<<(d-1)
    pv=-1;mv=0
    for y in b:
        x=pe[y]|mv
        z=(((pe[y]&pv)+pv)^pv)|pe[y]
        hp=mv|~(z|pv);hm=pv&z
        d+=int(bool(hp&last))-int(bool(hm&last))
        hp=(hp<<1)|1
        pv=(hm<<1)|~(x|hp)
        mv=hp&x
    return d


def reference(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        r=[i]
        for j,y in enumerate(b,1):r.append(min(row[j-1]+(x!=y),r[-1]+1,row[j]+1))
        row=r
    return row[-1]


def index(records):
    # One edit can spoil at most five 5-grams. Count multiplicities with
    # overcount on the safe side before the exact distance.
    refs=list(records);at=defaultdict(list)
    grams=lambda x:(x[i:i+5]for i in range(len(x)-4))
    for i,(_,_,x)in enumerate(refs):
        for g in set(grams(x)):at[g].append(i)
    @cache
    def match(q):
        if len(q)!=SIZE:return ()
        pool=Counter(i for g in grams(q)for i in at.get(g,()))
        ans={}
        for i,n in pool.items():
            if n<SIZE-4-5*LIM:continue
            h,start,s=refs[i]
            d=cost(q,s)
            if d<=LIM:ans[h]=min(ans.get(h,(LIM+1,0)),(d,start))
        return tuple(sorted((d,h,start)for h,(d,start)in ans.items()))
    return refs,match


def check(refs,match):
    rng=random.Random(27115)
    for _ in range(30):
        h,a,z=rng.choice(refs)
        q=list(z)
        for k in range(rng.randrange(10)):q[rng.randrange(len(z))]=rng.choice(z)
        q=''.join(q)
        got={t for d,t,s in match(q)}
        assert cost(q,z)==reference(q,z) and h in got
    for h,a,q in refs[:2]:
        assert {k for _,k,_ in match(q)}=={k for k,p,v in refs if cost(q,v)<=LIM}


def run(raw,prep,file,out):
    fam={r['pin']:r['family']for r in read(raw/'records.csv')}
    skip={fam[h]for h in ('BH00089','BH00178','BH00276')}
    brl={fam[r['PIN']]for r in read(raw/'catalog.csv') if 'BRL_DA' in r['Publications']and r['PIN']in fam}
    inv,select=index(inventory(raw))
    ref,off=index(official(file))
    print('inventory, official leads',len(inv),len(ref),flush=True);check(inv,select)
    brl.update(fam[h]for h,a,q in inv if off(q))
    found=[];accepted=defaultdict(list)
    for i,(m,q)in enumerate(archive(prep),1):
        hits=select(q)
        if hits:d,h,at=hits[0]
        else:d=h=at=''
        overlap=int(bool(off(q)))
        f=fam.get(h,'')
        reason=('front'if not m['page']else 'short'if len(q)!=SIZE else 'other'if m['other']
                else 'unmatched'if not hits else 'tie'if len(hits)>1 and hits[1][0]==d
                else 'prior'if f in skip else 'official'if f in brl or overlap else 'eligible')
        r=dict(id=i,**m,pin=h,family=f,cost=d,at=at,alternatives=len(hits),overlap=overlap,reason=reason)
        found.append(r)
        if reason=='eligible':accepted[f].append(r)
    locked=[]
    for f,g in sorted(accepted.items()):
        flagged=[z for z in g if z['header']]
        for variant,r in [('main',(flagged or g)[0]),('earliest',g[0])]:
            locked.append(dict(arm=variant,hits=len(g),marked=len(flagged),conflict=int(0<len(flagged)<len(g)),**r))
    print(Counter((r['header'],r['reason'])for r in found))
    print(Counter((r['arm'],r['header'])for r in locked))
    write(out/'heading-lookup.csv',found);write(out/'heading-lock.csv',locked)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
