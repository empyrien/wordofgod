"""Independent token and phrase checks for the hill and bridge references.
Run python3 -B path.py RAW OUTPUT [private review text].
"""
from collections import Counter,defaultdict
from itertools import groupby
from pathlib import Path
import sys
import re
from context import fold,read,write
from descriptions import records, labels

FULL='لن یقدر ان یمشی علی ربوة ذات قرار'
LAST='ربوة ذات قرار'
concepts={'height':'ربو[ةه]','bridge':'صراط','hair':'شعر','sword':'سيف'}
pairs={'person':r'حسين(?:ا?بن|بن)روح','place':'جابلق'}
terms={k:re.compile(v) for k,v in concepts.items()}


def matches(h,words):
    full=tuple(map(fold,FULL.split()))
    for i,(p,w,t) in enumerate(words):
        if t==full[0] or t==full[-3]:
            for name,phrase in (('eight',full),('three',full[-3:])):
                sub=words[i:i+len(phrase)]
                if tuple(z[-1] for z in sub)==phrase:
                    yield dict(pin=h,paragraph=p,word=w,end_paragraph=sub[-1][0],form=name)
    flat=''.join(w[2] for w in words)
    for name,phrase in [('eight_letters',FULL),('three_letters',LAST)]:
        for m in re.finditer(fold(phrase),flat):
            n=0
            start=None
            for p,w,t in words:
                n+=len(t)
                if start is None and n>m.start():
                    start=(p,w)
                if n>=m.end():
                    yield dict(pin=h,paragraph=start[0],word=start[1],end_paragraph=p,form=name)
                    break


def concepts_at(words):
    hits=[]
    for i,(_,_,t) in enumerate(words):
        for key,rx in terms.items():
            if rx.search(t):hits.append((i,key))
    return hits


def closest(hits):
    # Minimum width covering all four, then earliest.
    best=None
    last={}
    for i,k in hits:
        last[k]=i
        if len(last)==4:
            a=min(last.values())
            trial=(i-a+1,a,i,' '.join(sorted(last,key=last.get)))
            best=min(best,trial) if best else trial
    return best


def locate(h,words):
    hits=concepts_at(words)
    if not hits:return
    best=closest(hits)
    if not best:return
    taken=[]
    def present(span,trial):
        width,a,b,seq=trial
        p,i=words[a][:2]
        q,j=words[b][:2]
        return dict(pin=h,kind=span,paragraph=p,word=i,last_para=q,last_word=j,
                    width=width,order=seq)
    if best[0]<=160:
        yield present('window',best)
    for _,g in groupby(hits,key=lambda r:words[r[0]][0]):
        b=closest(list(g))
        if b:yield present('paragraph',b)


def inspect(raw,out,private):
    rows=[]
    echoes=[]
    total=Counter()
    chunks={}
    for h,words in records(raw):
        total[h[:2]]+=len(words)
        rows.extend(matches(h,words))
        echoes.extend(locate(h,words))
    for l in (raw/'forms.tsv').open():
        f=l.split()
        if len(f)>2 and f[0] in ('BH00646','BH00203'):
            chunks[f[0],int(f[1])]=' '.join(f[2:])
    tails=[]
    for p in (8,9,10):
        s=chunks['BH00646',p]
        old=s[:415]
        fresh=s[415:]
        stats={k:int(bool(re.search(rx,fold(fresh)))) for k,rx in pairs.items()}
        tails.append(dict(paragraph=p,seen_chars=len(old),remaining=len(fresh),**stats))
    assert all(re.search(rx,fold(chunks['BH00203',23])) for rx in pairs.values())
    out.mkdir(exist_ok=True,parents=True)
    write(out/'hill.csv','pin paragraph word end_paragraph form',rows)
    write(out/'concepts.csv','pin kind paragraph word last_para last_word width order',echoes)
    write(out/'later.csv','paragraph seen_chars remaining person place',tails)
    print('Tokens',dict(total),'Exact',Counter(r['form'] for r in rows),'Concepts',Counter(r['kind'] for r in echoes))
    if private:
        selected={r['pin'] for r in echoes+rows}
        text=defaultdict(list)
        for l in (raw/'forms.tsv').open():
            f=l.split()
            if len(f)>2 and f[0] in selected:
                text[f[0]].extend(f[2:])
        with private.open('w') as file:
            for h,t in text.items():
                for i,w in enumerate(t):
                    if terms['height'].search(fold(w)):
                        print(h,i+1,' '.join(t[max(0,i-23):i+24]),file=file)


if __name__=='__main__':
    args=list(map(Path,sys.argv[1:]))
    inspect(*args[:2],args[2] if len(args)>2 else None)
