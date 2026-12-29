"""Literal searches for identifying a packet and a notice. See mail-plan.md.
python3 -B mail.py RAW OUT PRIVATE
"""
import itertools,json,re,sys
from hashlib import sha256
from collections import Counter
from functools import cache
from bisect import bisect_left,bisect_right
from pathlib import Path
from food import books,write,norm

IMG={'E':('شرق',),'W':('غرب',),'P':('عمود','ستون'),'L':('نور',),'F':('شعل','نار','اتش')}
QUERIES=['EPF','WPF','EPL','WPL','EWPF','EWPL','EWPLF']
neg=re.compile(r'^[وف]?(?:ما|لم|لما)$')
pivot=re.compile(r'^[وف]?الي$')
TABLET=('لوح','الواح','كتاب')
PRIOR=['من قبل','از قبل','پيش','سابق','نازل شده بود']
CURRENT=['حال','حالا','اكنون','اين حين']
SEND=('ارسل','ارسال','فرست','بعث','انفذ')
REVEAL=('نزل','نازل','نزول','انزل')
NAME=re.compile('رضا[ءي]?قو?لي(?:خان)?')
CAP=re.compile('لوحا?(?:ال)?اعظم(?:ال)?معهود')
HASH=lambda s:sha256(s.encode()).hexdigest()

def covers(text):
    # Minimum span in compact letters. All expressions occur completely inside.
    events=[]
    for code,forms in IMG.items():
        for term in forms:
            for m in re.finditer(term,text):events.append((m.end(),m.start(),code))
    last={};best={}
    for end,i,c in sorted(events):
        last[c]=max(last.get(c,-1),i)
        for query in QUERIES:
            if all(a in last for a in query):
                st=min(last[a] for a in query)
                rec=(end-st,st,end)
                if query not in best or rec<best[query]:best[query]=rec
    return best

@cache
def tag(x):
    return (int(any(a in x for a in TABLET)),int(any(a in x for a in SEND)),int(any(a in x for a in REVEAL)),
            int(bool(neg.match(x))),int(bool(pivot.match(x))))

def subset(ids,i,r):
    return ids[bisect_left(ids,i-r):bisect_right(ids,i+r)]

def tests():
    assert norm('شرق')=='شرق' and norm('آتش')=='اتش'
    assert covers('شرقغربعمودنورشعله')['EWPLF']==(16,0,16)
    assert not covers('شرقغرب')
    assert subset([0,1,77,78],39,38)==[1,77]
    assert NAME.search('رضاقليخان')and NAME.search('رضاقولي')

def main(raw,out,tmp):
    tests()
    images=[];objects=[];refs=[];trail=[];pivots=[];counts=Counter()
    for pin,w,loc in books(raw,('BB','BH','AB')):
        if not w:continue
        counts[pin[:2]]+=1
        text=''.join(w)
        short=covers(text)if pin[:2]!='AB'else {}
        names=list(NAME.finditer(text));titles=list(CAP.finditer(text))
        if short or names or titles:
            stops=list(itertools.accumulate(map(len,w)))
        def pos(i):return '.'.join(map(str,loc[i]))
        for h,(size,i,j)in sorted(short.items()):
            a=bisect_right(stops,i);b=bisect_right(stops,j-1)
            images.append(dict(query=h,work=pin,first=pos(a),last=pos(b),
                     letters=size,within=int(size<=400),offset=i+1))
            if size<=400 and h=='EWPLF':trail.append(['images',pin,pos(a),' '.join(w[a:b+1])])
        for what,items in [('name',names),('title',titles)]:
            for m in items:
                a=bisect_right(stops,m.start());b=bisect_right(stops,m.end()-1)
                refs.append(dict(what=what,work=pin,first=pos(a),last=pos(b),offset=m.start()+1))
                trail.append([what,pin,pos(a),' '.join(w[max(0,a-24):b+25])])
        if pin[:2]=='AB':continue
        tab,send,reveal,deny,piv=[[]for _ in range(5)]
        for j,x in enumerate(w):
            flags=tag(x)
            if flags[0]:tab.append(j)
            if flags[1]:send.append(j)
            if flags[2]:reveal.append(j)
            if flags[3]:deny.append(j)
            if flags[4]and j+1<len(w) and w[j+1]=='ان':piv.append(j)
        for i in piv:
            preceding=[j for j in subset(deny,i,12)if j<i]
            if not preceding:continue
            near=subset(tab,i,60)
            src=' '.join(w[max(i-60,0):i+62])
            pivots.append(dict(work=pin,pivot=pos(i),negative=' '.join(map(pos,preceding)),
                    tablets=' '.join(map(pos,near)),verbs=' '.join(map(pos,subset(sorted(send+reveal),i,12))),
                    sha256=HASH(src)))
            trail.append(['pivot',pin,pos(i),src])
        if pin[:2]!='BH':continue
        # Single-word search by substring is deliberately permissive, including homographs.
        for i in tab:
            s=subset(send,i,100);r=subset(reveal,i,100)
            if not s or not r:continue
            u=max(0,i-100);y=min(len(w),i+101)
            section=' '.join(w[u:y])
            before=[v for v in PRIOR if v in section]
            present=[v for v in CURRENT if v in section]
            if len(before)*len(present)==0:continue
            objects.append(dict(work=pin,tablet=pos(i),past='|'.join(before),now='|'.join(present),
                       sending=' '.join(map(pos,s)),revelation=' '.join(map(pos,r)),sha256=HASH(section)))
            trail.append(['past-now',pin,pos(i),section])
    totals=[]
    for side in ['BH','BB']:
        for code in QUERIES:
            group=[r for r in images if r['work'].startswith(side)and r['query']==code]
            totals.append(dict(collection=side,query=code,records=counts[side],anywhere=len(group),
                         inside=sum(t['within']for t in group)))
    assert sum(counts.values())==23211
    assert any(r['work']=='BH01636'and r['tablets']for r in pivots)
    for kind,arr in [('images',images),('counts',totals),('negatives',pivots),('times',objects),('mentions',refs)]:
        write(out/('mail-'+kind+'.csv'),arr)
    (tmp/'mail-context.json').write_text(json.dumps(trail,ensure_ascii=False,indent=1))
    print(Counter(t[0]for t in trail))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
