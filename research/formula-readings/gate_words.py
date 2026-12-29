"""One prediction for each aligned gate. See gate-word-plan.md.
python3 -B gate_words.py RAW OUT predict
python3 -B gate_words.py RAW OUT score
"""
from collections import Counter
from itertools import product
from pathlib import Path
from math import prod
import sys

from unspaced import clean, read, write
from gates import sources, coordinates, blocks, cut

MASK = """
واحد واحدا واحده وحد واحدين باب بابا ابواب بابها فصل فصول خانه عدد اعداد
اول اولى اولين اخر اخرين اولي ثاني ثان ثانيه ثلث ثالث ثالثه رابع رابعه خامس خامسه
سادس سادسه سابع سابعه ثامن ثامنه تاسع تاسعه عاشر عاشره حادي حادية حاديه
احد احدي اثنان اثنين اثنتان اثنتين اثنا اثني اثنتا اثنتي
ثلاث ثلاثة اربع اربعة خمس خمسة ست ستة سبع سبعة ثمان ثماني ثمانية تسع تسعة عشر عشرا عشرة
عشرين عشرون مائة ماية مئة ماته مايه الف آلاف الفا الفين مائتين
یک دو سه چهار پنج شش هفت هشت نه ده یازده دوازده سیزده چهارده پانزده شانزده هفده هجده نوزده بیست صد هزار
یکم دوم سوم چهارم پنجم ششم هفتم هشتم نهم دهم یازدهم دوازدهم سیزدهم چهاردهم پانزدهم شانزدهم هفدهم هجدهم نوزدهم بیستم
"""


def form(s):
    w = clean(s)
    if len(w) >= 4 and w.startswith('ال'):
        w = w[2:]
    return w[:-1]+'ت' if w.endswith('ة') else w


IGNORE = {form(head + t) for t in MASK.split()
          for head in ('', 'ال', 'و', 'ف', 'وال', 'فال', 'بال', 'وبال', 'لل', 'ولل')}


def words(s):
    return [form(w) for w in s.split()]


def triples(panel):
    return {tuple(w[i:i+3]) for w in panel.values() for i in range(len(w)-2)
            if all(w[i:i+3])}


def without(w, shared):
    skip = set()
    for i in range(len(w)-2):
        if tuple(w[i:i+3]) in shared:
            skip.update((i, i+1, i+2))
    return [t if i not in skip and len(t)>=3 and t not in IGNORE else '' for i,t in enumerate(w)]


def select(panel, shared):
    w = {k:without(terms,shared[k[0]==9]) for k,terms in panel.items()}
    df = Counter(t for k,terms in w.items() if k[0]!=9 for t in sorted(set(terms)) if t)
    out = {}
    for k,terms in w.items():
        counts = Counter(t for t in terms if t and df[t]<=5)
        if not counts:
            out[k]=dict(word='',position='',times=0,tied=0)
            continue
        t,n = counts.most_common(1)[0]  # Counter retains first occurrence
        out[k]=dict(word=t,position=terms.index(t)+1,times=n,tied=sum(c==n for c in counts.values()))
    return out


def cohorts(raw):
    p,a=sources(raw)
    pairs={}
    for r in coordinates(p,a):
        if r['status']!='paired':
            continue
        k = r['unit'],r['gate']
        pairs[k]=tuple(words(s) for s in blocks(r,p,a))
        if k==(9,10):
            first=words(cut(a,r['ar_post_marker'],r['ar_cut']))
            last=words(cut(a,r['ar_resume'],r['ar_end']))
            assert first+last==pairs[k][2]
    assert len(pairs)==143
    return pairs,first,last


def pick(raw,mode):
    pairs,first,last=cohorts(raw)
    main,diag=[],[]
    for name,x in [('rubric',1),('arabic',2)]:
        q = {k:v[x] for k,v in pairs.items()}
        b = {k:v[0] for k,v in pairs.items()}
        for omit in (0,1):
            cutsets=[]
            for ix in [False,True]:
                def active(d):
                    return {k:v for k,v in d.items() if (k[0]==9)==ix}
                cutsets.append(triples(active(q)) & triples(active(b)) if omit else set())
            saved=select(q if mode=='predict' else b,cutsets)
            for (u,k),row in saved.items():
                main.append(dict(source=name,mask=omit,unit=u,gate=k,**row))
            if mode=='predict' and name=='arabic':
                for side,z in [('first',first),('second',last)]:
                    panel=dict(q)
                    panel[9,10]=z
                    diag.append(dict(source=name,mask=omit,part=side,**select(panel,cutsets)[9,10]))
    return main,diag


