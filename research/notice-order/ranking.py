"""Joint matching. Matrix construction sees only descriptions and candidate text.
python3 -B ranking.py RAW ANCHORS OUT
"""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import permutations
from math import comb,log10,fsum,factorial
from pathlib import Path
from material import corpus,agreement,U,units,table,store,sys

M=1000000
MODELS='GCJ'


def stable(q):
    return sha256(' '.join(q).encode()).digest()


def lexicon(seq,fam):
    # Count all prepared BH records, including two with no usable tokens.
    import re
    n=sum(bool(re.fullmatch(r'BH[0-9]+',p)) for p in fam)
    count=Counter(t for ws in seq.values() for t in set(ws))
    return {w:max(0,log10((n+1)/(v+1))-1) for w,v in count.items()}


class Matrix:
    def __init__(self,bodies,df):
        self.g=[]
        self.inverted=defaultdict(list)
        self.df=df
        for i,b in enumerate(bodies):
            self.g.append(agreement.answer(b))
            for w in set(b if len(b)<=120 else b[:80]+b[-40:]):
                if df[w]>0:self.inverted[w].append(i)

    def score(self,description):
        q=agreement.notice(description)
        hits=defaultdict(list)
        for w in sorted(set(description)):
            for i in self.inverted.get(w,()):hits[i].append(self.df[w])
        grammar=[round(agreement.score(q,r)*M) for r in self.g]
        content=[0]*len(grammar)
        for i,l in hits.items():content[i]=round(round(fsum(l),6)*M)
        return list(zip(grammar,content,[a+b for a,b in zip(grammar,content)]))


def best(matrix):
    n=len(matrix)
    orders=permutations(range(n))
    mx=None
    tied=[]
    for order in orders:
        s=sum(matrix[i][j] for i,j in enumerate(order))
        if mx is None or s>mx:mx,tied=s,[order]
        elif s==mx:tied.append(order)
    forced=[tied[0][i] if len({o[i] for o in tied})==1 else None for i in range(n)]
    return mx,len(tied),forced


def pick(scores,omit=None):
    indices=[i for i in range(len(scores)) if i!=omit]
    a,b=sorted(indices,key=lambda i:-scores[i][2])[:2]
    g,c,j=scores[a]
    margin=j-scores[b][2]
    return (a if margin else None),margin,int(g>0 and c>0 and margin>=M)


def sign(a,b):
    n=a+b
    return None if n<10 else sum(comb(n,k) for k in range(a,n+1))/2**n


def test():
    agreement.check()
    assert best([[2,1],[1,2]])==(4,1,[0,1])
    assert best([[2,1],[2,1]])==(3,2,[None,None])
    assert best([[2,0,0],[0,2,2],[0,2,2]])==(6,2,[0,None,None])
    assert best([[0,1],[2,0]])==(3,1,[1,0])
    assert pick([(M,M,2*M),(0,1,1),(1,0,1)])==(0,2*M-1,1)
    assert pick([(M,M,2*M),(0,1,1),(1,0,1)],0)==(None,0,0)
    assert sign(6,3) is None and sign(10,0)==1/1024
    assert pick([(0,2*M,2*M),(0,1,1),(1,0,1)])[-1]==0


class Pool:
    def __init__(self,candidates,df):
        self.texts=sorted(candidates,key=stable)
        self.names=[candidates[q] for q in self.texts]
        self.index={q:i for i,q in enumerate(self.texts)}
        self.matrix=Matrix(self.texts,df)

    def evaluate(self,group):
        return [self.matrix.score(r.words) for r in group]


def restricted(g,pool,rows,primary,location):
    n=min(6,len(g))
    ix=[pool.index[r.body] for r in g[:n]]
    assert len(ix)==len(set(ix))
    parent=g[0]
    h=parent.host
    first=[]
    whole=[]
    grid=[]
    for i in range(n):
        for j in range(n):
            grid.append([h,i+1,j+1,*rows[i][ix[j]]])
    for m,model in enumerate(MODELS):
        s=[[row[j][m] for j in ix] for row in rows[:n]]
        d=s[0][0]+s[1][1]-s[0][1]-s[1][0]
        first.append([parent.panel,h,primary,location,model,d,(d>0)-(d<0)])
        high,k,forced=best(s)
        actual=sum(row[i] for i,row in enumerate(s))
        hit=int(actual==high)
        certain=sum(j is not None for j in forced)
        right=sum(j==i for i,j in enumerate(forced))
        answer=' '.join(str(j+1) if j is not None else '?' for j in forced)
        whole.append([parent.panel,h,primary,model,n,factorial(n),k,high,actual,hit,
                      int(hit and k==1),certain,right,answer])
    return first,whole,grid


