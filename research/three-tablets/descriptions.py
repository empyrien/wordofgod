"""Screen all three author collections. Coordinates start at one in the paragraph.
To rerun use python3 -B descriptions.py RAW OUTPUT. This writes coordinates and scores only.
"""
from pathlib import Path
from collections import defaultdict,Counter
import sys
from itertools import groupby
import re

from context import fold,read,write

# Substrings of folded orthographic words unless separated by a space.
# These are prompts for reading. They deliberately over-retrieve.
LEX={
 'arabic':'عرب',
 'persian':'فارس پارس عجم',
 'limited':'نميدان نميداند ندان نميدون قادرن نيست نمیتوان نتوان عاجز عجز نميتوان لاعلم لااعلم لااعرف لاعرف لايقدر لااقدر لاقدره لااحسن لايعرف لايحسن ماعرف ماعلم ناتوان عارى بىبهره',
 'letter':'ورقه ورق رساله کتابك كتابت مکتوب صحيف عريض نامه خطك ارسلت نوشته استفسار سوال',
 'learned':'علم عالم علما مدرسه مدارس درس فضل مفتخر افتخار مغرور غرور دانش فاضل',
 'lame':'ظالع اعرج لنگ شل',
 'height':'ربوه ربوة تلعه پستى بلندى مستوي هموار',
 'path':'صراط جسر پل',
 'thin':'شعر سيف باریک تيز شمشير تيغ باريك ادق احدمن',
 'iraq':'عراق زوراء بغداد',
 'find':'تجد يوجد نياف نبين نياب نياي',
 'friend':'حبيب رفيق صديق دوست انيس',
 'walking':'يمش تمش يمشي ماشي مشي رونده ميرود راهر',
 'feet':'قدم رجلين رجلها رجله پا',
 'tell':'مبلغ بلغ الق خاطب نطق اذكر تکلم انطق گو بگو امرناك',
}
LEX={k:tuple(set(fold(t) for t in opts.split())) for k,opts in LEX.items()}
# Include adjacent words with a retained boundary for four common negatives.
NEG={('لا',x) for x in 'اعلم اعرف احسن اقدر يقدر يعرف يحسن'.split()}
GROUPS={
 'reply':('BH00646',11,['arabic','persian','limited','letter','learned']),
 'path':('BH00646',5,['lame','height','path','thin','iraq']),
 'command':('BH00343',21,['find','friend','walking','feet','tell']),
}
WINDOW=160
PATS={k:re.compile('|'.join(sorted(t))) for k,t in LEX.items()}


def labels(s,after):
    found={k for k,pat in PATS.items() if pat.search(s)}
    if (s,after) in NEG:found.add('limited')
    return found


def records(raw):
    def lines():
        for line in (raw/'forms.tsv').open():
            f=line.split()
            if len(f)>2 and f[0][:2] in ('BH','BB','AB'):
                h,p,*w=f
                yield h,int(p),w
    for h,gr in groupby(lines(),key=lambda r:r[0]):
        yield h,[(p,i,fold(t)) for _,p,w in gr for i,t in enumerate(w,1)]


def windows(words,hits,keys,kind):
    if kind=='reply':
        seeds=('arabic','persian')
    elif kind=='path':
        seeds=('lame','height','path')
    else:
        seeds=('walking','feet','find')
    indexes=[(i,s.intersection(keys)) for i,s in hits if not s.isdisjoint(keys)]
    last=0
    counts=Counter()
    for first,(i,_) in enumerate(indexes):
        while last<len(indexes) and indexes[last][0]-i<WINDOW:
            counts.update(indexes[last][1])
            last+=1
        mask=''.join(str(int(counts[k]>0)) for k in keys)
        if any(counts[k] for k in seeds):
            if kind=='reply':
                strong=mask.startswith('11') or (counts['limited'] and counts['letter'])
            elif kind=='path':
                strong=counts['lame'] or (counts['path'] and (counts['height'] or counts['thin']))
            else:
                strong=counts['walking'] and (counts['feet'] or counts['friend'] or counts['find'])
            total=mask.count('1')
            if strong or total>=4:
                j=indexes[last-1][0]
                yield int(bool(strong)),total,mask,i,j
        counts.subtract(indexes[first][1])


