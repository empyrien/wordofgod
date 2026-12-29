"""Locate the passages with the point, books, human, and talisman.
python3 -B point.py RAW PREP OLDER OUT QURAN
The lists are broad surface candidates. Most 'كتب' need disambiguation.
"""
from measure import R,sys,Path,write,fold,Counter
from short_promise import all_books
from collections import defaultdict
from functools import lru_cache
from math import log
import re

TAL='طلسم|طلاسم|طلسيم'
PATTERNS={
    'P':'نقط[ةهت]|نقاط|نقطي',
    'B':'كتاب|كتب',
    'M':'انسان|بشر|ادمي|الادم|الناس|مردم',
    'T':TAL,
    'X':'استخراج|ستخرج|تفصيل|تفصل|بسط|پديد|مفصل|فصلنا',
    'I':r'^(?:و|ف)?(?:اقر[ايء]|اتل|خذ|خذوا|خذن|اكتب|اكتبي|اكتبوا|اكتبن|خذها|اكتبها|بگير|بخوان|بنويس|بردار|بگيريد|بخوانيد|بنويسيد|برداريد|بخوانند|بنويسند|خذوه|اتلوا|اقرو[ا]|اقراوا|اتلي|اقرءوا|خذوها|فاقرا|برگير|برگيريد|اتلين|اقرين|اقري|اقرء|اكتبه|اتله|خذه|اقراه|اقراها|بخوانيدش|اقرؤوا|اقرئن|بخوانش|بردارش|خذنها)$'
}
FORMS={k:re.compile(pattern) for k,pattern in PATTERNS.items()}
FOUR='الاولوالاخروالظاهروالباطن'
WIDTH=160
WORKS=['BH00140','BH01081']
KEYS=['PBMT','PBM','PBT','PMT','BMT','PBTMX','PBMX','PT','PTI','PQ','PQI','TQ']
THRESH=180


@lru_cache(maxsize=500000)
def labels(w):
    return tuple(k for k,v in FORMS.items() if v.search(w))


def events(words):
    d=defaultdict(list)
    for i,w in enumerate(words):
        for key in labels(w):d[key].append((i,i))
        if 'الاول' in w:
            for j in range(i+1,min(i+10,len(words))):
                s=''.join(words[i:j+1])
                if FOUR in s:
                    d['Q'].append((i,j))
                    break
    return d


def windows(d,query,limit=WIDTH):
    # An event starts and ends at one token, or a run of tokens for Q.
    # For every right edge retain the latest available left events.
    if any(k not in d for k in query):return
    ev=sorted((j,i,k) for k in query for i,j in d[k])
    seen={}
    for j,i,k in ev:
        seen[k]=(i,j)
        if len(seen)<len(query):continue
        chosen=tuple(sorted((a,z,t) for t,(a,z) in seen.items()))
        a=chosen[0][0]
        if j-a>=limit:continue
        if any(x[1]>=y[0] for x,y in zip(chosen,chosen[1:])):continue
        yield chosen


def hits(data,w,ref,t,tally,cases):
    d=events(w)
    for key in KEYS:
        hits=list(windows(d,key))
        if not hits:continue
        tally[key]+=1
        # Keep the shortest span per work and query. For instructions
        # keep every distinct candidate verb for checking in context.
        best=min(hits,key=lambda p:p[-1][1]-p[0][0])
        def reader():
            if 'I' in key:
                have=set()
                for p in hits:
                    i=next(i for i,_,x in p if x=='I')
                    if i not in have:
                        yield p
                        have.add(i)
            else:yield best
        for p in reader():
            a=p[0][0]; z=p[-1][1]
            if key in ('PQ','PT') or 'T' in key or 'I' in key or 'X' in key or t in WORKS:
                cases.append(dict(**data,query=key,order=''.join(k for i,j,k in p),
                  span=z-a+1,first=ref(a),last=ref(z),positions=' '.join(str(i+1) for i,j,k in p),
                  forms=' '.join(w[i] if k!='Q' else 'Q57.3' for i,j,k in p)))


def omit(w):
    if set(labels(w))&set('PBMT'):return True
    return re.fullmatch(r'[وف]?[بلك]?(?:ال)?(?:اول|اخر|ظاهر|باطن)',w) is not None


def phrases(ws,start):
    w=ws[start:THRESH]
    ok=[not omit(y) for y in w]
    for n in range(3,7):
        for i in range(len(w)-n+1):
            if all(ok[i:i+n]):yield tuple(w[i:i+n])


def rank(openings,meta,out):
    rows=[];shared=[]
    for start in (0,35):
        ts={h:set(phrases(openings[h],start)) for h in WORKS}
        target=ts[WORKS[0]]|ts[WORKS[1]]
        freq=Counter()
        found={}
        for h,w in openings.items():
            hit=set(phrases(w,start))&target
            freq.update(hit)
            found[h]=hit
        idf={k:log(len(openings)/v) for k,v in freq.items()}
        for k in sorted(ts[WORKS[0]]&ts[WORKS[1]]):
            shared.append(dict(start=start+1,length=len(k),phrase=' '.join(k),works=freq[k]))
        for h in WORKS:
            other=next(x for x in WORKS if x!=h)
            scores=Counter()
            for z,v in found.items():
                if z==h:continue
                scores[z]=round(sum(idf[k] for k in sorted(v&ts[h])),8)
            baseline=scores[other]
            for z in [other]+[k for k,v in scores.most_common(5) if k!=other]:
                score=scores[z]
                rows.append(dict(query=h,work=z,family=meta[z],start=start+1,total=len(scores),
                    higher=sum(y>score for y in scores.values()),ties=sum(y==score for y in scores.values()),
                    sum_idf=score,n_shared=len(found[z]&ts[h]),counterpart=int(z==other)))
    write(out/'point-rank.csv',rows)
    if shared:write(out/'point-shared.csv',shared)
    for r in rows:
        if r['counterpart']:print(r)


def check():
    q='انه هو الاول و الاخر و الظاهر و الباطن و نقطة انسان طلسم كتب'
    d=events(q.split())
    assert d['Q']==[(2,8)]
    assert len(list(windows(d,'PQ',9)))==1
    assert not list(windows(d,'PQ',8))
    assert len(list(windows(d,'PBMT',4)))==1
    assert not list(windows(d,'PBMT',3))


def main(raw,prep,older,out,q):
    tally=defaultdict(Counter)
    cases=[];openings={};meta={}
    for base,w,ref in all_books(raw,prep,older,q):
        h,a,f=[base[k] for k in ('work','author','family')]
        if a=='BH':
            openings[h]=w[:THRESH]
            meta[h]=f
        cnt=tally[a]
        cnt['works']+=1
        hits(dict(author=a,work=h,family=f),w,ref,h,cnt,cases)
    summary=[dict(author=a,works=cnt['works'],**{k:cnt[k] for k in KEYS}) for a,cnt in sorted(tally.items())]
    write(out/'point-summary.csv',summary)
    write(out/'point-locations.csv',cases)
    print(len(cases),summary,flush=True)
    rank(openings,meta,out)


if __name__=='__main__':
    check()
    main(*map(Path,sys.argv[1:]))