def open_pool(g,pool,rows,label,primary):
    records=[]
    for i,r in enumerate(g):
        true=pool.index[r.body]
        scores=rows[i]
        forbidden={j for j,p in enumerate(pool.names) if label=='all_BH' and p==r.host}
        allowed=[j for j in range(len(scores)) if j not in forbidden]
        assert true in allowed
        chosen=[scores[j] for j in allowed]
        actual=allowed.index(true)
        def name(pos):return '' if pos is None else pool.names[allowed[pos]]
        def wins(m):
            count=sum(row[m]>chosen[actual][m] for row in chosen)
            tie=sum(row[m]==chosen[actual][m] for row in chosen)
            return [count+1,tie]
        first,gap,accept=pick(chosen)
        alt,gap2,endorse=pick(chosen,actual)
        records.append([label,r.host,primary,i+1,r.target,len(chosen),*wins(0),*wins(1),*wins(2),
                        *chosen[actual],name(first),gap,accept,int(first==actual and accept),
                        name(alt),gap2,endorse])
    return records


def summarize(out):
    pairs=table(out/'pairs.csv')
    full=table(out/'groups.csv')
    broad=table(out/'retrieval.csv')
    result={}
    for only in [False,True]:
        for panel in ('benchmark','transfer'):
            q=[r for r in pairs if r['panel']==panel and r['primary']=='1' and
               (not only or r['witness']=='forward')]
            D={m:{r['host']:int(r['direction']) for r in q if r['model']==m} for m in MODELS}
            a=sum(D['J'][h]==1 and D['C'][h]!=1 for h in D['J'])
            b=sum(D['C'][h]==1 and D['J'][h]!=1 for h in D['J'])
            key=panel+('_witnessed' if only else '')
            entry=result[key]={'n':len(D['J']),'gain':a,'loss':b,'p_gain':sign(a,b)}
            for m in MODELS:
                w,t,l=[list(D[m].values()).count(d) for d in (1,0,-1)]
                groups=[r for r in full if r['panel']==panel and r['primary']=='1' and
                        r['model']==m and r['host'] in D['J']]
                entry[m]=dict(wins=w,ties=t,losses=l,sign=sign(w,l),
                              whole=sum(int(r['unique_true']) for r in groups),
                              ambiguous=sum(int(r['n_best'])>1 for r in groups),
                              forced=sum(int(r['forced']) for r in groups),
                              forced_correct=sum(int(r['right']) for r in groups),
                              positions=sum(int(r['n']) for r in groups))
    for label in ('benchmark','transfer','all_BH'):
        lines=[r for r in broad if r['pool']==label and r['primary']=='1']
        hosts={r['host'] for r in lines}
        count=lambda k:sum(int(r[k]) for r in lines)
        high={m:sum(r[m+'_pos']==r[m+'_ties']=='1' for r in lines) for m in MODELS}
        good={r['host'] for r in lines if r['accept']=='1'}
        complete=hosts-{r['host'] for r in lines if r['right']!='1'}
        result['pool_'+label]=dict(n=len(lines),hosts=len(hosts),unique_first=high,
          accepted=count('accept'),accepted_true=count('right'),accepted_families=len(good),
          when_missing=count('accept_without'),complete=sorted(complete))
    store(out/'summary.json',result)
    print(json_print(result))


def json_print(data):
    import json
    return json.dumps(data,ensure_ascii=False,sort_keys=True)


def run(raw,loc,out):
    test()
    seq,_,fam,panels,pools,info=corpus(raw)
    df=lexicon(seq,fam)
    location={(r['panel'],r['host']):r['evidence'] for r in table(loc/'sequence.csv')}
    P={k:Pool(v,df) for k,v in pools.items()}
    bh={}
    for p,ws in sorted(seq.items()):
        if fam[p]==fam['BH00027'] or len(ws)<60:continue
        bh.setdefault(tuple(ws),p)
    library=Pool(bh,df)
    allrows,allorders,opens,grids=[],[],[],[]
    for panel,h,g,primary in units(panels):
        pool=P[panel]
        rows=pool.evaluate(g)
        pairs,orders,grid=restricted(g,pool,rows,primary,location[panel,h])
        allrows.extend(pairs)
        allorders.extend(orders)
        grids.extend(grid)
        opens.extend(open_pool(g,pool,rows,panel,primary))
        if panel=='benchmark':
            opens.extend(open_pool(g,library,library.evaluate(g),'all_BH',primary))
    out.mkdir()
    U.write(out,'pairs.csv','panel host primary witness model correct_minus_swapped direction',allrows)
    U.write(out,'groups.csv','panel host primary model n permutations n_best best truth true_among_best unique_true forced right solution',allorders)
    U.write(out,'matrix.csv','host slot alternative G C J',grids)
    U.write(out,'retrieval.csv','pool host primary slot target candidates G_pos G_ties C_pos C_ties J_pos J_ties G C J top margin accept right top_without margin_without accept_without',opens)
    summarize(out)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled.')
    run(*(Path(p) for p in sys.argv[1:]))
