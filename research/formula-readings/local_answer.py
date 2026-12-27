"""Does the immediately following call supply the word marked with a number?
python3 -B local_answer.py COLLECTION OUT
"""
from numbered_score import letters,total,Counter,write,sys,Path,checksum,defaultdict
from heading import num,re
from bisect import bisect_left
from functools import cache
import random

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'partial-inventory'))
from inventory import records,paragraphs

note=re.compile(r'\[[^\[\]]*\]')
item=re.compile(r'\d+|[^\s\d]+')
clean=cache(letters)


def tokens(ps):
    """Keep the notes out of the reading input, with the offsets unchanged."""
    words=[];slots=[];calls=[];last_num=False
    for j,t in enumerate(ps,1):
        s=note.sub(lambda m:' '*len(m[0]),t)
        a=len(words);k=0
        for m in item.finditer(s):
            x=m[0]
            if x.isdecimal():
                k+=1
                if last_num:slots[-1]['compound']=1
                slots.append(dict(p=j,k=k,start=m.end(),i=len(words),v=num(x),
                                  compound=int(last_num)))
                last_num=True
            elif w:=clean(x):
                last_num=False
                if w=='يا':calls.append(len(words))
                words.append((j,w))
        if len(words)>a and words[-1][1]=='يا':
            assert calls[-1]==len(words)-1
            # The nearest call lacks a word. Keep it. It must block later calls.
    return words,slots,calls


def select(pin,ps):
    words,slots,calls=tokens(ps)
    for t in slots:
        p,k,i,v=t['p'],t['k'],t['i'],t['v']
        if v[0]=='0'or len(v)>4 or not 1<=int(v)<=1999:continue
        b=bisect_left(calls,i)
        def word(c):
            if c<0 or c>=len(calls):return (-1,0,'',0,0)
            j=calls[c];d=j-i+1 if j>=i else i-j
            if d>150 or j+1==i or j+1>=len(words)or words[j][0]!=words[j+1][0]:
                return (-1,0,'',0,0)
            w=words[j+1][1]
            return (words[j][0],d,w,total(w),int(total(w)==int(v)))
        p1,d1,w1,n1,h1=word(b)
        p2,d2,w2,n2,h2=word(b+1)
        pb,db,wb,nb,hb=word(b-1)
        ex=int(pin!='BH00177'and v not in ('66','669','9')and not t['compound'])
        context=' '.join(w for j,w in words[max(0,i-30):i])+'|'+\
                ' '.join(w for j,w in words[i:i+151])
        yield dict(pin=pin,p=p,k=k,v=int(v),i=i,compound=t['compound'],
                   keep=ex,before=words[i-1][1]if i else '',prior_p=pb,prior_d=db,
                   prior_n=nb,prior=hb,p1=p1,d1=d1,n1=n1,hit=h1,p2=p2,d2=d2,n2=n2,
                   twice=int(h1 and w2==w1),sha256=checksum(v+'|'+context),
                   answer=w1 if h1 else '',prior_answer=wb if hb else '',
                   _end=t['start'])


def score(z,ps):
    # Only consulted after the call selections, including any abstentions.
    s=ps[z['p']-1][z.pop('_end'):]
    m=re.match(r'\s*\[([^\[\]]*)\]',s)
    w=letters(m[1])if m else ''
    z['gloss']=int(bool(m))
    z['exact']=int(bool(w)and w==z['answer'])
    z['prior_exact']=int(bool(w)and w==z['prior_answer'])
    return z


def shuffle(rows):
    rng=random.Random(14150)
    groups=defaultdict(list)
    for s in rows:groups[len(str(s['v']))].append(s)
    pair=[([q['v']for q in ys],[q['n1']for q in ys])for d,ys in sorted(groups.items())]
    real=sum(x['hit']for x in rows)
    counts=Counter()
    for r in range(19999):
        matches=0
        for a,b in pair:
            rng.shuffle(a);matches+=sum(x==y for x,y in zip(a,b))
        counts[matches]+=1
    tail=sum(n for v,n in counts.items()if v>=real)
    print('distinct',len(rows),'actual',real,'tail',tail,'p',(tail+1)/20000)
    return [dict(matches=v,times=n,observed=real,tail=tail)for v,n in sorted(counts.items())]


def checks():
    p=['يا حبيب محمد ۱۴ [جواد] رضي','هو يا جواد يا جواد']
    r=score(next(select('TEST',p)),p)
    assert (r['answer'],r['twice'],r['exact'],r['prior_n'])==('جواد',1,1,22)
    assert not next(select('TEST',['١٤ يا','جواد يا جواد']))['hit']
    assert not next(select('TEST',['١٤ '+'في '*150+'يا جواد']))['hit']
    assert next(select('TEST',['١٤ '+'في '*149+'يا جواد']))['hit']
    assert not any(r['keep']for r in select('TEST',['١٤ ٢٣ يا جواد']))
    assert not next(select('TEST',['١٤ [يا جواد] يا علي يا جواد']))['hit']


def run(folder,out):
    checks()
    y=[]
    for h,m,t in records(folder):
        if not re.search(rb'[0-9]|\xd9[\xa0-\xa9]|\xdb[\xb0-\xb9]',t):continue
        ps=paragraphs(t)
        qs=list(select(h,ps))
        y.extend(score(z,ps)for z in qs)
    write(out/'local-answer.csv',y)
    for name,sub in [('full',y),('other',[q for q in y if q['keep']])]:
        for g in ['BB','BH']:
            a=[x for x in sub if x['pin'].startswith(g)]
            print(name,g,len(a),sum(bool(q['d1'])for q in a),
                  [sum(q[k]for q in a)for k in ['hit','twice','prior','exact','prior_exact']],
                  Counter(q['v'] for q in a if q['hit']).most_common(10))
    panel=list({q['sha256']:q for q in y if q['keep']and q['d1']}.values())
    write(out/'local-answer-null.csv',shuffle(panel))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