def shifts(a,b):
    return [sum(bool(t) and t==a[(j+s)%len(a)] for j,t in enumerate(b))
            for s in range(len(a))]


def convolve(scores):
    dist=Counter({0:1})
    for vals in scores:
        nxt=Counter()
        for i,n in dist.items():
            for j,m in Counter(vals).items():
                nxt[i+j]+=n*m
        dist=nxt
    count=sum(v[0] for v in scores)
    total=sum(dist.values())
    assert total==prod(len(s) for s in scores)
    better=sum(n for s,n in dist.items() if s>=count)
    return dict(hits=count,expected=round(sum(s*n for s,n in dist.items())/total,6),
                tail=better,orders=total,p=better/total,pass_point_001=int(better*1000<=total))


def index(row):
    return (row['source'],int(row['mask']),int(row['unit']),int(row['gate']))


def score(out,body):
    pred=read(out/'gate-forecasts.csv')
    obs={index(r):r for r in body}
    assert [index(p) for p in pred]==list(obs)
    calls=[]
    for p in pred:
        r=obs[index(p)]
        hit=bool(p['word']) and p['word']==r['word']
        calls.append({**p,**{'target_'+k:r[k] for k in ('word','position','times','tied')},'hit':int(hit)})
    write(out/'gate-pairings.csv',calls)
    summary,offsets=[],[]
    for name,mask in product(('rubric','arabic'),(0,1)):
        sub={u:[r for r in calls if index(r)[:3]==(name,mask,u)] for u in range(2,10)}
        null={}
        for u,rows in sub.items():
            assert len(rows)==(19 if u<9 else 10)
            null[u]=shifts([r['word'] for r in rows],[r['target_word'] for r in rows])
            offsets.extend(dict(source=name,mask=mask,unit=u,shift=s,hits=h)
                           for s,h in enumerate(null[u]))
        for drop in [0,*range(2,9),9]:
            used=[9] if drop==9 else [u for u in range(2,9) if u!=drop]
            selection=[r for u in used for r in sub[u]]
            a=dict(source=name,mask=mask,units='IX' if drop==9 else 'II-VIII',drop=drop if 2<=drop<9 else '',
                gates=len(selection),proposed=sum(bool(r['word']) for r in selection),
                predicted_tie=sum(int(r['tied'])>1 for r in selection),
                targets=sum(bool(r['target_word']) for r in selection),
                target_tie=sum(r['target_tied']>1 for r in selection),
                **convolve([null[u] for u in used]))
            summary.append(a)
            if not a['drop']:print(name,mask,a['units'],a['hits'],a['expected'],a['p'])
    write(out/'gate-rotations.csv',offsets)
    write(out/'gate-evaluation.csv',summary)


def tests():
    assert form('الكتابة')==form('کتابت')=='كتابت'
    w=words('باب و الثاني الکتاب القلم الورقة القلم الكتاب')
    assert without(w,set())==['','','','كتاب','قلم','ورقت','قلم','كتاب']
    wl=select({(3,1):w},(set(),set()))[3,1]
    assert wl['position']==4 and wl['tied']==2
    assert without(w,triples({0:w}))==['']*8
    assert select({(3,i):['كتاب'] for i in range(6)},(set(),set()))[3,1]['word']==''
    assert shifts(['a','','b'],['a','','b'])==[2,0,0]
    assert convolve([[2,0,0],[1,2]])['tail']==2


if __name__=='__main__':
    tests()
    raw,out=map(Path,sys.argv[1:3])
    stage=sys.argv[3]
    assert stage in ('predict','score')
    main,diag=pick(raw,stage)
    if stage=='predict':
        write(out/'gate-forecasts.csv',main)
        write(out/'gate-tenth.csv',diag)
    else:
        check,diag=pick(raw,'predict')
        assert [{k:str(v) for k,v in row.items()} for row in check]==read(out/'gate-forecasts.csv')
        assert [{k:str(v) for k,v in row.items()} for row in diag]==read(out/'gate-tenth.csv')
        score(out,main)
