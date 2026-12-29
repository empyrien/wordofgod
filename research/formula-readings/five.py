"""Which reading of 'five' picks an Arabic word?
python3 -B five.py .work/quran.json RAW OUT
The title and the new list of candidates are not features in the search.
"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import re,sys,json,hashlib
from unspaced import read,write,clean
from counts import abjad,VALUES
from parallel_read import normalize

QSUM="d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
A=set(VALUES)|{'ة','ء'}
ALT=str.maketrans('أإآٱىؤئ','اااايوي')
MODE=('plain','double','no-hamza','double-no-hamza')


@lru_cache(maxsize=130000)
def spelling(w,mode):
    a=[]
    for x in w.translate(ALT):
        if x=='ّ' and 'double' in mode and a:a.append(a[-1])
        if x=='ء' and 'no-hamza' in mode:continue
        if x in A:a.append(x)
    return ''.join(a)


def qwords(q,mode):
    for c in q:
        for v in c['verses']:
            for j,w in enumerate(v["text"].split(),1):
                s=spelling(w,mode)
                if s:yield s,"%d.%d.%d"%(c["id"],v["id"],j),w


def panel(raw,p):
    for t in (raw/'forms.tsv').open():
        if t[:2]!=p:continue
        h,n,*w=t.split()
        for j,x in enumerate(w,1):
            if (s:=normalize(x)):yield s,f'{h}.{n}.{j}',x


@lru_cache(maxsize=330000)
def rules(s):
    n=abjad(s)
    assert n is not None,(s,n)
    mirror=bool(re.fullmatch(r'(.)ا\1',s))
    inside=bool(re.search(r'(.)ا\1',s))
    return dict(small=n<=5,weight=n==5,mirror=mirror,mirror5=mirror and n==5,
                lighter3=len(s)>=3 and n<5,literal=len(s)==5,
                literal5=len(s)==5 and n==5,inside=len(s)==5 and inside,
                literal_bab=s=='باب')


def assess(rows,kind,mode):
    ctr=Counter();first={};ex={};art=Counter()
    for w,loc,x in rows:
        ctr[w]+=1
        if w not in first:first[w]=loc;ex[w]=x
        if w.startswith('ال') and len(w)>2:art[w]+=1
    res=[];sites=[]
    for cut in (0,1):
        terms=Counter();one={}
        for w in ctr:
            z=w[2:] if cut and w in art else w
            terms[z]+=ctr[w];one.setdefault(z,w)
        classes=defaultdict(list)
        for s in terms:
            for k,v in rules(s).items():
                if v:classes[k].append(s)
        for k in rules('باب'):
            t=sorted(classes[k],key=lambda s:(abjad(s),s))
            res.append(dict(corpus=kind,mode=mode,drop_al=cut,rule=k,tokens=ctr.total(),
                   types=len(terms),hits=sum(terms[s]for s in t),distinct=len(t),
                   min_weight=abjad(t[0]) if t else '',min_form=t[0] if t else ''))
            if k in ('small','mirror','inside'):
                for s in t:
                    if k=='inside'and kind!='Q':continue
                    y=one[s]
                    sites.append(dict(corpus=kind,mode=mode,drop_al=cut,rule=k,
                         form=s,weight=abjad(s),occurrences=terms[s],first=first[y],
                         source_type=y,first_spelling=ex[y]))
    return res,sites


def main(path,raw,out):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==QSUM
    q=json.loads(path.read_text())
    results=[];allrows=[]
    sites=[dict(verse=loc.rsplit('.',1)[0],position=loc.rsplit('.',1)[1],
                spelling=x,form=w,weight=abjad(w))for w,loc,x in qwords(q,'plain')if abjad(w)<=5]
    write(out/'five-sites.csv',sites)
    for m in MODE:
        r,s=assess(qwords(q,m),'Q',m)
        results+=r;allrows+=s
    for k in ('BB','BH','AB'):
        r,s=assess(panel(raw,k),k,'plain')
        results+=r;allrows+=s
    write(out/"five-overview.csv",results)
    write(out/"five-forms.csv",allrows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
