"""Review every candidate for one letter between two named, identical letters.
python3 -B enclosed.py RAW OUT PRIVATE
See enclosed-plan.md. Six words on either side of a hinge, including article forms.
"""
from parallel_read import normalize,read,write,Path,defaultdict,sys
from counts import abjad
from itertools import chain
from collections import Counter,deque
import re,random

NAMES=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغپچژگ',(
'الف الفا الفاء الفی','با باء','جيم جيمـ','دال','ها هاء','واو','زا زاي زاء زي','حا حاء','طا طاء','يا ياء','كاف','لام','ميم','نون','سين','عين','فا فاء','صاد','قاف','را راء','شين','تا تاء','ثا ثاء','خا خاء','ذال','ضاد','ظا ظاء','غين','پا پاء','چيم چه','ژا ژاء','گاف')))
MARK={'حرف','الحرف','لفظ','كلمة','اللفظ','كلمه','نقطه','اسم'}
NUM={'دو','هردو','اثنان','اثنين','اثنتين','اثنتان','اثنا','اثني','الاثنين','دوحرف','حرفي','حرفين','الحرفين','حرفان','الحرفان'}
UNSPEC=('المثلين','مثلين','المثليين','المتماثلين','الحرفين','حرفين','الاسمين','اسمين','النقطتين','نقطتين','دوحرف','دونقطه','دواسم','دوکلمه','كلمتين','الكلمتين')
H=re.compile('(?:[وفبكل]?ال?|[وف]?[بفلکك]?|در|از|ما|درما|في|فيم|درين|اندر)(بين|ميان)(?:ي|ها|هما|هم|هن|كما|كم|كن|نا|ه)?$')
LOC=re.compile(r'كسر|كسور|تكسير|تكاسير|انكسار|مكسر')
CALC=re.compile(r'حساب|محاسب|حرف|حروف|احرف|هجاء|ابجد')

simple=defaultdict(set);duals=defaultdict(set)
for letter,z in NAMES.items():
    for name in z.split():
        key=normalize(name)
        for p in ('','ال'):
            stem=p+key
            for pre in ('','و','ف','ل','ب','ك','لل','وال','بال'):
                simple[pre+stem].add(letter)
            for post in ('ين','ان','يين','ئين','يان','ءين','ءان'):
                for pre in ('','و','ل','لل','ب','ك','من'):
                    duals[pre+stem+post].add(letter)
for c in NAMES:simple[c].add(c)


def desc(seq):
    # A raw named glyph needs a cue. A two-letter form can still be an ordinary particle.
    def labels(i):
        if len(seq[i])==1 and (i==0 or seq[i-1]not in MARK|NUM):return set()
        return simple.get(seq[i],set())
    return [labels(i)for i in range(len(seq))]


def one_side(right):
    labels=desc(right)
    def hits():
        for j,t in enumerate(right):
            for c in duals.get(t,[]):yield j,c,'dual'
            for a in ('دو','هردو'):
                if t.startswith(a):
                    for c in simple.get(t[len(a):],[]):yield j,c,'two_joined'
            if j and right[j-1] in NUM:
                for c in labels[j]:yield j,c,'two'
            for r in range(j+1,len(right)):
                for c in sorted(labels[j]&labels[r]):yield j,c,'repeat'
    return sorted(set(hits()))


def names(left,right):
    pairs=one_side(right)
    if not pairs:return []
    return sorted({(j-6+6-len(left),i+1,a,b,how)
     for j,letters in enumerate(desc(left))for a in letters for i,b,how in pairs})


def generate(raw,panels=('BB','BH','AB')):
    buf=[]
    for ln in (raw/'forms.tsv').open():
        if ln[:2]not in panels:continue
        h,p,*w=ln.split()
        if buf and h!=buf[-1][0]:
            yield buf
            buf=[]
        buf.extend((h,int(p),j,x,normalize(x)) for j,x in enumerate(w,1))
    if buf:yield buf


def make(raw,out,private):
    keys=[]
    meta={d['pin']:d['family']for d in read(raw/'records.csv')}
    cases=[];side=[];near=[];seen=Counter()
    for buf in generate(raw):
        words=[r[-1]for r in buf]
        for i,(h,p,w,x,t) in enumerate(buf):
            def loc():return dict(pin=h,family=meta[h],p=p,w=w)
            def text(n):return ' '.join(r[3]for r in buf[max(i-n,0):i+n+1])
            if h.startswith('BB') and LOC.search(t):
                q=[j-i for j in range(max(i-25,0),min(i+26,len(buf))) if CALC.search(words[j])]
                if q:
                    near.append(dict(**loc(),root=t,offsets=' '.join(map(str,q)),snippet=text(26)))
            if not ('بين'in t or 'ميان'in t)or H.fullmatch(t)is None:continue
            seen[h[:2]]+=1
            l,r=words[max(i-6,0):i],words[i+1:i+7]
            c=names(l,r)
            if c:
                for a,b,x,y,m in c:
                    cases.append(dict(**loc(),hinge=t,middle=a,flank=b,method=m,inner=x,outer=y,result=y+x+y,
                                 value=abjad(y+x+y),snippet=text(14)))
            if any(v.endswith(UNSPEC) for v in r)or any(v in ('دو','هردو') and j+1<len(r)and r[j+1].startswith(('نقط','حرف','اسم','كلم')) for j,v in enumerate(r)):
                side.append(dict(**loc(),hinge=t,left=''.join(sorted(set(chain.from_iterable(desc(l))))),snippet=text(15)))
    for e,b in [(cases,'enclosed'),(side,'enclosed-other'),(near,'enclosed-kasr')]:
        print(b,len(e),Counter(d['pin'][:2]for d in e))
        deck=list(dict.fromkeys(r['snippet']for r in e))
        random.Random(27168).shuffle(deck)
        for i,s in enumerate(deck,1):
            r=next(r for r in e if r['snippet']==s)
            keys.append(dict(panel=b.removeprefix('enclosed-') if '-' in b else 'primary',
                             case='E%02d'%i,pin=r['pin'],p=r['p'],w=r['w'],
                             paths=sum(x['snippet']==s for x in e)))
        write(private/(b+'.csv'),e)
        write(out/(b+'.csv'),[{k:v for k,v in d.items() if k!='snippet'}for d in e])
    review=read(Path(__file__).resolve().parent/'data'/'enclosed-review.csv')
    assert len(keys)==len(review)
    for a,q in zip(keys,review):
        assert all(str(v)==q[k]for k,v in a.items()),(a,q)
    print('hinges',seen)


if __name__=='__main__':make(*map(Path,sys.argv[1:]))
