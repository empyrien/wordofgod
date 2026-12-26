"""Locate dispatches and the return of the words in the Lawh-i-Quds.
    python3 -B context.py RAW PREP OUTPUT [private-folder]
RAW is the prepared inventory with catalog.csv. PREP contains the companion manifest.
"""
from pathlib import Path
from collections import Counter,defaultdict
from bisect import bisect_right
from functools import lru_cache
import itertools
import json
import re
import sys
import unicodedata as ud

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'witness-additions'))
from gather_sites import read, write, letters, doc_words

PIN='BH00203'
PERIOD='F-Adrianople'
LABEL='Dhabih'
PEARL=re.compile(r'^(?:[وف]?[بلك]?(?:ال)?)?(?:لالي|ليالي|لولو)(?:ه|ها|ك|هم|ي|ات)?$')
TOKENS={'stored':('ما','كنز','فيها'),'dual':('ما','كنز','فيهما')}
CUE={
    'vocative':('ذبيح','الذبيح'),
    'dispatch':('ارسل','فرستاد','فرستيد','ارسال','انفذ','ابعث','بعثنا'),
    'reaches':('وصل','رسيد','بلوغ','بلغك','يبلغ','تاخير','كتابك','كتابت'),
    'brother':('اخي','اخو','اخا','اخوي','برادر'),
    'number':('ثلاث','سه','ثلث'),
    'tablet':('لوح','الواح'),
    'thinking':('فكر','تامل'),
    'objections':('اعتراض','اعترض','افترا','افتري','جواب','شبهات'),
    'visit':('لقا','ورود','حضور','حضرتك'),
}

@lru_cache(250000)
def fold(w):
    return letters(w)


def lines(raw):
    for l in (raw/'forms.tsv').open():
        f=l.split()
        if len(f)>2 and f[0][:2] in ('BH','BB'):
            h,p,*w=f
            yield h,int(p),w


def pearls(t,norm):
    # Keep written hamza or madda. The fold alone confounds some pearls with nights.
    return PEARL.fullmatch(norm) and any(c in ud.normalize('NFC',t) for c in 'آئؤ')


def links(raw,out,private=None):
    meta={r['PIN']:r for r in read(raw/'catalog.csv')}
    labels={LABEL,meta[PIN]['Recipient']}
    selected={h for h,r in meta.items() if h.startswith('BH') and r['Recipient'] in labels}
    counts=Counter()
    forms=defaultdict(list)
    pings=[]
    nearby=[]
    if private:
        private.mkdir(exist_ok=True,parents=True)
    for h,p,w in lines(raw):
        if h in selected:
            forms[h].append((p,w))
        u=[fold(t) for t in w]
        counts[h[:2]]+=len(u)
        for n,triple in enumerate(zip(u,u[1:],u[2:])):
            for kind,t in TOKENS.items():
                if triple==t:
                    pings.append(dict(pin=h,paragraph=p,word=n+1,form=kind))
        i=[n for n,t in enumerate(u) if 'فكر' in t]
        for n,t in enumerate(u):
            if not pearls(w[n],t):
                continue
            j=min(i,key=lambda z:abs(z-n),default=None)
            nearby.append(dict(pin=h,paragraph=p,pearl=n+1,
                               thinking=j+1 if j is not None else '',
                               distance=abs(j-n) if j is not None else ''))
    assert counts=={'BH':4516307,'BB':1639670},counts
    write(out/'stored.csv','pin paragraph word form',pings)
    write(out/'neighbors.csv','pin paragraph pearl thinking distance',nearby)
    recipients=[]
    hits=[]
    for h in sorted(selected):
        r=meta[h]
        period=r['Period']
        panel='outside'
        if h==PIN:panel='source'
        elif period.startswith(PERIOD):panel='specific' if r['Recipient']!=LABEL else 'broad'
        before=len(hits)
        for p,w in forms[h]:
            for j,t in enumerate(w):
                s=fold(t)
                for key,options in CUE.items():
                    if any((s in ('سه','وسه','بسه') if k=='سه' else k in s) for k in options):
                        hits.append(dict(pin=h,paragraph=p,word=j+1,form=key))
        recipients.append(dict(pin=h,recipient='broad' if r['Recipient']==LABEL else 'specific',
                               period=period,panel=panel,
                               words=sum(len(w) for _,w in forms[h]),leads=len(hits)-before))
        if private:
            with (private/f'{h}.txt').open('w') as f:
                for p,w in forms[h]:
                    print(p,' '.join(w),file=f)
    write(out/'recipients.csv','pin recipient period panel words leads',recipients)
    write(out/'leads.csv','pin paragraph word form',hits)
    print('Recipient labels',Counter(r['panel'] for r in recipients))
    print('Exact token sequence',Counter((r['pin'][:2],r['form']) for r in pings))
    close=[r for r in nearby if r['distance']!='' and r['distance']<=60]
    print('Pearl candidates',len(nearby),'within sixty',len(close),'records',len(set(r['pin'] for r in close)))
    return forms[PIN]


def blocks(forms,prep,out):
    # Each overlapping run of 24 letters supplies a check on the extent of a match.
    # Keep every run in the source, also where a phrase is shared with another paragraph.
    manifest=read(prep/'witness-manifest.tsv')
    meta={r['witness']:Path(r['docx']) for r in manifest}
    coords=defaultdict(list)
    for r in read(prep/'coordinates.tsv'):
        coords[r['witness']].append((int(r['word_offset']),int(r['page'])))
    def windows(t):
        return [t[i:i+24] for i in range(len(t)-23)]
    rows=[]
    strings={p:windows(letters(''.join(w))) for p,w in forms}
    wanted={x for k in strings.values() for x in k}
    for v in ('51','57'):
        text=list(doc_words(meta[v]))
        ends=list(itertools.accumulate(len(fold(x)) for x in text))
        s=letters(''.join(text))
        assert ends[-1]==len(s)
        index=defaultdict(list)
        for x in range(len(s)-23):
            k=s[x:x+24]
            if k in wanted:index[k].append(x)
        for p,keys in strings.items():
            hits=[x for k in keys for x in index.get(k,[])]
            def where(n):
                w=bisect_right(ends,n)
                return w,coords[v][bisect_right(coords[v],(w,10**9))-1][1]
            win=Counter(x//800 for x in hits)
            top=sorted(win,key=lambda i:(-win[i],i))
            offset,page=where(top[0]*800+400) if top else ('','')
            rows.append(dict(volume=v,paragraph=p,possible=len(keys),
                             present=sum(k in index for k in keys),hits=len(hits),
                             busiest_word=offset,typed_page=page))
    write(out/'coverage.csv','volume paragraph possible present hits busiest_word typed_page',rows)


def main(raw,prep,out,private=None):
    out.mkdir(exist_ok=True,parents=True)
    texts=links(raw,out,private)
    blocks(texts,prep,out)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
