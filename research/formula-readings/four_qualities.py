"""Search for four named actions and for their surrounding terminology.
python3 -B four_qualities.py RAW PREP OLDER OUT QURAN

Broad surface recall then inspection of the words. A verbal candidate is
only a candidate. The texts often attach neighboring words to each other.
An ordered combination is counted once per document (and per section
for the index chapter), with coordinates of its most compact instance.
"""
from measure import R,write,fold,Path,Counter,sys
from short_promise import all_books
SPLIT=[(3531,3539),(3542,3545),(3548,3550),(3553,3558)]
SOURCE='BB00003'
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import re

NMAX=100
BETWEEN=12
ROOTS=dict(J='جبر',G='غفر',A='عدل',F='فضل',S='سخر')
EXTRA=dict(J='جب[اي]ر|مجبور|جبروت|جابر',G='غف[اي]ر|غفور|غافر|مغفور',
    A='عد[اي]ل|عادل|معدول',F='فض[اي]ل|فاضل|مفضول',S='سخار|سخير|ساخر')
NOUN=dict(J='جبار جبير جابر',G='غفار غافر غفور غفير',A='عدال عديل عادل عدل',
    F='فضال فاضل فضيل',S='سخار سخير مسخر')
VERB=dict(J='جبر يجبر',G='غفر يغفر اغفر',A='عدل يعدل',F='فضل يفضل',S='سخر يسخر')
MOTIFS=dict(T='طلسم|طلاسم|طلسيم',I='اول',L='اخر',E='ظاهر',H='باط[ي]?ن',
    U='جمع|جامع|تجميع',D='فرق|فار[ق]|فراق|تفريق|فصل|فصال|افتر[اق]|جدا',
    W='اثن[يا]ن|اثنت[اي]ن|بينهما|بينهم|ميان|بين|ازدواج|زوج')
ROOTLEX={k:re.compile(v+'|'+EXTRA[k]) for k,v in ROOTS.items()}
MOTIFLEX={k:re.compile(v) for k,v in MOTIFS.items()}


def canon(w):return fold(w).replace('ة','ه')


# Except for the check on this one damaged reading (see below), do not
# guess the case of a letter, change the transcript, or infer a missing root.
@lru_cache(maxsize=600000)
def features(w):
    w=canon(w)
    roots=tuple(k for k,v in ROOTLEX.items() if v.search(w))
    motifs=tuple(k for k,v in MOTIFLEX.items() if v.search(w))
    return roots,motifs


def events(w,lo,hi):
    """The latter three searches are progressively more restrictive.
    pair is any doubled stem with 0..12 intervening words. This broad
    screen includes homographs, derived nouns and many false positives.
    """
    d={k:[] for k in ['form','stem','pair','verbal','name','motif']}
    previous={k:[] for k in ROOTS}
    for i in range(lo,hi):
        roots,m=features(w[i])
        if m:d['motif'].extend((i,i,k) for k in m)
        for k in roots:
            word=canon(w[i])
            d['stem'].append((i,i,k))
            if any(x in word for x in NOUN[k].split()):
                d['form'].append((i,i,k))
                if any(word==c+b+a+x for c in ('','و','ف') for b in ('','ب','ل','ك')
                       for a in ('','ال') for x in NOUN[k].split()):
                    d['name'].append((i,i,k))
            for j in reversed(previous[k]):
                if i-j>BETWEEN+1:break
                d['pair'].append((j,i,k))
                # Only flag as possible verbs. Verify the syntax by hand.
                if (any(x in canon(w[j]) for x in VERB[k].split())
                    and any(x in word for x in NOUN[k].split())):
                    d['verbal'].append((j,i,k))
            previous[k].append(i)
    return d


def hits(items,minlen,alphabet,required='',longest=None):
    """Find all distinct root orders with disjoint spans in <=100 words.
    Use only the most recent start per order and final position. Do not
    retain an earlier ending with a later start only because it came first.
    """
    active=defaultdict(list)
    best={}
    limit=len(alphabet) if not longest else longest
    for event in sorted(items,key=lambda e:(e[1],e[0],e[2])):
        a,b,k=event
        if k not in alphabet:continue
        new={k:(event,)}
        for s,entries in active.items():
            if k in s or len(s)>=limit:continue
            while entries and b-entries[0][0][0]>=NMAX:entries.pop(0)
            candidates=[p for p in entries if p[-1][1]<a]
            if candidates:
                new[s+k]=max(candidates,key=lambda p:p[0][0])+(event,)
        for s,path in new.items():
            first=path[0][0]
            entries=active[s]
            if entries and entries[-1][0][0]>=first:continue
            entries.append(path)
            if len(s)<minlen or any(x not in s for x in required):continue
            if s not in best or b-first<best[s][-1][1]-best[s][0][0]:best[s]=path
    return best


