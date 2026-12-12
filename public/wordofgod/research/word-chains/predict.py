"""Generate each fixed-slot proposal from its own prefix and marker locations."""
from paths import HERE,Path,sys,corpus,streams,json,Counter,defaultdict,bisect_right

def guess(k,w,ps):
    for n in range(1,5):
        for inds in streams(w,n,4):
            for j in range(len(inds)-3):
                a,b,c,d=inds[j:j+4]
                if max(b-a,c-b,d-c)>60:continue
                for flip in (0,1):
                    if min(b-a,c-b,d-c)<n+(2 if flip else 3):continue
                    x,y=(n,-1) if flip else (-1,n)
                    if w[a+y]!=w[b+x] or w[b+y]!=w[c+x]:continue
                    v=[w[a+x],w[b+x],w[c+x],w[c+y]]
                    if len(set(v))<4:continue
                    z=d+x
                    yield [k,z+1,ps[z],'link',n,flip,[a+1,b+1,c+1,d+1],v[-1],v[:-1]+[w[c+x]]]
    idx=defaultdict(list)
    for i,v in enumerate(w):
        if len(v)>=4:idx[v].append(i)
    for v,ii in idx.items():
        for z,a in enumerate(ii):
            for b in ii[z+1:bisect_right(ii,a+60)]:
                for l in range(1,6):
                    if a-3*l<0:continue
                    p,u,t=w[a-l],w[a-2*l],w[a-3*l]
                    if min(len(p),len(u),len(t))<4 or len({v,p,u,t})<4:continue
                    for r in range(1,6):
                        j=b+3*r
                        if j>=len(w) or w[b+r]!=p or w[b+2*r]!=u:continue
                        yield [k,j+1,ps[j],'reverse',l,r,[a+1,b+1],t,[v,p,u,w[a+l] if a+l<b else None]]

def tests():
    for ex,answer,method in [
        ('west at east gap east at zero gap zero at beam gap test at home','beam','link'),
        ('east at west gap zero at east gap beam at zero gap home at test','beam','link'),
        ('four tree leaf star star leaf tree mask','four','reverse')]:
        w=ex.split()
        rows=list(guess('TEST',w,[1]*len(w)))
        assert len(rows)==1 and rows[0][-2]==answer and rows[0][3]==method
        w[rows[0][1]-1]='else'
        assert list(guess('TEST',w,[1]*len(w)))==rows

def predict(f):
    tests()
    stats=Counter();rows=[]
    for k,w,ps in corpus(f,False):
        stats['records']+=1;stats['words']+=len(w)
        assert k.startswith('BH')
        for item in guess(k,w,ps):
            stats[item[3]]+=1;rows.append(item)
    rows.sort(key=lambda x:x[:7])
    return dict(stats=dict(stats),rows=rows)

if __name__=='__main__':
    obj=predict(Path(sys.argv[1]))
    print(obj['stats'])
    file=HERE/'forecasts.json'
    if '--create' in sys.argv:
        with file.open('x') as out:out.write(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
    else:assert obj==json.loads(file.read_text())
