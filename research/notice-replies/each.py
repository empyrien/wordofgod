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


def index16(items):
    idx=defaultdict(list)
    for key,(_,left,right,sep) in items.items():
        for side,q in enumerate((left,right)):
            if len(q)!=100:continue
            for i in range(len(q)-15):
                idx[q[i:i+16]].append((key,side,i))
    return idx


def anchored(text,idx,items):
    windows=defaultdict(set)
    for j in range(len(text)-15):
        for key,side,i in idx.get(text[j:j+16],()):
            windows[key,side].add(j-i)
    selected=defaultdict(set)
    for (key,side),starts in windows.items():
        q=items[key][side+1]
        for k in starts:
            lo,hi=max(0,k-12),min(len(text),k+112)
            if hi-lo<88:continue
            d,t=U.least(q,text[lo:hi])
            if d>12:continue
            end=lo+t
            e,n=U.least(q[::-1],text[lo:end][::-1])
            assert e==d
            start=end-n
            if any(q[i:i+16] in text[start:end] for i in range(85)):
                selected[key,side].add((start,end,d))
    for key in sorted({k for k,s in selected}):
        for a,b,d in sorted(selected[key,0]):
            for c,e,f in sorted(selected[key,1]):
                if 0<=c-b<=20000:
                    yield key,a,b,c,e,d,f,c-b-items[key][3]


def check_search():
    from random import Random
    rng=Random(1818)
    left,right=[''.join(rng.choices('abcdefghijklmnopqrstuvwxyz',k=100)) for _ in range(2)]
    items={'one':('',left,right,169)}
    idx=index16(items)
    for size in [169,369,20000,20001]:
        for cost in [0,3,12,13]:
            s=left[:23]+'!'*cost+left[23+cost:]+'/'*size+right
            result=list(anchored(s,idx,items))
            if size>20000 or cost>12:assert not result
            else:assert result==[('one',0,100,100+size,200+size,cost,0,size-169)]
    assert not list(anchored(right+left,idx,items))
    assert not list(anchored(left+'#'*120,idx,items))
    return 18


def test(docs,more,raw,recorded,out):
    checks=check_search()
    items,table=collect(docs,more)
    with (recorded/'notices.csv').open() as f:
        assert list(csv.reader(f))[1:]==[list(map(str,r)) for r in table]
    forecasts={}
    for reader in ['opus','sol']:
        with (recorded/(reader+'.csv')).open() as f:
            rows=list(csv.DictReader(f))
            forecasts[reader]={r['key']:r for r in rows}
            assert len(rows)==57 and forecasts[reader].keys()==items.keys()
    info={k:(arm,v,prior) for k,arm,v,p,para,i,a,b,prior,t in table}
    chosen=set()
    for key in items:
        o,s=[forecasts[j][key] for j in ['opus','sol']]
        if o['status']==s['status']=='list' and int(o['n'])==int(s['n'])>=2:chosen.add(key)
    idx=index16(items)
    rec={r['pin']:r['family'] for r in csv.DictReader((raw/'records.csv').open())}
    found=[]
    records=0
    for p,w in read(raw):
        if not re.fullmatch('BH[0-9]+',p):continue
        records+=1
        text=''.join(w)
        for key,a,b,c,e,d,f,excess in anchored(text,idx,items):
            arm,v,prior=info[key]
            exclude=int(prior or rec[p] in ('BH00027','BH00180'))
            found.append([key,arm,v,p,rec[p],a,b,c,e,d,f,excess,int(excess>=200),
                          int(key in chosen),exclude])
    assert records==11659 and len(chosen)==9
    out.mkdir()
    U.write(out,'positions.csv','key arm volume host family a b c e edits_L edits_R excess expanded agreed excluded',found)
    decisions=[]
    for k in sorted(items):
        arm,v,prior=info[k]
        o,s=[forecasts[j][k] for j in ['opus','sol']]
        pins=sorted({r[3] for r in found if r[0]==k})
        bigger=sorted({r[3] for r in found if r[0]==k and r[-3]})
        decisions.append([k,arm,v,prior,o['n'],s['n'],int(k in chosen),' '.join(pins),' '.join(bigger)])
    U.write(out,'outcomes.csv','key arm volume prior opus sol agree linked bigger',decisions)
    summary=dict(checks=checks,records=records,notices=len(items),agreed=len(chosen),
                 arms=Counter(v[0] for v in info.values()),
                 linked=sum(bool(r[-2]) for r in decisions),longer=sum(bool(r[-1]) for r in decisions),
                 known=any(r[-1] and r[3] for r in decisions),
                 possible_new_families=sorted({r[4] for r in found if r[-3] and r[-2] and not r[-1]}))
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Use assertions')
    fn={'prepare':prepare,'test':test}[sys.argv[1]]
    fn(*(Path(p) for p in sys.argv[2:]))
