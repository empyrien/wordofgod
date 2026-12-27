"""Predefined exact dates, physical runs and independent word predictions.
python3 -B dated_order.py RAW PREP OUT
"""
from heading import read,write,letters,Path,sys,re,Counter,defaultdict
from functools import cache
from itertools import groupby
from math import factorial

SEEN='1302-02-11'
date=re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2})(?: +\[[^?\[\]]+\])?')
citation=re.compile(r'INBA(\d{2,3}):(\d+)([a-w]?)(x?)')
norm=cache(letters)


def parse(s):
    m=date.fullmatch(s.strip())
    if not m:return ''
    y,a,b=map(int,m[1].split('-'))
    return m[1]if y and 1<=a<=12 and 1<=b<=30 else ''


def table(raw,prep):
    vols={int(r['witness'])for r in read(prep/'witness-manifest.tsv','\t')}
    dates={};counts={};pages=defaultdict(dict)
    for r in read(raw/'catalog.csv'):
        h=r['PIN']
        if not h.startswith('BH'):continue
        dates[h]=parse(r['Date'])
        n=r['Word count'].replace(',','')
        counts[h]=int(n)if n.isdecimal()else -1
        for m in citation.finditer(r['Manuscripts']):
            v=int(m[1])
            if v not in vols:continue
            slot=(int(m[2]),m[3],int(bool(m[4])))
            pages[v][h]=min(slot,pages[v].get(h,slot))
    return dates,counts,pages


def series(dates,counts,pages):
    for vol,items in sorted(pages.items()):
        order=sorted(items,key=lambda h:(items[h][:2],h))
        ties=Counter(items[h][:2]for h in order)
        for d in sorted({dates[h]for h in order if dates[h]}):
            candidates=[h for h in order if dates[h]==d]
            report=min(candidates,key=lambda h:(-counts[h],h))
            if counts[report]<650 or len(candidates)<3:continue
            def take(h):return dates[h]==d and 0<=counts[h]<counts[report]
            no=0
            for ok,neighbors in groupby([h for h in order if h!=report],key=take):
                members=list(neighbors)
                if not ok or len(members)<2:continue
                no+=1
                tie=int(any(ties[items[h][:2]]>1 for h in members)or
                        sum(counts[h]==counts[report]for h in candidates)>1)
                yield dict(group=f'{vol}.{d}.{no}',volume=vol,date=d,
                           parent=report,ambiguous=tie,exposed=int(d==SEEN),
                           members=members,n=len(members))


def corpus(raw,dates,keep):
    doc=Counter();same=defaultdict(Counter)
    text=defaultdict(list)
    paras=defaultdict(list)
    with (raw/'forms.tsv').open()as f:
        for h,b in groupby(f,key=lambda l:l[:7]):
            if not h.startswith('BH'):continue
            names=set()
            for line in b:
                k,p,*x=line.split()
                q=[v for w in x if(v:=norm(w))]
                names.update(q)
                if h in keep:
                    text[h].extend(q)
                    paras[h].extend([p]*len(q))
            if names:
                doc.update(names)
                if dates[h]:same[dates[h]].update(names)
    return doc,same,text,paras


def names(body,para):
    s=''.join(body)
    aims=['جبار','عزيزالله','روحالله','محمدباقر','استادجبار','محمدباقربيگ']
    for w in aims:
        matches=list(re.finditer(w,s))
        fo=' '.join(str(m.start())for m in matches)
        entry=0;where=[]
        for j,t in enumerate(body):
            for m in matches:
                if entry<=m.start()<entry+len(t):where.append(para[j])
            entry+=len(t)
        yield dict(pin='BH00051',expected=w,found=len(matches),in_paragraph=' '.join(where),letters=fo)


def choose(r,doc,same,text,pages,paras,cap):
    d=r['date'];group=r['members'];parent=r['parent']
    hits=Counter(w for h in group for w in set(text[h]))
    source=text[parent]
    rows=[];order=[]
    for i,h in enumerate(group):
        v=pages[r['volume']][h]
        c=[(doc[w]-same[d][w],j,w)for j,w in enumerate(text[h][:100],1)if j>=8 and
           len(w)>=4 and hits[w]==1 and 2<=doc[w]-same[d][w]<=cap]
        freq,j,w=min(c,default=(0,0,''))
        k=source.index(w)+1 if w and w in source else 0
        if k:order.append(k)
        rows.append(dict(group=r['group'],index=i+1,pin=h,page=v[0],letter=v[1],excerpt=v[2],
                         size=len(text[h]),word=j,value=w,frequency=freq,choices=len(c),
                         first=k,paragraph=paras[parent][k-1]if k else 0))
    n=len(group)
    summary={k:v for k,v in r.items()if k!='members'}
    scores=dict(**summary,report_words=len(source),available=sum(bool(x['word'])for x in rows),
                present=len(order),ordered=int(len(order)==n and order==sorted(order)),
                direction=int(len(order)>=2 and order==sorted(order)),
                denominator=factorial(len(order))if len(order)>1 else '',
                sequence=' '.join(group))
    return rows,scores


def run(raw,prep,out):
    assert parse('1302-02-11 [1884-Nov-30]')==SEEN and not parse('1302-02-11 ?')
    dates,counts,pages=table(raw,prep)
    work=list(series(dates,counts,pages))
    keep={'BH00051'}
    for r in work:keep.update([r['parent'],*r['members']])
    doc,same,text,paras=corpus(raw,dates,keep)
    print('dated inventory',len(dates),sum(bool(q)for q in dates.values()),len(pages),len(work))
    info=list(names(text['BH00051'],paras['BH00051']))
    write(out/'dated-names.csv',info)
    cover=[]
    for vol,at in sorted(pages.items()):
        for k,place in sorted(at.items(),key=lambda v:(v[1][:2],v[0])):
            cover.append(dict(vol=vol,pin=k,date=dates[k],words=counts[k],page=place[0],
                              letter=place[1],excerpt=place[2]))
    write(out/'dated-pages.csv',cover)
    sums=[];detail=[]
    for r in work:
        q,z=choose(r,doc,same,text,pages,paras,len(dates)//100)
        if z['exposed']: # make the date available for inspection but not a second test
            continue
        sums.append(z);detail+=q
    write(out/'dated-groups.csv',sums);write(out/'dated-words.csv',detail)
    print(Counter((r['ambiguous'],r['n'],r['available'],r['present'],r['ordered'])for r in sums))
    print(sorted(set(t['sequence']for t in sums if t['ordered'])))
    print('known',[(v['expected'],v['found'])for v in info])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
