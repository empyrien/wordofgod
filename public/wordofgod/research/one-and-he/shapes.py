"""Test the formula and the explicit eleven-stage interval in the pinned collection."""
from collections import defaultdict,Counter
from bisect import bisect_right
import re,sys,json
from pathlib import Path
from between import HERE,normalize,records,paragraphs,forms,positions,tokens

def has(w,ex):
    return bool(ex.search(w))
NAMES={k:re.compile(r'^(?:[وف])?(?:ال)?(?:'+alts+r')$') for k,alts in (
    ('one','واحد'),('single','وحيد'),('alif','الف'),('ba','باء|با'),('ya','ياء|يا'),('lam','لام'),
    ('eight','ثمان|ثمانيا|ثمانيه|ثمانية|ثماني|ثمان|ثمن|هشت|هشتم|8'),
    ('three','ثلث|ثلثه|ثلثة|ثلاث|ثلاثة|ثلاثه|سه|سوم|3'),('except','الا'))}
MARK=re.compile(r'(?:[مت]شدد|تشديد|شدة|شده|الشدد|مضعف|تضعيف)')
MAKE=re.compile(r'(?:بدل|تبديل|جعل|تغيير|غير|قلب|بديل|كرد|نمود|گردان|برگرد|ساخت)')
NUM=re.compile(r'رقم|رقوم')
def detect(t):
    s=set(t)
    def has_word(k):return any(NAMES[k].fullmatch(x) for x in s)
    a=' '.join(t)
    if 'هندس' in a and NUM.search(a):yield ['writing']
    if MARK.search(a) and has_word('lam') and has_word('three') and has_word('alif'):yield ['double']
    if has_word('eight') and has_word('except') and positions(t).get('19'):yield ['eight']
    if not has_word('alif'):return
    names=has_word('one') and has_word('single')
    for k in ('ba','ya'):
        if not has_word(k):continue
        if names:yield ['names',k]
        for i,x in enumerate(t):
            if not NAMES['alif'].fullmatch(x):continue
            for j in range(max(0,i-12),min(i+13,len(t))):
                if not NAMES[k].fullmatch(t[j]):continue
                span=t[max(0,min(i,j)-4):max(i,j)+5]
                if any(MAKE.search(w) for w in span):
                    yield ['make',k,i+1,j+1,t[j].endswith(('يا','با'))]
def intervals(w):
    for a,b in (('الموت','البعث'),('موت','بعث')):
        for x,y in ((a,b),(b,a)):
            indices=[j for j,s in enumerate(w) if s==y]
            for i,t in enumerate(w):
                if t!=x:continue
                k=bisect_right(indices,i)
                if k<len(indices) and indices[k]-i<=60:yield x,i,indices[k]

def run(f):
    qs=[]
    intervals_found=[]
    summary=defaultdict(Counter)
    distinct=defaultdict(set)
    counts=defaultdict(Counter)
    for k,m,b in records(f):
        whole=[]
        off=[]
        for p,para in enumerate(paragraphs(b),1):
            off.append(len(whole))
            whole.extend(normalize(para).split())
            for res in detect(list(tokens(para))):
                counts[k[:2]]['-'.join(res[:2])]+=1
                qs.append([k,p,*res])
        for x,i,j in intervals(whole):
            p=bisect_right(off,i)
            q=bisect_right(off,j)
            if k=='BB00003' and p==3956 and q==p:continue
            length=j-i+1
            label=k[:2]+' '+x
            summary[label][str(length)]+=1
            distinct[label].add(tuple(whole[i+1:j]))
            intervals_found.append([k,p,i-off[p-1]+1,q,j-off[q-1]+1,x,length])
    return dict(queries=sorted(qs),counts=counts,spans=sorted(intervals_found),lengths=summary,
                distinct={key:len(z) for key,z in distinct.items()})
if __name__=='__main__':
    assert list(intervals(['موت','موت','بعث','موت']))==[('موت',0,2),('موت',1,2),('بعث',2,3)]
    d=run(Path(sys.argv[1]))
    p=HERE/'shapes.json'
    data=json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n'
    if '--create' in sys.argv:
        with p.open('x') as s:s.write(data)
    else:assert data==p.read_text()
    print(dict(d['counts']),d['distinct'])
    print({k:[sum(s.values()),[s[str(j)] for j in range(6,17)]] for k,s in d['lengths'].items()})
    print([r for r in d['queries'] if r[2] in ('double','writing','names')][:45])
    print([r for r in d['spans'] if 11<=r[-1]<=13][:12])
