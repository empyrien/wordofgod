"""Locate differences using the two textual witnesses, independently of readers.
python3 -B eye_differences.py RAW PUBLISHED OUT PRIVATE
No transcript or conjectures are written to the public difference tables.
"""
from eye_deck import Path,sys,html,re,read,write,originals,normalize,digest,table,Counter
from difflib import SequenceMatcher
from itertools import accumulate


def regions(a,b):
    """Two edits separated by fewer than seven equal letters count as one."""
    blocks=SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks()
    matched=sum(x.size for x in blocks)
    l=r=flank=0
    for u,v,n in blocks:
        if n and n<7:continue
        if l!=u or r!=v:yield (l,u,r,v,flank,n,matched)
        l,r,flank=u+n,v+n,n


def whole(w,start,end):
    return [j for j,(u,v)in enumerate(zip(w,w[1:]),1)if start<=u and v<=end]


def touches(w,start,end):
    return [j for j,(u,v)in enumerate(zip(w,w[1:]),1)if start<v and u<end and start<end]


def alt_text(cell):
    return html.unescape(re.sub(r'<[^>]*>',' ',cell)).strip()


def locate(w,v):
    a=''.join(w);b=''.join(v)
    x=[0]+list(accumulate(map(len,w)))
    y=[0]+list(accumulate(map(len,v)))
    for l,u,r,t,left,right,match in regions(a,b):
        first=min(range(len(x)),key=lambda i:(abs(x[i]-l),i))
        need=t-r-(u-l);full=whole(y,r,t);n=len(touches(x,l,u))
        eligible=(match*2>=len(a)and left>=15 and right>=15 and need>=12
                  and len(full)>=3 and n<=3 and 4<=first<=len(w)-4)
        yield dict(first=l+1,last=u,start=r+1,end=t,left=left,right=right,
                   inventory_words=n,complete_words=len(full),extra=need,
                   match=match,after=first,eligible=int(eligible))


def compare(raw,book,out,local):
    # Deliberately do not read reader labels or calls.
    q={r['pin']:r for r in read(out/'eye-coverage.csv')if r['status']in ('test','pilot')}
    def item(h,p):return h in q and p==(2 if h=='BB00615'else int(q[h]['longest']))
    ref={h:list(map(normalize,w))for h,p,w in originals(raw)if item(h,p)}
    assert len(ref)==len(q)
    rows=[];diff=[];details=[]
    for j,h,z in table(book):
        if h not in q:continue
        w=ref[h];a=''.join(w)
        source=alt_text(z[1]);v=[t for t in map(normalize,source.split())if t]
        b=''.join(v)
        flag=q[h]['status']
        test=list(locate(w,v))
        count=sum(r['eligible']for r in test)
        same=sum(k.size for k in SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks())
        rows.append(dict(pin=h,source_row=j,status=flag,p=2 if flag=='pilot'else q[h]['longest'],
            n=len(w),m=len(v),inventory=len(a),source=len(b),equal=same,
            overlap=round(same/len(a),6),differences=len(test),sites=count,sha256=digest(b)))
        for r in test:
            diff.append(dict(pin=h,source_row=j,**r))
            if r['extra']>=12:
                i=r['after'];l=r['start']-1;t=r['end']
                details.append(dict(pin=h,source_row=j,**r,location=' '.join(w[max(0,i-5):i])+
                     ' | '+' '.join(w[i:i+7]),earlier=b[max(0,l-20):l]+' ['+b[l:t]+'] '+b[t:t+20]))
    assert set(q)=={r['pin']for r in rows}
    write(out/'eye-compared.csv',rows);write(out/'eye-differences.csv',diff)
    if details:write(local/'eye-disputed.csv',details)
    print(Counter((r['status'],r['sites'])for r in rows))


def test():
    w=('abcd efgh ijkl mnop qrst uvwx yzab cdef').split()
    v=w[:4]+['1111','2222','3333']+w[4:]
    a,=locate(w,v)
    assert (a['after'],a['eligible'],a['complete_words'],a['extra'])==(4,1,3,12)
    assert not list(locate(w,w))
    assert not any(r['eligible'] for r in locate(w,['1111','2222','3333']+w))
    assert not any(r['eligible'] for r in locate(w,w+['1111','2222','3333']))
    assert not any(r['eligible'] for r in locate(w,w[:4]+['abcdefghijklmno']+w[4:]))
    assert len(list(regions('1234567890','10abc23456zz7890')))==1


if __name__=='__main__':
    test()
    if len(sys.argv)>1:compare(*map(Path,sys.argv[1:]))
