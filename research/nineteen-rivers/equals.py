"""Screen for real examples and counterexamples to a literal equivalence in VI.10.
python3 -B equals.py RAW PREP OUTPUT [PRIVATE_NOTES]
Flags are deliberately broad. A hit is an instruction to check context.
"""
from collections import Counter
from pathlib import Path
from functools import lru_cache
import re,sys
from springs import corpora,fold,write

WEIGHTS=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ',
                 [*range(1,10),*range(10,100,10),*range(100,1001,100)]))
WEIGHTS.update(dict(zip('پچژگةء',[2,3,7,20,5,1])))
PHRASES=['كلام حق','ظهور الله','علم الحروف','من يظهره الله','اشعار رباع','القيوم','قيوم','يوسف',
         'ظهور محمد رسول الله','ظهور علي ظهور الله','حق','الله','ظهور','من','يظهره','علي','محمد','رسول']
FORM=re.compile(r'^(?:و|ف|ل|فل|ول)?(?:يعدل|يعادل|تعدل|تعادل|يعدله|تعادله|تعدله|يعادله|يعدلون|يعادلون|يعدلن|تعدلن|يساوي|تساوي)$')
SIG={
    'names':re.compile('اسم|نام'),
    'number':re.compile('بالعدد|عدد|عداد|معدود|حساب|ابجد|اضرب|مرتب|ضرب|نقص|حرف|جمل$|شمار'),
    'utterance':re.compile('كلام|قول|كلمه|كلمة|كلمات'),
    'extract':re.compile('ستخر|شتق|استنب'),
    'disclosure':re.compile('ظهور|يظهره|مظهر'),
    'poem':re.compile('شعر|اشعار|ابيات|رباع'),
    'time':re.compile('يوم|سنه|سنة|قيام|زمان|وقت'),
}
SCI=re.compile('عل[مو](?:ال)?حروف|علوم(?:ال)?حروف|علوم(?:ال)?حرف|علم(?:ال)?جفر')
R=18


@lru_cache(250000)
def value(t):
    return sum(WEIGHTS[c] for c in fold(t))


def totals(out):
    a=[dict(expression=f,letters=len(fold(f)),operands=' '.join(str(WEIGHTS[c]) for c in fold(f)),
            total=value(f)) for f in PHRASES]
    write(out/'phrases.csv',' '.join(a[0]),a)
    assert value('قيوم')==value('يوسف')==156
    assert value('ظهور الله')==1177


def controls(w,i):
    # Does any uninterrupted left-ending phrase equal a right-starting phrase?
    # Never skip a word around the verb. No cross-token orthographic changes.
    out=[]
    for k in range(1,7):
        if k>i:break
        lhs=sum(value(t) for t in w[i-k:i])
        for j in range(1,min(len(w)-i,7)):
            rhs=sum(value(t) for t in w[i+1:i+j+1])
            if lhs==rhs and ''.join(w[i-k:i])!=''.join(w[i+1:i+j+1]):
                out.append((k,j,lhs))
    return out


def relevant(w):
    for i,t in enumerate(w):
        if FORM.fullmatch(t):
            yield i,'comparison'
        if 'عل' in t:
            n=SCI.search(''.join(w[i:i+4]))
            if n and n.start()<len(t):yield i,'science'


def main(raw,prep,out,private=None):
    assert list(relevant('علم الحروف كلام حق يعدل ظهور الله'.split()))==[(0,'science'),(4,'comparison')]
    assert (1,1,156) in controls('يوسف يعدل قيوم'.split(),1)
    out.mkdir(exist_ok=True,parents=True)
    totals(out)
    rows=[]
    f=private.open('w') if private else None
    counts=Counter()
    for src,h,w,pos in corpora(raw,prep):
        counts[src]+=1
        for i,kind in relevant(w):
            a,b=max(0,i-R),i+R+1
            p,k=pos[i] if pos else ('','')
            env=w[a:b]
            same=controls(w,i) if kind=='comparison' else []
            row=dict(index=len(rows)+1,source=src,id=h,p=p,i=k,position=i+1,kind=kind,
                     **{key:int(any(rx.search(x) for x in env)) for key,rx in SIG.items()},
                     science=int(bool(SCI.search(''.join(env)))),
                     equal=' '.join('/'.join(map(str,t)) for t in same))
            rows.append(row)
            if f:print(len(rows),h,p or 0,i+1,kind,' '.join(w[a:i]+['['+w[i]+']']+w[i+1:b]),file=f)
    if f:f.close()
    write(out/'equals.csv',' '.join(rows[0]),rows)
    print(counts,Counter((r['id'][:2] if r['source']=='inventory' else 'typed',r['kind'])
                         for r in rows))
    print('exact',Counter(r['source'] for r in rows if r['equal']))
    print('local',[(r['id'],r['p']) for r in rows if r['kind']=='comparison' and r['science']])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
