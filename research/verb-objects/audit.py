"""Check the exclusions and the published upper bounds on the released samples.
This deliberately considers the first subsequent object afresh at each step.
"""
from base import LANG,SIDES,read,np,sys,Path,csv,defaultdict,Counter,records,PANELS,alphabet
from itertools import groupby

def check(raw,tmp,out):
    para,table=read(tmp);w=table['w']
    n,_=alphabet(raw)
    meta={p:i for p,f,i,j,l,a,b,x in para}
    # Independently validate every cross-side paragraph exclusion.
    # Store the first side for each 8-word tuple then record conflicts.
    # Split by first two positions to bound memory.
    starts=np.asarray([row[5] for row in para])
    ends=np.asarray([row[6] for row in para])
    sid=np.array([row[2]for row in para])
    mark=np.asarray([row[-1]for row in para],bool)
    z=np.repeat(np.arange(len(para)),ends-starts)
    a=np.flatnonzero(z[:-7]==z[7:])
    bucket=(w[a]*137 + w[a+1]*13 + w[a+5])%32
    actual=np.zeros(len(para),bool)
    for b in range(32):
        found={}
        for i in a[bucket==b]:
            key=w[i:i+8].tobytes()
            j=z[i]
            val=found.get(key)
            if val is None:found[key]=int(j)
            elif val==-1:actual[j]=True
            elif sid[j]!=sid[val]:
                actual[j]=actual[val]=True;found[key]=-1
        # The first side can have appeared multiple times before a conflict.
        for i in a[(bucket==b)&(~actual[z[a]])]:
            if found[w[i:i+8].tobytes()]==-1:actual[z[i]]=True
    assert np.array_equal(mark,actual)
    print('All paragraph exclusions match',int(mark.sum()),flush=True)

    numbers=(5,6,9,19,37,90,95,361)
    stats=defaultdict(Counter)
    for p,gr in groupby(para,lambda r:r[0]):
        i=meta[p]
        if i==0:continue
        rows=list(gr)
        for l,language in enumerate(LANG):
            vs=table['verbs'][l];ok=table['eligible'][l]
            parts=[w[a:b].tolist()for r,m,_,_,x,a,b,k in rows if k==0 and x==language]
            if len(parts)<2:continue
            for digit in numbers:
                records_=[];q=None
                for words in parts:
                    if q is None:
                        q=next((int(vs[t])for t in words if vs[t]),None)
                    else:
                        target=next((y for x,y in zip(words,words[1:]) if n[x]==digit and ok[y]),None)
                        if target:
                            records_.append((q,target));q=None
                if records_:
                    c=stats[SIDES[i],digit]
                    c['links']+=len(records_)
                    for j in range(1,len(records_),2):
                        c['pairs']+=1
                        (u,v),(x,y)=records_[j-1:j+1]
                        if u==x:c['same_class']+=1
                        elif v==y:c['same_word']+=1
                        elif table['near'][np.ix_([u,x],[v,y])].any():c['near']+=1
                        else:c['usable']+=1
    for r in csv.DictReader((out/'availability.csv').open()):
        if r['language']!='both'or r['panel']!='all'or int(r['value'])not in numbers:continue
        c=stats.pop((r['side'],int(r['value'])))
        assert all(c[k]==int(r[k])for k in ('pairs','links','same_class','same_word','near','usable')), (r,c)
    assert not stats
    print('Direct marker scan agrees for',numbers,'on both sides.')
if __name__=='__main__':check(*map(Path,sys.argv[1:]))
