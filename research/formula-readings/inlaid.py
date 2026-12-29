"""Predict two readings before using a second copy.
python3 -B inlaid.py RAW PREP OUT [PRIVATE]
"""
from heading import letters,Path,read,write,sys,Counter,defaultdict
from numbered_names import books
from collections import deque
from hashlib import sha256

FIXED=set(map(letters,('الحمد لله رب العالمين','علی کل شیء قدیر','الله المهیمن القیوم')))
mark=lambda s:sha256(s.encode()).hexdigest() if s else ''


def learned(raw):
    main={h for s in (raw/'records.tsv').open()if (h:=s.split(' ',1)[0]).startswith('BH')and s.split(' ',2)[1]==h}
    ends={k:deque(maxlen=2)for k in main}
    for s in (raw/'forms.tsv').open():
        if s[:7]not in main:continue
        h,p,*w=s.split()
        xs=list(filter(None,map(letters,w)))
        if xs:ends[h].append(xs)
    freq=Counter()
    for h,rows in ends.items():
        seen=set()
        for w in rows:
            for k in range(3,len(w)+1):
                u=''.join(w[-k:])
                if len(u)>40:break
                if len(u)>=12:seen.add(u)
        freq.update(seen)
    return {s:n for s,n in freq.items()if n>=6}


def build(words):
    d=defaultdict(list)
    for s in sorted(words):
        for stop in ('','ه'):
            d[(s+stop)[-4:]].append((s,stop))
    return d


def find(x,idx):
    whole=0;cuts=[]
    for s,stop in idx.get(x[-4:],[]):
        z=x[:-1]if stop else x
        if z.endswith(s):whole=max(whole,len(s))
        for k in range(4,len(s)-3):
            if not z.endswith(s[-k:]):break
            left=z[:-k]
            for n in range(4,min(38,len(left)-len(s)+k)+1):
                if left.endswith(s[:-k],0,len(left)-n):
                    cuts.append((-len(s),n,s,left[-n:],k,len(stop)))
    if not cuts or -min(cuts)[0]<=whole:return ('whole'if whole else 'none',whole,())
    best=min(cuts)[:2];opt=[t for t in cuts if t[:2]==best]
    if len(set((s,m) for _,_,s,m,k,h in opt))!=1:return 'tied',whole,()
    return 'candidate',whole,min(opt)[2:]


def known(out):
    exposed=defaultdict(set)
    ss={r['id']:r for r in read(out/'numbered-sites.csv')}
    for r in read(out/'bare-figures.csv'):
        if r['src']!='152'or r['status']!='no digits'or not r['target'].isdecimal():continue
        s=ss[r['id']]
        exposed[s['volume']].add(int(s['at']))
        exposed[r['target']].add(int(r['at']))
    return exposed


def run(raw,prep,out,private=None):
    f=learned(raw)
    print(len(f),{s:f.get(s)for s in sorted(FIXED)})
    ii={label:build(m) for label,m in [('all',set(f)|FIXED),('learnt',set(f)),('short',FIXED)]}
    exposed=known(out)
    hits=[];counts=Counter();detail=[]
    for v,d,e,rows in books(prep):
        for r in rows:
            x=r['at']
            for role,a in ([('152',x),('before',x-80),('after',x+80)]if r['value']==152 else [('other',x)]):
                if a<0 or a>len(d):continue
                pre=d[max(0,a-80):a]
                for tag,idx in ii.items():
                    state,full,opt=find(pre,idx)
                    counts[tag,role,state]+=1
                    if state!='candidate':continue
                    s,m,k,stop=opt
                    site=dict(id=r['id'],page=r['page'],at=a,arm=tag,role=role,value=r['value'],
                        exposed=int(any(abs(a-b)<=60 for b in exposed[v])),length=len(s),removed=len(m),right=k,stop=stop,
                        alternative=full,support=f.get(s,0),previous=int(s in FIXED),formula=mark(s),other=mark(m))
                    hits.append(site)
                    detail.append(dict(**site,prayer=s,aside=m,following=d[a:a+42]))
                    assert pre[-len(s)-len(m)-stop:]==s[:-k]+m+s[-k:]+('ه'if stop else '')
    total=[]
    for tag,role in sorted({z[:2]for z in counts}):
        row={s:counts[tag,role,s]for s in ['candidate','whole','none','tied']}
        total.append(dict(arm=tag,role=role,n=sum(row.values()),**row))
    write(out/'inlaid-hits.csv',hits)
    write(out/'inlaid-totals.csv',total)
    if private:write(private,detail)
    for t in total:print(*t.values())


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
