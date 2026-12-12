"""Locate numerical phrases and words on either side of a written number."""
from collections import Counter,defaultdict
import json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,paragraphs,normalize
SLOTS=set('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ')
NUM=['واحد واحدة واحده احد احدا احدي يك','اثنين اثنان اثنتين اثنتان دو','ثلاث ثلاثة ثلاثه ثلث ثلثة ثلثه سه',
    'اربع اربعة اربعه اربعا چهار چار','خمس خمسة خمسه خمسا پنج','ست ستة سته ستا شش','سبع سبعة سبعه سبعا هفت',
    'ثمان ثماني ثمانية ثمانيه هشت','تسع تسعة تسعه تسعا نه','عشر عشرة عشره عشرا ده']
numbers={c+a+n:i for i,l in enumerate(NUM,1) for n in l.split() for c in ('','و','ف') for a in ('','ال')}
prefixes={c+p+a for c in ('','و','ف') for p in ('','ب','ل','ك') for a in ('','ال')}
prefixes.update(c+'لل' for c in ('','و','ف'))
def forms(x):
    if len(x)<4 or x[:-4] not in prefixes or set(x[-4:])-SLOTS:return []
    a,b,c,d=x[-4:]
    out=[]
    if c=='ي':out.append(('first',a+b+d))
    if a=='ا':out.append(('second',b+c+d))
    return out

def link(w):
    sides=defaultdict(list)
    for i,x in enumerate(w):
        n=numbers.get(x)
        if n and i+1<len(w) and w[i+1] in ('عشر','عشرة','عشره'):n=None
        if n==10 and i and w[i-1] in numbers:n=None
        if n:
            for u in range(max(0,i-29),i):
                for typ,root in forms(w[u]):
                    sides['second' if typ=='first' else 'first',root].append((u,i,n,'forward' if typ=='first' else 'reverse'))
        for key in forms(x):
            for u,z,n,tag in sides.get(key,[]):
                if i-u<=30:yield [n,tag,u+1,z+1,i+1,w[u],w[z],x]

def trace(f):
    terms=[];hits=[];count=Counter()
    for k,m,raw in records(f):
        count[k[:2]]+=1
        for p,s in enumerate(paragraphs(raw),1):
            w=normalize(s).split()
            for i in range(len(w)-1):
                for a,b in ((w[i],w[i+1]),(w[i+1],w[i])):
                    if (a.endswith(('كلمات','كلمه','كلمة')) and any(z in b for z in ('اربع','چهار','چار'))) or (
                        a.endswith(('احرف','حروف')) and any(z in b for z in ('سبع','هفت'))):
                        terms.append([k,p,i+1,w[i],w[i+1]])
                    if k=='BB00032' and a.endswith(('كلمة','كلمه')) and any(z in b for z in ('اول','ثان','ثالث','رابع')):
                        terms.append([k,p,i+1,w[i],w[i+1]])
            if not any(x in numbers for x in w):continue
            for h in link(w):hits.append([k,p]+h)
    return dict(records=count,terms=sorted(terms),pairs=sorted(hits))

def tests():
    def ex(w):return list(link(w.split()))
    assert ex('عظيم اگر خرق حجبات تسعه نمايد باعظم')==[[9,'forward',1,5,7,'عظيم','تسعه','باعظم']]
    assert ex('الاكبر تسع الكبير')[0][1]=='reverse'
    assert not ex('عظيم تسعة عشر اعظم')
    assert not ex('عليم تسع '+'a '*29+'اعلم')
    assert ex('عليم تسع '+'a '*28+'اعلم')

if __name__=='__main__':
    tests()
    d=trace(Path(sys.argv[1]))
    p=HERE/'expressions.json'
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert d==json.loads(p.read_text())
    print(d['records'],len(d['terms']),len(d['pairs']))
    print('Four words',Counter(r[0][:2] for r in d['terms'] if 'كلم' in r[3]+r[4]))
    print('Seven letters',Counter(r[0][:2] for r in d['terms'] if 'كلم' not in r[3]+r[4]))
    print('9',str([r for r in d['pairs'] if r[2]==9])[:1200])
