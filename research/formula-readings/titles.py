"""Enumerate the two word orders of a title and examine the square separately.
python3 -B titles.py RAW PREP OLDER OUT QURAN
"""
from point import R,write,fold,Path,Counter,sys,all_books,windows,WORKS
import re
from collections import defaultdict
from functools import lru_cache
from bisect import bisect_left

FORMS={
    'T':'طلسم|طلاسم|طلسيم',
    'S':'مربع|چارگوش|چهارگوش|چهارضل',
    'F':'اربع|چهار|چهارم|رابع|^چار$',
    'L':'سطر|اسطر|سطور|[ا]?خط(وط)?$|خطوط',
    'M':'انسان|بشر|ادمي',
    'B':'كتاب|كتب',
    'A':'اعظم|اكبر|كبري',
    'G':'ايات|ايه$|ايت$|الاية|اي[ةه]ال',
    'K':'كعب|حج[ا]?لبيت|الحج$|حجاج|مكه|المسجدالحرام|الحرم|طواف|^حج$',
    'H':'خاتم|رسول|نبي|محمد|مصطفي|احمد|قران|فرقان',
    'Y':'باب|اعلي|بيان|مبشر|بشر|ظهور',
    'V':'يسخر|سخر|يظهر|ظهور|ظهر'
}
PAT={k:re.compile(x)for k,x in FORMS.items()}
SEAL=re.compile(r'خا?تم(?:ال)?(?:انبيا|نبي[وي]ن|رسل|مرسل[وي]ن)|خاتمالنبيين|خاتمالنبين')
BAB=re.compile(r'نقط[هة](?:الاولي|اولي)?(?:ال)?بيان|مبشر[يا]?بظهوري|بشرالكلبظهوري|حضرتاعلي|حضرتباب|علي[ي]?محمد|منزلالبيان|صاحبالبيان|نازلالبيان')
PAIR=re.compile(r'(?:ال)?نقط[ةه](?:ال)?اول[يا]|(?:ال)?اول(?:ين)?(?:ال)?نقط[ةه]')
WINDOW=80


@lru_cache(maxsize=550000)
def labels(w):
    return tuple(k for k,r in PAT.items()if r.search(w))


def pairs(w):
    # Keep even the partial and embedded variant in the record.
    # A narrow hit uses one noun and one adjective in adjacent words.
    # Avoid matching a longer word such as اوليا in this narrow set.
    for i,x in enumerate(w):
        if 'اول' not in x and 'نقط' not in x:continue
        if i+1<len(w):
            y=w[i+1]
            narrow=lambda p,q:bool(re.fullmatch('[وفبلك]?(?:ال)?'+p,x) and re.fullmatch('(?:ال)?'+q,y))
            if narrow('نقط[ةه]','اولي'):
                yield i,i+1,'point','plain'
                continue
            if narrow('اول','نقط[ةه]'):
                yield i,i+1,'first','plain'
                continue
        for pattern in PAIR.finditer(x):
            yield i,i,('point' if pattern.group().index('نقط')<pattern.group().index('اول') else 'first'),'joined'
        if i==len(w)-1:continue
        for pattern in PAIR.finditer(x+w[i+1]):
            if pattern.start()<len(x)<pattern.end():
                yield i,i+1,('point' if pattern.group().index('نقط')<pattern.group().index('اول') else 'first'),'wide'


def record(info,w,d,ref,i,j,k,form):
    lo=max(i-WINDOW,0);hi=min(len(w),j+WINDOW+1)
    s=''.join(w[lo:hi])
    r=dict(**info,order=k,mode=form,word=i+1,at=ref(i),text=' '.join(w[i:j+1]),
           seal=int(bool(SEAL.search(s))),bay=int(bool(BAB.search(s))))
    for k in ('B','T','K','H','Y'):
        z=d[k]
        m=[p for p,q in z[bisect_left(z,(lo,)):bisect_left(z,(hi,))] if p<i or p>j]
        closest=min(m,key=lambda p:min(abs(i-p),abs(j-p))) if m else None
        if closest is not None:
            r[k]=closest-(i if closest<i else j)
            r[k+'_word']=w[closest]
        else:r[k]=r[k+'_word']=''
    return r


def main(raw,prep,older,out,q):
    rows=[];roll=defaultdict(Counter);extra=[];summary=[]
    questions=[('TS',100),('SF',100),('SFT',100),('SFL',100),
           ('SVT',100),('TGA',160),('TMGA',160),('TGAK',160),('TMGAK',300)]
    for base,w,ref in all_books(raw,prep,older,q):
        h,a,f=[base[k]for k in ('work','author','family')]
        info=dict(author=a,work=h,family=f)
        d=defaultdict(list)
        for i,x in enumerate(w):
            for k in labels(x):d[k].append((i,i))
        for i,j,k,form in pairs(w):rows.append(record(info,w,d,ref,i,j,k,form))
        for key,width in questions:
            hits=list(windows(d,key,width))
            if not hits:continue
            roll[a][key]+=1
            x=min(hits,key=lambda p:p[-1][1]-p[0][0])
            extra.append(dict(**info,markers=key,order=''.join(k for i,j,k in x),start=ref(x[0][0]),
                end=ref(x[-1][1]),words=' '.join(str(i+1) for i,_,_ in x),
                found=' '.join(w[i] for i,j,k in x),span=x[-1][1]-x[0][0]+1))
    for a in sorted({r['author'] for r in rows}):
        for k in ('point','first'):
            for flag in ('plain','other'):
                part=[r for r in rows if r['author']==a and r['order']==k and
                      (r['mode']=='plain')==(flag=='plain') and r['work'] not in WORKS]
                focus=[r for r in part if r['B']!='' and abs(r['B'])<=10]
                rec=dict(author=a,order=k,mode=flag,locations=len(part),
                    works=len({r['work']for r in part}),seal=sum(r['seal'] for r in part),
                    bay=sum(r['bay'] for r in part),books=len(focus))
                summary.append(rec)
                if a=='BH':print(rec)
    write(out/'titles.csv',rows)
    write(out/'titles-summary.csv',summary)
    write(out/'titles-other.csv',extra)
    write(out/'titles-other-summary.csv',[dict(author=a,**{k:roll[a][k]for k,n in questions})
        for a in sorted({r['author']for r in rows})])
    print(len(rows),len(extra),roll['BH'])


if __name__=='__main__':
    assert list(pairs('اوست اول نقطه'.split()))==[(1,2,'first','plain')]
    assert list(pairs('نقطه اولي'.split()))==[(0,1,'point','plain')]
    assert list(pairs('النقطة الاولي'.split()))==[(0,1,'point','plain')]
    assert SEAL.search('خاتمانبيا') and SEAL.search('خاتمالنبيين')
    main(*map(Path,sys.argv[1:]))