def test():
    from random import Random
    g=Random(4)
    for j in range(180):
        t=[(i,i+g.randrange(14),g.choice('JGAF')) for i in g.sample(range(150),21)]
        allp=hits(t,3,'JGAF')
        naive={}
        for n in (3,4):
            for p in combinations(sorted(t),n):
                order=''.join(k for a,b,k in p)
                if len(set(order))<n:continue
                if not all(y[0]>x[1] for x,y in zip(p,p[1:])):continue
                dist=p[-1][1]-p[0][0]
                if dist<NMAX:naive[order]=min(naive.get(order,NMAX),dist)
        assert naive=={s:p[-1][1]-p[0][0] for s,p in allp.items()}
    assert not hits([(0,0,'I'),(1,1,'E'),(100,100,'T')],3,'IET')
    assert not hits([(0,0,'I'),(1,1,'E'),(1,2,'T')],3,'IET')
    assert hits([(0,0,'I'),(1,1,'E'),(99,99,'T')],3,'IET')
    assert not events(['يغفر']+['له']*13+['الغفار'],0,15)['pair']


def output(info,w,ref,reason,s,p):
    ix=[i for a,b,k in p for i in ((a,b) if a!=b else (a,))]
    return dict(**info,mode=reason,order=s,width=ix[-1]-ix[0]+1,
        first=ref(ix[0]),last=ref(ix[-1]),words=' '.join(str(i+1) for i in ix),
        found=' '.join(w[i] for i in ix))


def check(info,w,ref,lo,hi,counts,talis,rows):
    feats=events(w,lo,hi)
    for mode in ('name','form','stem','pair','verbal'):
        seq=feats[mode]
        mn=3 if mode in ('pair','verbal') else 4
        # Include a 5th initial S when the other four roots are present.
        for s,p in hits(seq,mn,'JGAFS').items():
            if 'S' in s and len(s)<5:continue
            rows.append(output(info,w,ref,mode,s,p))
    m=feats['motif']
    indices=[i for i,_,k in m if k=='T']
    if not indices:return
    if info['section']==0:counts['talismans']+=len(indices)
    for start in indices:
        available=[e for e in m if abs(e[0]-start)<NMAX and (e[2]!='T' or e[0]==start)]
        row=dict(**info,word=start+1,at=ref(start),written=w[start])
        for key in 'ILEHUDW':
            f=[e[0]-start for e in available if e[2]==key]
            row[key]=min(f,key=abs) if f else ''
        talis.append(row)
        for mode,abc in [('aspects','TILEH'),('join','TUD'),('join_two','TUDW')]:
            cases=hits(available,len(abc),abc)
            if cases:
                order,p=min(cases.items(),key=lambda p:p[1][-1][1]-p[1][0][0])
                rows.append(output(info,w,ref,mode,order,p))


def main(raw,prep,older,out,q):
    tally=defaultdict(Counter)
    cases=[];talis=[]
    for base,w,ref in all_books(raw,prep,older,q):
        h,a,f=[base[k] for k in ('work','author','family')]
        counts=tally[a]
        counts['works']+=1
        counts['words']+=len(w)
        info=dict(author=a,work=h,family=f,section=0)
        check(info,w,ref,0,len(w),counts,talis,cases)
        if h==SOURCE:
            sub={i:int(ref(i).split('.')[0]) for i in range(len(w))}
            for n,(b,c) in enumerate(SPLIT,1):
                points=[i for i,p in sub.items() if b<=p<=c]
                check({**info,'section':n},w,ref,min(points),max(points)+1,counts,talis,cases)
    common=['works','words','talismans','name','form','stem','pair','verbal','aspects','join','join_two']
    for a,values in tally.items():
        for key in common[3:]:
            values[key]=len({r['work'] for r in cases
                if r['mode']==key and r['author']==a and not r['section']})
    write(out/'qualities-summary.csv',[dict(author=a,**{k:tally[a][k] for k in common}) for a in sorted(tally)])
    write(out/'qualities-cases.csv',cases)
    write(out/'qualities-mentions.csv',talis)
    print(len(cases),len(talis),tally)


if __name__=='__main__':
    test()
    main(*map(Path,sys.argv[1:]))
