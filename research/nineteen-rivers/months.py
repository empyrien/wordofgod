"""BB00003 and BH00076. Is 'nineteen' directly paired with rivers or months?
python3 -B months.py RAW PREP OUTPUT [PRIVATE_NOTES]
"""
from collections import Counter
from pathlib import Path
import re,sys
from springs import fold,write,corpora

PREFIX='[بفولك]?(?:ال)?'
NUM19='(?:تسع[هة]?عشر[هة]?|تاسع[هة]?عشر[هة]?|نوزده)'
NUMERALS='(?:واحد|احد|اثن[ت]?[اي]ن|ثلاث|ثلث|اربع|خمس|ست|سبع|ثمان[ي]?|تسع|عشر|مائ[هة]|مي[هة]|الف|الاف|يك|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|صد|هزار)[هة]?'
NOUN='(?:انهار|نهر|شهر|شهور|اشهر|ماه|رودخانه|رود)[اي]?'
LEXICON={
    '19':re.compile(PREFIX+NUM19),
    'other':re.compile(PREFIX+NUMERALS),
    'word':re.compile(PREFIX+NOUN),
}
ALL=re.compile('كلشي[يء]?')
NAMES=re.compile('اسماء|اسم[اء]ي|اسماي|اسماو')
SOURCE=re.compile('نهر|نهار|شهر|شهو|ماه|رود')
DIGIT=re.compile('تسع|تاسع|نوز')
SPLIT=[
    (direction, re.compile(f'(?P<n>{PREFIX}{NUM19})(?P<t>{PREFIX}{NOUN})' if direction=='before'
                           else f'(?P<t>{PREFIX}{NOUN})(?P<n>{PREFIX}{NUM19})'))
    for direction in ('before','after')
]


def hits(w):
    # Around explicit river or month. Include 1- to 3-token numerals.
    for i,t in enumerate(w):
        if not SOURCE.search(t):continue
        if DIGIT.search(t):
            for direction,pat in SPLIT:
                m=pat.fullmatch(t)
                if m:yield i,i,i,direction,'joined',m['t']
        if not LEXICON['word'].fullmatch(t):continue
        for direction in ['before','after']:
            matches=[]
            for d in range(1,4):
                a,b=(i-d,i) if direction=='before' else (i+1,i+1+d)
                if a<0 or b>len(w):continue
                s=''.join(w[a:b])
                label=('19' if LEXICON['19'].fullmatch(s) else
                       'other' if LEXICON['other'].fullmatch(s) else '')
                if label:matches.append((label!='19',d,a,b,label))
            if matches:
                _,_,a,b,label=min(matches)
                yield i,a,b-1,direction,label,t


def main(raw,prep,out,private=None):
    for example in ('تسعة عشر نهراً','التاسع عشر شهرا','از نوزده ماه',
                    'في نهر تسعه عشر','تسعةعشرنهرا','شهر نوزده'):
        r=list(hits([fold(x) for x in example.split()]))
        assert len(r)==1 and r[0][-2] in ('19','joined'),(example,r)
    assert not list(hits('تسعة عشر اسما'.split()))
    assert list(hits('اربعة انهار'.split()))[0][-2]=='other'
    result=[]
    f=private.open('w') if private else None
    for src,h,w,pos in corpora(raw,prep):
        for i,a,b,direction,label,t in hits(w):
            s=''.join(w[max(0,i-12):i+13])
            kind='river' if re.search('نهر|انهار|رود',t) else 'month'
            p,k=pos[i] if pos else ('','')
            j=len(result)+1
            result.append(dict(row=j,source=src,id=h,paragraph=p,word=k,position=i+1,
                               reference=kind,direction=direction,number=label,all_things=int(bool(ALL.search(s))),
                               names=int(bool(NAMES.search(s)))))
            if f:
                print(j,h,p or 0,i+1,label,kind,' '.join(w[max(0,i-16):i+17]),file=f)
    if f:f.close()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'months.csv','row source id paragraph word position reference direction number all_things names',result)
    print(Counter((r['source'],r['reference'],r['number']) for r in result))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
