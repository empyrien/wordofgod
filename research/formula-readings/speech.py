"""Search for previously fixed 74-letter prompts. NO following words in the location step.
python3 -B speech.py RAW PREP PAGE_SEEK OUT
"""
from page_words import read,letters,Path,sys,write,docs,locate,defaultdict
from itertools import groupby
from functools import cache

norm=cache(letters)
APA={'الهي','اللهم'}
CALLS={'قل','وقل'}


def records(raw):
    lang={m['PIN']:m['Language']for m in read(raw/'catalog.csv')}
    family={z['pin']:z['family']for z in read(raw/'records.csv')}
    items=[]
    for h,lines in groupby((s for s in(raw/'forms.tsv').open()if s.startswith('BH')),lambda s:s[:7]):
        tokens=[];address=[]
        for s in lines:
            _,p,*w=s.split()
            for n,v in enumerate(w,1):
                v=norm(v)
                if v:
                    tokens.append(v);address.append((int(p),n))
        for i,word in enumerate(tokens[:-1]):
            if word not in CALLS or tokens[i+1]not in APA:continue
            q=''.join(tokens[max(0,i-73):i+1])[-74:]
            p,k=address[i]
            a,b=address[i+1]
            r=dict(id=f'{h}-{p}-{k}',work=h,family=family[h],lang=lang[h],p=p,w=k,
                   next_p=a,next_w=b,n=len(q),room=len(tokens)-i-1)
            items.append((r,q))
    return sorted(items,key=lambda z:(z[0]['work'],z[0]['p'],z[0]['w']))


def bank(raw):
    seen=set();halves=set()
    out=[];queries={}
    for r,q in records(raw):
        f=r['family']
        x={q[:37],q[37:]}
        cause=('short'if r['n']!=74 or r['room']<38 else 'prior'if f in ('BH00009','BH00028')else
               'family'if f in seen else 'overlap'if x&halves else 'keep')
        if cause=='keep':
            queries[r['id']]=q
            halves.update(x)
        if cause in ('keep','overlap'):seen.add(f)
        out.append(dict(**r,why=cause))
    return out,queries


def run(raw,prep,prog,out):
    from collections import Counter
    candidates,queries=bank(raw)
    print('candidates',len(candidates),'counts',Counter(r['why']for r in candidates),flush=True)
    write(out/'speech-prompts.csv',candidates)
    if not queries:return
    rows=[]
    good=defaultdict(list)
    for v,doc in docs(prep):
        if v in (19,32):continue
        for r in locate(prog,doc,queries):
            assert r['n']==74
            hit=int(r['edit']<=11)
            if hit:good[r['pin']].append(v)
            rows.append(dict(volume=v,hit=hit,**r))
    assert len(rows)==51*len(queries)
    write(out/'speech-lookup.csv',rows)
    summary=[]
    for r in candidates:
        if r['why']!='keep':continue
        where=sorted(good[r['id']])
        summary.append(dict(id=r['id'],family=r['family'],lang=r['lang'],hits=len(where),
                         source=where[0]if where else '',dest=where[-1]if len(where)>1 else '',
                         editions=' '.join(map(str,where))))
    write(out/'speech-lock.csv',summary)
    print(Counter(m['hits']for m in summary))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
