"""Apply the declared distributive trigger. Only offsets and judgments are public.
python3 -B each.py prepare DOCS MORE PRIVATE
python3 -B each.py test DOCS MORE RAW RECORDED OUT
"""
import csv,json,sys,re
from bisect import bisect_left,bisect_right
from collections import defaultdict,Counter
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'letter-packet'))
from packet import U,extra,scan,read


def sha(s):return sha256(s.encode()).hexdigest()


def cues(text):
    allhits=[]
    for m in re.finditer('هريك|هركدام',text):
        a,b=m.span()
        active=text[max(0,a-5):a]=='مخصوص' and m.group()=='هريك'
        for j in re.finditer('لوح',text[max(0,a-60):b+60]):
            x=max(0,a-60)+j.start()
            y=x+3
            after=re.search('نازل|ارسال',text[y:y+90])
            before=re.search('نازل|ارسال',text[max(0,x-90):x])
            if after or before:
                primary=bool(active and x>=b and after)
                allhits.append((a-5 if primary else a,b,primary))
    groups=[]
    for c in sorted(set(allhits)):
        if not groups or c[0]-groups[-1][-1][0]>100:
            groups.append([])
        groups[-1].append(c)
    return [min(g,key=lambda t:(not t[2],t[0])) for g in groups]


def collect(docs,more):
    assert cues('الفمخصوصهريكلوحنازلوارسالشد')==[(3,12,True)]
    assert cues('لواحنازلبرايهركدام')==[]
    assert cues('لوحنازلبرايهركدام')[0][2] is False
    assert not cues('لوحبرايهريكنامه')
    results={}
    table=[]
    count=0
    for library in (scan.sources(docs),extra(more)):
        for v,words in library:
            count+=1
            s=''.join(t for t,p,n in words)
            ends=list(accumulate(len(t) for t,p,n in words))
            for a,b,kind in cues(s):
                i=bisect_right(ends,a)
                j=bisect_left(ends,b)+1
                display=(' '.join(w for w,p,n in words[max(0,i-100):i])+' [ '+
                         ' '.join(w for w,p,n in words[i:j])+' ] '+
                         ' '.join(w for w,p,n in words[j:j+25]))
                key=sha(display)[:10]
                l,r=s[max(a-135,0):max(a-35,0)],s[b+125:b+225]
                arm='primary' if kind else 'broad'
                indicator=int(v==18 and 81674<=i<=81724)
                table.append([key,arm,v,words[i][1],words[i][2],i+1,a,b,indicator,sha(display)])
                results[key]=(display,l,r,b+125-(a-35))
    assert count==49 and sum(r[-2] for r in table)==1
    return results,table


def prepare(docs,more,out):
    items,table=collect(docs,more)
    out.mkdir()
    U.write(out,'notices.csv','key arm volume page paragraph token start stop prior sha256',table)
    with (out/'letters.txt').open('x') as f:
        for k,(display,l,r,size) in sorted(items.items()):
            print(k,display,sep='\t',file=f)
    print('By arm',Counter(r[1] for r in table),'unique',len(items))


if __name__=='__main__':
    if not __debug__:raise ValueError('Use assertions')
    fn={'prepare':prepare}[sys.argv[1]]
    fn(*(Path(p) for p in sys.argv[2:]))
