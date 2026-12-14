"""Evaluate the timestamped forecasts and check longer matches in training."""
from reserve import *
def evaluate(folder,d):
    train,tests=sets(folder)
    by=defaultdict(list)
    for j,(p,n,i,k) in enumerate(d['cases']):by[p,n].append((j,i,k))
    counts=[Counter() for r in d['rules']]
    out=[]; hits=[]
    for p,n,w in tests:
        for j,i,k in by.pop((p,n),[]):
            r=d['rules'][k]
            assert ' '.join(w[i-len(r['cue'].split()):i])==r['cue']
            got=continuation(w,i)
            x,y=r['rows']
            forward=phrase((x,y));rev=phrase((y,x))
            base=tuple(r['baseline'])
            small=phrase(sorted((x,y),key=lambda a:val(word[a])))
            common=forward if r['forward']>=r['backward'] else rev
            counts[k].update(dict(cases=1,exact=got==forward,reverse=got==rev,frequency=common==got,
                                  small=small==got,baseline=base==got,first=got[:1]==forward[:1]))
            out.append([j,list(got)])
            if got==forward:
                lens=2 if w[i+1].startswith('وال') else 3
                hits.append([j,p,n,i,k,w[:i],w[i+lens:]])
    assert not by
    overlaps=[]
    for j,p,n,i,k,left,right in hits:
        best=-1;bestmatch=None
        for other,m,w in train:
            for q,z in enumerate(w):
                if z!=d['rules'][k]['guess'][0] or list(continuation(w,q))!=d['rules'][k]['guess']:continue
                l=0;h=0;t=q+(2 if w[q+1].startswith('وال') else 3)
                while l<min(q,len(left)) and w[q-1-l]==left[-l-1]:l+=1
                while h<min(len(right),len(w)-t) and w[t+h]==right[h]:h+=1
                if h+l>best:best=l+h;bestmatch=[other,m,q+1,l,h]
        overlaps.append([j,bestmatch])
    return dict(scores=[dict(x) for x in counts],actual=sorted(out),training_overlap=overlaps)
if __name__=='__main__':
    f=Path(sys.argv[1])
    d=json.loads((HERE/'reserve-forecasts.json').read_text())
    check=evaluate(f,d)
    print(check['scores'])
    print('first',d['cases'][0],check['actual'][0])
    print('hits',[(d['cases'][j],match) for j,match in check['training_overlap']])
    archive(HERE/'reserve-results.json',check)
