"""Can petition words locate replies without names?
python3 -B requests_test.py RAW DOCS PACKET OUT
"""
from pathlib import Path
from itertools import groupby,accumulate
from collections import Counter,deque
from math import comb
import sys,csv,json
from packet import U,scan,HOST
from bisect import bisect_right

FORMS=[g.split() for g in ['عفو','غفران تغفر','تاييد تايد تويد تويدني','بركت بركة','استقامت استقامة',
        'توفيق','ثبات','هدايت هداية','رحمت رحمة','عنايت عناية عنايات','نصرت نصرة','عزت عزة',
        'قدرت قدرة','مغفرت مغفرة','سعادت سعادة','شفا شفاء','حفظ','صبر','رضا رضاء','فضل','فيض']]


def vocabulary(strict=False):
    d={}
    for i,g in enumerate(FORMS,1):
        for form in g[:1] if strict else g:
            for pre in ('','و','ف'):
                for article in ('','ال'):
                    assert d.setdefault(pre+article+form,i)==i
    return d


def key(t):
    return '.'.join(map(str,t))


def read(raw):
    rows=(line.split() for line in (raw/'forms.tsv').open() if line.startswith('BH'))
    for p,lines in groupby(rows,key=lambda r:r[0]):
        yield p,[(int(n),[v for s in w if (v:=U.letters(s))]) for _,n,*w in lines]


def lists(words,vocab):
    for i,x in enumerate(words[:-1]):
        if x!='طلب' or words[i+1] not in vocab:continue
        which=[vocab[words[i+1]]]
        j=i+2
        while j<len(words):
            if words[j]=='و' and j+1<len(words) and words[j+1] in vocab:
                j+=1
            elif not(words[j].startswith('و') and words[j] in vocab):break
            which.append(vocab[words[j]])
            j+=1
        if len(set(which))>=3:yield i,which


def find(pairs,target):
    q=deque()
    counts=Counter()
    best=None
    for pos,g in pairs:
        if g not in target:continue
        q.append((pos,g))
        counts[g]+=1
        while q and counts[q[0][1]]>1:
            counts[q.popleft()[1]]-=1
        if len(counts)==len(target):
            n=pos-q[0][0]+1
            if n<=256 and (not best or n<best[0]):
                best=(n,q[0][0],pos+1,key(j for i,j in q))
    return best


def seen(forms,words):
    return [(i,forms[w]) for i,w in enumerate(words) if w in forms]


def main(raw,docs,packet,out):
    direct,wide=vocabulary(True),vocabulary()
    core=set(range(1,6))
    assert find([(0,1),(255,2)],{1,2})[0]==256
    assert not find([(0,1),(256,2)],{1,2})
    assert find([(0,1),(2,1),(3,2)],{1,2})[0]==2
    assert list(lists('طلب عفو وغفران و تاييد'.split(),wide))==[(0,[1,2,3])]
    family={r['pin']:r['family'] for r in csv.DictReader((raw/'records.csv').open())}
    old={p for p,f in family.items() if f==HOST}
    assert old=={HOST,'BH03388'}
    hits,asks,examples=[],[],[]
    records={}
    for p,pars in read(raw):
        w=[x for n,ws in pars for x in ws]
        pairs=seen(wide,w)
        records[p]=pairs
        if p!=HOST:
            for tag,tokens,required in [('strict',seen(direct,w),core),('all',pairs,core)]+[
                  ('minus'+str(g),pairs,core-{g}) for g in sorted(core)]:
                best=find(tokens,required)
                if best:hits.append([tag,p,family[p],*best])
        if p in old:
            other=w if p!=HOST else [t for n,ws in pars if 56<=n<=59 for t in ws]
            examples.append([p,len(other),key(j for i,j in seen(wide,other) if j in core),
                            *(find(seen(wide,other),core) or ('','','',''))])
            continue
        i=0
        for n,ws in pars:
            for start,kinds in lists(ws,wide):
                ok=(i>=256 and len(w)-i-len(ws)>=256)
                after,prior=w[i+len(ws):i+len(ws)+256],w[max(0,i-256):i]
                asks.append([p,family[p],n,i+start,key(kinds),int(ok),
                        int(set(kinds)<={g for pos,g in seen(wide,after)}) if ok else '',
                        int(set(kinds)<={g for pos,g in seen(wide,prior)}) if ok else ''])
            i+=len(ws)
    loc=[r for r in csv.DictReader((packet/'locations.csv').open()) if r['source']=='84' and r['unit']=='5']
    assert len(loc)==3
    vol=scan.typed_words(docs/'typed84.docx')
    end=list(accumulate(len(t) for t,p,l in vol))
    for r in loc:
        a=bisect_right(end,int(r['start']))
        b=bisect_right(end,int(r['stop'])-1)+1
        w=[t for t,p,l in vol[a:b]]
        pairs=seen(wide,w)
        examples.append(['84.'+r['page_start'],len(w),key(j for i,j in pairs if j in core),
                         *(find(pairs,core) or ('','','',''))])
    out.mkdir()
    U.write(out,'cases.csv','source words order span start stop minimal_order',examples)
    U.write(out,'candidates.csv','rule pin family span start stop minimal_order',sorted(hits))
    selected=set()
    tests=win=loss=both=0
    cross=[]
    for r in sorted(asks):
        use=r[5] and r[1] not in selected
        r.append(int(use))
        if not use:continue
        selected.add(r[1])
        a,b=r[6:8]
        tests+=1
        win+=a>b
        loss+=b>a
        both+=a==b==1
        kinds=set(int(k) for k in r[4].split('.'))
        for p,v in records.items():
            if p!=r[0] and p not in old and (hit:=find(v,kinds)):
                cross.append([r[0],r[2],p,int(family[p]==r[1]),*hit])
    U.write(out,'transfer.csv','pin family para start request complete after prior chosen',asks)
    U.write(out,'others.csv','pin para candidate same_family span start stop minimal_order',cross)
    summary=dict(records=len(records),known=Counter(r[0] for r in hits),
         families={t:len({f for z,p,f,*_ in hits if z==t}) for t in ['strict','all','minus1','minus2','minus3','minus4','minus5']},
         lists=len(asks),complete_families=tests,wins=win,losses=loss,both=both,neither=tests-win-loss-both,
         p=(sum(comb(win+loss,i) for i in range(win,win+loss+1))/2**(win+loss) if win+loss>=10 else None),
         other_matches=len(cross),same_family=sum(r[3] for r in cross))
    (out/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print(summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main(*(Path(a) for a in sys.argv[1:]))
