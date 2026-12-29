"""Keep both ends, including copies where the heading is missing.
python3 -B heading_sides.py RAW PREP PAGE_SEEK OUT
"""
from heading import letters,read,write,Path,sys,defaultdict,Counter,signs,exact,num,paras,re
from page_words import locate,accumulate,bisect_right,get
from bisect import bisect_left
from itertools import groupby


def tokens(path):
    page=0;words=[];parts=[]
    for k,t in enumerate(paras(path)):
        s=num(t)
        z=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',s)
        if z:page=int(z[1]or z[2]);s=s[z.end():]
        x=[v for w in s.split()if (v:=letters(w))]
        if x:parts.append((page,k,''.join(x)))
        words.extend(x)
    return words,parts


def right_window(w,ends,start,stop):
    # Keep any fractional token exactly to the letter limits.
    if start==stop:return []
    u=bisect_right(ends,start);v=bisect_left(ends,stop)
    a=start-(ends[u-1]if u else 0)
    b=stop-(ends[v-1]if v else 0)
    if u==v:return [w[u][a:b]]
    if v-u>=120:return w[v-119:v]+[w[v][:b]]
    return [w[u][a:]]+w[u+1:v]+[w[v][:b]]


def sides(w,ends,c):
    a=int(c['offset']);u=int(c['begin']);b=int(c['end'])
    left=right_window(w,ends,0,a)
    right=right_window(w,ends,u,b)
    return dict(before_n=len(left),before=signs(' '.join(left))[2],
                after_n=len(right),after=signs(' '.join(right))[2])


def conditional(rows,receipts):
    main=[r for r in rows if r['main']]
    for fields in [('recipient',),('recipient','opening','bin'),('before','volume','opening','bin'),
                   ('volume','opening','bin'),('before',)]:
        g=defaultdict(list)
        for r in main:
            key=tuple(receipts[r['pin']]if s=='recipient'else r[s] for s in fields)
            if ''in key:continue
            g[key].append(r)
        total=sum(len(s)for s in g.values())
        markers=sum(r['header']for s in g.values()for r in s)
        for target in ('last120','after','before'):
            groups={key:[{**r,'last120':r[target]}for r in s]for key,s in g.items()}
            x,free,p=exact(groups)
            yield dict(condition=' '.join(fields),outcome=target,n=total,k=markers,observed=x,
                common=sum(0<sum(r['header']for r in g0)<len(g0)for g0 in g.values()),
                exchangeable=free,p=p)


def clipped(doc,i,j):
    at=0
    for p,k,s in doc:
        end=at+len(s)
        if end>i and at<j:
            yield (p,k,s[max(0,i-at):min(len(s),j-at)])
        at=end
        if at>=j:return


def patches(prog,doc,c,ps):
    tag=dict(id=c['id'],pin=c['pin'],volume=c['volume'],header=c['header'])
    work=''.join(ps.values())
    q={'end180':work[-180:]}if len(work)>=180 else {'first94':work[:94],'end94':work[-94:]}
    for z in locate(prog,doc,q):
        yield dict(**tag,part=z.pop('pin'),delta=z['end']-int(c['end']),local=0,gap=0,**z)
    base=int(c['offset'])
    window=list(clipped(doc,base,base+2*len(work)+500))
    seq=[]
    for z in locate(prog,window,ps):
        for k in ('begin','end'):z[k]+=base
        seq.append(dict(**tag,part=z.pop('pin'),delta=z['end']-int(c['end']),local=1,gap=0,**z))
    gap=0;index=0
    for ok,g in groupby(seq,key=lambda z:z['pass80']):
        run=list(g)
        has_flanks=index>0 and index+len(run)<len(seq)
        if has_flanks and not ok and len(run)>=2 and sum(z['n']for z in run)>=180:
            gap+=1
            for z in run:z['gap']=gap
        yield from run
        index+=len(run)


def run(raw,prep,prog,out):
    result=[];detail=[];byvol=defaultdict(list)
    labels={r['id']:r for r in read(out/'heading-lookup.csv')}
    scores={r['id']:r for r in read(out/'heading-read.csv')if r['arm']=='main'}
    missing=defaultdict(dict)
    for z in read(out/'heading-check.csv'):
        byvol[z['volume']].append(z)
        if z['main']=='1' and z['pass80']=='0':missing[z['pin']]={}
    for line in (raw/'forms.tsv').open():
        if line[:7]in missing:
            h,p,*w=line.split()
            if z:=letters(''.join(w)):missing[h][int(p)]=z
    assert len(missing)==12
    for r in read(prep/'witness-manifest.tsv','\t'):
        v=r['witness']
        if v not in byvol:continue
        w,doc=tokens(Path(r['docx']));ends=list(accumulate(map(len,w)))
        for c in byvol[v]:
            i=c['id'];j=labels[i];s=scores.get(i)
            row=dict(id=i,pin=c['pin'],volume=v,page=c['page'],header=int(c['header']),
                     family=c['family'],opening=j['opening'],main=int(c['main']),pass80=int(c['pass80']),
                     bin=s['bin']if s else '',last120=int(s['last120'])if s else '',**sides(w,ends,c))
            result.append(row)
            if row['main']and not row['pass80']:
                detail.extend(patches(prog,doc,c,missing[c['pin']]))
    receipts={r['PIN']:r['Recipient'].strip() for r in read(raw/'catalog.csv')}
    control=list(conditional(result,receipts))
    write(out/'heading-sides.csv',result)
    write(out/'heading-controls.csv',control)
    write(out/'heading-ends.csv',detail)
    for p in [1,0]:
        print(p,Counter((r['header'],r['before'],r['after'])for r in result if r['main']==p))
    for r in detail:
        if not r['local']: print(r['pin'],r['ratio'],r['last'],r['delta'])
    print(Counter((r['pin'],r['gap'])for r in detail if r['gap']))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
