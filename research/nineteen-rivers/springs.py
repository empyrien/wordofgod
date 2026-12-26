"""Concordance of numbers, rivers and letters. Local notes are optional.
python3 -B springs.py RAW PREP OUTPUT [PRIVATE_NOTES]
"""
from collections import Counter
from bisect import bisect_left
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'three-tablets'))
from context import fold,read,write
from two import corpora

# All distances are in word positions on either side of the anchor.
RADIUS=23
NUMBER=re.compile('تسع[هة]?عشر|نوزده|تاسع[هة]?عشر|تسعتعشر')
N0=re.compile('تسع|نوزد|تاسع')
LETTER=re.compile('حرف|حروف|احرف')
WATER=re.compile('نهر|انهار|ينبوع|ينابيع|ينبع|ينبجس|انفج|فجر|سيل|سيول|چشم[هة]|جويبار|رودخان|نهرين|فواره|كوثر|سلسبيل|[بفول]?عين|عيون|اعين|غدير')
RIVER=re.compile('نهر|انهار|ينبوع|ينابيع|ينبع|ينبجس|انفج|فجر|چشم[هة]|جويبار|رودخان|فواره|كوثر|سلسبيل|غدير')
EACH=re.compile('(?:كل|هر)(?:واحد|يك)?$')
OTHER=re.compile('واحد|احد|وحد|اثن|ثنت|ثلاث|ثلث|اربع|خمس|ستة|سته|سبع|ثمان|ثمن|تسع|عشر|مئت|ميه|مية|الف|الوف|ملايين|^دو$|^سه$|چهار|پنج|هفت|هشت|ده$|صد$|هزار')


def declared(w):
    for i,t in enumerate(w):
        if not N0.search(t):continue
        s=t
        for j in range(i,min(i+3,len(w))):
            if j!=i: s+=w[j]
            if NUMBER.search(s):
                if j==i or not NUMBER.search(''.join(w[i+1:j+1])):
                    yield i,j
                break


def near(seq,i,j):
    return seq[bisect_left(seq,i-RADIUS):bisect_left(seq,j+RADIUS+1)]


def sites(w):
    nums=list(declared(w))
    chars=[i for i,t in enumerate(w) if LETTER.search(t)]
    if not nums and not chars:return
    flows=[i for i,t in enumerate(w) if WATER.search(t)]
    for i,j in nums:
        water=near(flows,i,j)
        letters=near(chars,i,j)
        if water or letters:
            yield 'nineteen',i,j,water,letters,[]
    for i in chars:
        if not any(EACH.search(t) for t in w[max(0,i-3):i+1]):continue
        strong=[k for k in near(flows,i,i) if RIVER.search(w[k])]
        if not strong:continue
        other=[j for j in range(max(0,i-RADIUS),min(i+1+RADIUS,len(w))) if OTHER.search(w[j])]
        yield 'each',i,i,strong,[i],other


def fixture():
    for t in ['تسعة عشر نهراً','از نوزده حرف','فی کلّ حرف من هذا اللّوح تسعة عشر نهراً','التّاسع عشر عیناً','نهری از نوزده']:
        w=list(map(fold,t.split()))
        assert any(k=='nineteen' for k,*_ in sites(w)),w
    assert not list(sites('الف تسعة عشر'.split()))
    assert list(sites('من كل حرف اربعة انهار'.split()))[0][0]=='each'


def main(raw,prep,out,private=None):
    fixture()
    n=Counter()
    result=[]
    f=private.open('w') if private else None
    for src,h,w,pos in corpora(raw,prep):
        n[src]+=1
        for kind,i,j,water,letters,other in sites(w):
            def nearest(seq):
                return min((abs(t-i) for t in seq),default='')
            row=len(result)+1
            strong=[k for k in water if RIVER.search(w[k])]
            p,t=pos[i] if pos else ('','')
            result.append(dict(row=row,source=src,id=h,paragraph=p,word=t,position=i+1,kind=kind,
                               broad=nearest(water),water=nearest(strong),letter=nearest(letters),
                               other=nearest(other)))
            if f:
                print(row,h,p or 0,t or i+1,kind,' '.join(w[max(0,i-28):j+29]),file=f)
    if f:f.close()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'springs.csv','row source id paragraph word position kind broad water letter other',result)
    print('Searched',n)
    print('Hits',Counter((r['source'],r['kind'],r['letter']!='',r['water']!='') for r in result))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
