"""Find explicit numbers of Tablets without disclosing contents of other places.
python3 -B dispatch.py RAW PREP OUT NEW_PRIVATE
"""
from heading import Path,sys,read,write,Counter,re,num,paras,letters
from itertools import groupby,accumulate
import random,hashlib
from functools import cache
from bisect import bisect_left

PERS='دو سه چهار پنج شش هفت هشت نه'.split()
ARAB='ثلاث اربع خمس ست سبع ثمان تسع'.split()
COUNT={s:i for i,s in enumerate(PERS,2)}
COUNT.update({s:i for i,s in enumerate(ARAB,3)})
KEY=re.compile(r'^(?:و|ب|اين|ان|هر)?(?:('+ '|'.join(PERS)+
               r')(?:عدد|فقره)?(?:الواح|لوح)|('+ '|'.join(ARAB)+
               r')(?:ي?[هة])?الواح|(?:ال)?لوح(?:ان|ين))')
fold=cache(letters)


def queries(ws):
    at=[0,*accumulate(map(len,ws))]
    txt=''.join(ws)
    for i,w in enumerate(ws):
        if w[0]not in 'ابهوثلخستدچپشجن':continue
        m=KEY.match(txt[at[i]:at[i]+22])
        if not m:continue
        b=at[i]+m.end()
        j=bisect_left(at,b)
        if j>=len(at)or at[j]!=b:continue
        yield i,j,at[i],COUNT.get(m[1]or m[2],2)


def verify():
    for t,k in [('هر دو لوح',2),('بلوحيان',0),('بسه‌لوح',3),('نه الواح',9),
               ('ثمانية ألواح',8),('سه فقره لوح',3),('دوعددالواح',2),('اللوحين',2),
               ('ولوحان',2),('لوحاني',0),('ستة ألواح',6),('هفت لوح',7),('نه لوحی',0)]:
        assert (next(queries(list(map(fold,t.split()))),(0,0,0,0))[3])==k,t


def sources(raw,prep):
    for m in read(prep/'witness-manifest.tsv','\t'):
        p=0;parts=[]
        for k,t in enumerate(paras(Path(m['docx']))):
            s=num(t)
            z=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',s)
            if z:p=int(z[1]or z[2]);s=s[z.end():]
            parts.extend((p,k,v)for w in s.split()if(v:=fold(w)))
        yield m['witness'],parts
        fold.cache_clear()
    for h,rows in groupby((l for l in (raw/'forms.tsv').open()if l.startswith('BH')),
                           key=lambda line:line[:7]):
        parts=[]
        for l in rows:
            _,k,*ws=l.split()
            parts.extend(('',int(k),v)for w in ws if(v:=fold(w)))
        yield h,parts


def run(raw,prep,out,target):
    verify()
    target.mkdir(mode=0o700)
    items=[];counts=Counter()
    for h,parts in sources(raw,prep):
        is_ms=h.isdecimal()
        counts['books'if is_ms else 'BH']+=1
        words=[v for p,k,v in parts]
        last=-1
        for i,j,a,n in queries(words):
            if i<last:continue
            last=j
            p,k,_=parts[i]
            old=int(is_ms and not p)
            text=' '.join(words[max(0,i-110):i]+['⟦']+words[i:j]+['⟧']+words[j:j+35])
            pos=dict(source=h,page=p,paragraph=k,word=i+1,offset=a,width=j-i,n=n,front=old)
            items.append((pos,text))
    random.Random(271907).shuffle(items)
    rows=[]
    for j,(r,t)in enumerate(items,1):
        code=f'T{j:03d}'
        rows.append(dict(code=code,**r,sha256=hashlib.sha256(t.encode()).hexdigest()))
        (target/(code+'.txt')).write_text(t+'\n')
    write(out/'dispatch-sites.csv',rows)
    print(counts,Counter((int(z['source'].isdecimal()),z['front'],z['n'])for z in rows))
    print(len(rows),'cues',len(set(z['sha256']for z in rows)),'strings')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
