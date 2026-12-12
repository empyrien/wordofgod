"""Search originals only. Do not expose recipient metadata until candidates are fixed."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys,re,json,hashlib,argparse

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'attestations'))
from quotations import load,normalize,cli
from predict import COMPONENTS

VALUES=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ',
                list(range(1,10))+list(range(10,100,10))+list(range(100,1000,100))+[1000]))
VALUES.update({'پ':2,'چ':3,'گ':20,'ژ':7,'ة':5,'ء':0,'ؤ':6,'ئ':10})
WORDS={s:sum(VALUES[c]for c in normalize(s)if c!=' ')for s in COMPONENTS}
CANDIDATES=list(WORDS)+[' '.join(t)for t in product(WORDS,repeat=2)]
TARGETS={'راء باء':202,'فتيق':593,'نازع':128,'وتر':602}
VOCATIVE=re.compile(r'(?<!\w)(?:ان )?(?:يا|اي) ?(?:ايها )?عدد (\S+)(?: (\S+))?(?: (\S+))?')
COPY=re.compile('استنسخ|فاكتب|بخطك|نسخه بردار|استكتاب|استنساخ')
DELIVER=re.compile(r'بلغ[نه]|ارسل|ابلغ|برسان')
HOLD=re.compile('حفظ|نگاه ?دار|نگه ?دار')
BACK=re.compile('اخته|اختها|اخيه|اخاه|كعينيك|الكتابين|السورتين|اللوحين')


def val(s):
    return sum(VALUES[c]for c in normalize(s)if c!=' ')


def cases(n):
    return [s for s in CANDIDATES if val(s)==n]


def summary(root):
    nums=sorted({val(t)+d+a for t,d in [('رب',0),('فتيق',3),('فتيق',0),('نازع',0),
                ('وتر',-4),('وتر',0),('صاد',-4),('ص',-4)]for a in [0,31]})
    assert [val(t)+d for t,d in [('رب',0),('فتيق',3),('نازع',0),('وتر',-4)]]==list(TARGETS.values())
    seq=[]
    copies=[]
    links=[]
    counts=Counter()
    for k,ps in load(root):
        if k.startswith('AB'):continue
        counts[k[:2]]+=1
        for j,p in enumerate(ps,1):
            s=normalize(p)
            for m in VOCATIVE.finditer(s):
                a=m.group(1)
                w=a.removeprefix('ال')
                n=val(w)
                target=TARGETS['راء باء' if w=='راء' else w]
                seq.append([k,j,m.start()+1,m[0],n,cases(n),target,cases(target)])
            forms=[bool(exp.search(s)) for exp in (COPY,DELIVER,HOLD,BACK)]
            if forms[0]and any(forms[1:]):copies.append([k,j,*map(int,forms[1:])])
            if forms[3]and(forms[1]or forms[2]):links.append([k,j,*map(int,forms[:3])])
    return dict(totals=counts,candidates=len(CANDIDATES),options={n:cases(n)for n in nums},
                addresses=seq,copying=copies,pairs=links)


def save(name,x,write):
    f=HERE/name
    b=(json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n').encode()
    if write:f.write_bytes(b)
    if f.read_bytes()!=b:raise ValueError('different result '+name)
    print(name,len(b),hashlib.sha256(b).hexdigest())


if __name__=='__main__':
    a=cli()
    d=summary(a.collection)
    print(d['totals'],len(d['addresses']),len(d['copying']),len(d['pairs']),d['options'])
    save('orders.json',d,a.write)
