"""Search for shared subject order using only positions and small closed lexicons."""
import sys,re,json
from pathlib import Path
from collections import Counter
from functools import lru_cache
from bisect import bisect_right
from between import HERE,records,normalize,paragraphs,positions,tokens
from prayers import endings,LISTS
TOPICS=['موت مرگ','قبر قبور گور','مساءلة مسالة سؤال سئوال سوال سائلين سؤالين منكر نكير يسئل يسال بازخواست پرسش',
        'بعث يبعث مبعوث قيامت','نشور نشر','صراط پل','ميزان ترازو','حساب محاسبه يحاسبكم','كتاب نامه','جنة جنه جنت بهشت','نار جهنم دوزخ اتش','ساعة ساعه ساعت']
LEX={s:i for i,x in enumerate(TOPICS) for s in x.split()}
ORDERS=[[0,1,2,3,5,6,7,8,9,10,11],[0,2,1,3,4,5,6,7,8,9,10,11],[0,2,1,3,7,9,10,11]]
ENDS=[LISTS[2][:3]+x.split() for x in ('خاضعون خاشعون حامدون','خاشعون خاضعون حامدون')]+[LISTS[2],LISTS[4]]
@lru_cache(maxsize=None)
def tag(w):
    for u in (w,w[1:] if w[0] in 'وفبكل' else w):
        for x in (u,u.removeprefix('ال')):
            if x in LEX:return LEX[x]
    if w.startswith('لل'):return LEX.get(w[2:])
def lcs(seq,pattern):
    d=[0]*(1+len(pattern))
    for t in seq:
        a=d[:]
        for i,p in enumerate(pattern,1):
            d[i]=max(a[i],d[i-1],a[i-1]+int(t==p))
    return d[-1]
def select(terms):
    ranges=[]
    for a,(i,topic) in enumerate(terms):
        seen=set()
        for b in range(a,len(terms)):
            j,t=terms[b]
            if j-i>=250:break
            if t not in seen:
                seen.add(t)
                if len(seen)>=6:ranges.append((-len(seen),j-i,i,a,b))
    taken=set()
    for n,span,i,a,b in sorted(ranges):
        if any(v in taken for v in range(a,b+1)):continue
        taken.update(range(a,b+1))
        seq=[t for j,t in terms[a:b+1]]
        yield a,b,[-n,*[lcs(seq,x) for x in ORDERS]]
def match_all(terms):
    for h,pattern in enumerate(ORDERS):
        for i,(pos,t) in enumerate(terms):
            if t!=pattern[0]:continue
            ids=[pos]
            for j in range(i+1,len(terms)):
                a,b=terms[j]
                if a-pos>=250 or (h==0 and b==4):break
                if b==pattern[len(ids)]:
                    ids.append(a)
                    if len(ids)==len(pattern):
                        yield h,ids
                        break
def extended(e):
    for a,b,c in zip(e,e[1:],e[2:]):
        if [a[1],b[1],c[1]]==LISTS[2][:3] and max(b[0]-a[0],c[0]-b[0])<=15:yield [a[0],b[0],c[0]]
def follow(e,start,seq):
    for j,x in e:
        if j<=start:continue
        if j-start>15:break
        if x==seq[0]:
            if len(seq)==1:yield [j]
            else:
                for ids in follow(e,j,seq[1:]):yield [j]+ids
def main(f):
    out=dict(topics=TOPICS,orders=ORDERS,endings=ENDS,windows=[],full=[],cues=[],trios=[],six=[])
    ed=sorted(set(sum(ENDS,[])))
    for k,m,b in records(f):
        off=[];w=[]
        for p,s in enumerate(paragraphs(b),1):
            off.append(len(w));a=normalize(s);w.extend(a.split())
            if re.search('عديل[هة]',a):out['cues'].append([k,p,'adila'])
            if re.search('اصو?ل',a) and re.search('فرو?ع',a):
                if re.search('خمس|پنج',a) and re.search('ست|شش',a):out['cues'].append([k,p,'roots'])
            if re.search('سنه|سنة|حول|سال|اعوام|سنين',a):
                t=list(tokens(s));d=positions(t)
                y=[j for j,x in enumerate(t) if re.fullmatch('[وبفل]?(ال)?(عام|اعوام|سنة|سنه|سنين|حول|سال|سالا|سالگي)',x)]
                for i in d.get('11',[]):
                    if any(abs(i-j)<=4 for j in y):out['cues'].append([k,p,'year',i+1])
        def loc(i):
            p=bisect_right(off,i)
            return [p,i-off[p-1]+1]
        terms=[(i,tag(x)) for i,x in enumerate(w) if tag(x) is not None]
        for a,b,stats in select(terms):
            out['windows'].append([k,*stats,[loc(i)+[t] for i,t in terms[a:b+1]]])
        for h,ids in match_all(terms):out['full'].append([k,h,[loc(i) for i in ids]])
        e=endings(w,ed)
        for trio in extended(e):out['trios'].append([k,[loc(i) for i in trio]])
        for h,seq in enumerate(ENDS):
            for j,x in e:
                if x!=seq[0]:continue
                for ids in follow(e,j,seq[1:]):
                    out['six'].append([k,h,[loc(i) for i in [j]+ids]])
    for key in ('windows','full','cues','trios','six'):out[key].sort()
    return out
if __name__=='__main__':
    assert lcs([1,3,2,4],[1,2,3,4])==3
    assert tag('والحساب')==7 and tag('والنار')==10 and tag('موت')==0
    assert list(match_all(list(enumerate(ORDERS[0]))))[0][0]==0
    assert not list(match_all(list(enumerate(ORDERS[0][:4]+[4]+ORDERS[0][4:]))))
    d=main(Path(sys.argv[1]))
    p=HERE/'orders.json'
    data=json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n'
    if '--create' in sys.argv:
        with p.open('x') as stream:stream.write(data)
    else:assert data==p.read_text()
    print(Counter((r[0][:2],r[1]) for r in d['windows']),len(d['full']))
    print('cues',len(d['cues']),d['cues'][:32])
    print('trios',len(d['trios']),'six',d['six'][:12])
