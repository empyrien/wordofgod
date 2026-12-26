"""Match internal differences bracketed by unique, ordered letter runs.
python3 -B branches.py PREP OUT
"""
from copies import groups,save,Path,sys,Counter,C
from itertools import combinations
sys.path.insert(0,str(C))
from part_one import distance
from bisect import bisect_right
from itertools import accumulate

ILL={'615','663','664','665','679'}
PAIRS=['12','13','23']


def agreeing(v):
    return ''.join(str(i+1)+str(j+1) for i,j in combinations(range(3),2)
                   if v[i]==v[j]) or '-'


def differences(texts,k):
    indexes=[]
    for s in texts:
        inds={}
        for i in range(len(s)+1-k):
            key=s[i:i+k]
            inds[key]=-1 if key in inds else i
        indexes.append({a:i for a,i in inds.items() if i>=0})
    sites=sorted((x,indexes[1][a],indexes[2][a]) for a,x in indexes[0].items()
                 if a in indexes[1] and a in indexes[2])
    # An interval is unsafe if a marker anywhere has crossed either endpoint.
    hi=[[-1]*3]
    lo=[[10**8]*3]
    for q in sites:hi.append([max(a,b) for a,b in zip(q,hi[-1])])
    for q in sites[::-1]:lo.append([min(a,b) for a,b in zip(q,lo[-1])])
    lo.reverse()
    for ix,(p,q) in enumerate(zip(sites,sites[1:])):
        if any(a+k>b for a,b in zip(p,q)):continue
        if any(hi[ix][j]>=p[j] or lo[ix+2][j]<=q[j] for j in (1,2)):continue
        start=[a+k for a in p]
        v=[s[a:b] for s,a,b in zip(texts,start,q)]
        if len(set(v))==1:continue
        n=0
        while all(v) and len({t[0] for t in v})==1:
            v=[t[1:] for t in v];n+=1
        while all(v) and len({t[-1] for t in v})==1:v=[t[:-1] for t in v]
        pair=agreeing(v)
        d=max(distance(a,b) for a,b in combinations(v,2))
        yield tuple(a+n for a in start),v,pair,d

def validation(rows):
    pool={}
    for r in rows:
        if r['k']==12 and r['use'] and not r['seen']:
            if r['unit'] not in pool or r['edited']>pool[r['unit']]['edited']:pool[r['unit']]=r
    chosen=[]
    for same_pair,n in [(True,6),(False,3)]:
        options=sorted((r for r in pool.values() if (r['pair']=='12')==same_pair),
                  key=lambda r:(-r['edited'],r['group']))
        chosen+=options[:n]
    return [dict(item=i,**r) for i,r in enumerate(chosen,1)]


def scan(prep):
    all_rows=[];blocks=[]
    for meta,w in groups(prep):
        texts=[''.join(v) for v in w]
        ds={(i+1)*10+j+1:distance(texts[i],texts[j])/max(len(texts[i]),len(texts[j]))
                for i,j in combinations(range(3),2)}
        loc=[list(accumulate(map(len,a),initial=0)) for a in w]
        for k in (8,12,19):
            out=[]
            for pos,v,pair,d in differences(texts,k):
                info=dict(**meta,k=k,seen=int(meta['unit'] in ILL),pair=pair,edited=d,
                          use=int(4<=d<=60 and max(map(len,v))<=100 and pair in PAIRS))
                for i,(a,u) in enumerate(zip(pos,v),1):
                    info['c'+str(i)]=a
                    info['n'+str(i)]=len(u)
                    info['w'+str(i)]=bisect_right(loc[i-1],a)
                out.append(info)
            c=Counter(u['pair'] for u in out if u['use'])
            winner=[p for p in PAIRS if c[p] and c[p]==max(c.values())]
            closest=[p for p in ds if ds[p]==min(ds.values())]
            entry=dict(**meta,k=k,seen=int(meta['unit'] in ILL),hand='before' if int(meta['page3'])<174 else 'after',
                count=len(out),usable=c.total(),largest=winner[0] if len(winner)==1 else ('tie' if winner else '-'),
                closest=str(closest[0]) if len(closest)==1 else 'tie')
            for p in PAIRS:entry['votes'+p]=c[p]
            blocks.append(entry)
            all_rows.extend(out)
    return all_rows,blocks

def run(prep,out):
    left='abcdefghijklmnopq'
    right='zyxwvutsrqponmlkj'
    a=left+'99999'+right
    b=left+right
    for j,p in enumerate(['23','13','12']):
        v=[a]*3;v[j]=b
        hit=list(differences(v,12))
        assert len(hit)==1 and hit[0][0]==(len(left),)*3 and hit[0][2:]==(p,5)
    assert not list(differences((a,a,a),8))
    rows,blocks=scan(prep)
    chosen=validation(rows)
    for label,part in [('blocks',blocks),('sites',rows),('choices',chosen)]:
        if part:save(out/('branches-'+label+'.csv'),part)
    for k in (8,12,19):
        group=[r for r in blocks if r['k']==k and not r['seen']]
        print(k,Counter(r['largest']for r in group),
              Counter((r['hand'],r['largest'])for r in group),Counter(r['closest'] for r in group))
    for r in chosen:print(r['item'],r['unit'],r['pair'],r['edited'])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