def automaton(pattern):
    # A suffix automaton over exact words, with a first end offset for one match.
    nxt=[{}]
    parent=[-1]
    length=[0]
    end=[-1]
    last=0
    for i,t in enumerate(pattern):
        cur=len(nxt)
        nxt.append({})
        length.append(length[last]+1)
        parent.append(0)
        end.append(i)
        p=last
        while p>=0 and t not in nxt[p]:
            nxt[p][t]=cur
            p=parent[p]
        if p>=0:
            q=nxt[p][t]
            if length[p]+1==length[q]:
                parent[cur]=q
            else:
                clone=len(nxt)
                nxt.append(nxt[q].copy())
                length.append(length[p]+1)
                parent.append(parent[q])
                end.append(end[q])
                while p>=0 and nxt[p].get(t)==q:
                    nxt[p][t]=clone
                    p=parent[p]
                parent[q]=parent[cur]=clone
        last=cur
    def scan(words):
        cur=n=0
        best=(0,0,0)
        for i,(_,_,t) in enumerate(words):
            while cur and t not in nxt[cur]:
                cur=parent[cur]
                n=length[cur]
            if t in nxt[cur]:
                cur=nxt[cur][t]
                n+=1
                if n>best[0]:
                    best=(n,i-n+1,end[cur]-n+2)
            else:
                cur=n=0
        return best
    return scan


def check():
    import random
    r=random.Random(123)
    for _ in range(300):
        x,y=(r.choices('abc',k=r.randrange(1,29)) for i in (0,1))
        n,b,a=automaton(x)([(0,0,t) for t in y])
        target=max([k for i in range(len(y)) for k in range(1,len(y)-i+1)
                    if ''.join(y[i:i+k]) in ''.join(x)]+[0])
        assert n==target
        if n:assert y[b:b+n]==x[a-1:a+n-1]
    assert 'limited' in labels('لا','احسن')


def main(raw,out):
    check()
    meta={r['PIN']:r for r in read(raw/'catalog.csv')}
    family={r['pin']:r['family'] for r in read(raw/'records.csv')}
    q={}
    for line in (raw/'forms.tsv').open():
        row=line.split()
        if len(row)<3:continue
        h,p,*w=row
        for g,(pin,para,_) in GROUPS.items():
            if (h,int(p))==(pin,para):
                assert g not in q
                q[g]=automaton([fold(t) for t in w])
    assert set(q)==set(GROUPS)
    positions=[]
    echoes=[]
    seen=set()
    for h,words in records(raw):
        assert h not in seen
        seen.add(h)
        tags=[(i,labels(t,words[i+1][-1] if i+1<len(words) else ''))
              for i,(_,_,t) in enumerate(words)]
        tags=[(i,labels_) for i,labels_ in tags if labels_]
        for g,(_,_,keys) in GROUPS.items():
            base=dict(question=g,pin=h,family=family[h],period=meta[h]['Period'])
            n,b,a=q[g](words)
            if n>=4:
                p,i,t=words[b]
                echoes.append(dict(**base,paragraph=p,word=i,width=n,source_word=a))
            spans=list(windows(words,tags,keys,g))
            # Retain the best of each observed mask as well as the earliest highest coverage.
            done=set()
            for strong,total,mask,x,y in sorted(spans,key=lambda r:(-r[1],-r[0],r[3])):
                if mask in done:continue
                done.add(mask)
                p,i,t=words[x]
                pp,j,t=words[y]
                positions.append(dict(**base,paragraph=p,word=i,last_para=pp,last_word=j,
                                      distance=y-x,mask=mask,hits=total,selected=strong))
    out.mkdir(exist_ok=True,parents=True)
    fields='question pin family period paragraph word '
    write(out/'descriptions.csv',fields+'last_para last_word distance mask hits selected',positions)
    write(out/'echoes.csv',fields+'width source_word',echoes)
    print(len(seen),len(positions),len(echoes))
    print('Full matches',Counter((r['question'],r['pin'][:2]) for r in positions if r['hits']==5))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
