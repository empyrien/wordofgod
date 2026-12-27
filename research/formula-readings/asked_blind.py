"""Blind deck for the leading misses. python3 -B asked_blind.py RAW AQDAS_XHTML OUT LOCAL"""
from asked_links import (np,sys,Path,Counter,defaultdict,rng,digest,edges,read,train_books,
                         strata,markers,method,chosen,write)
QUESTION="""Independent literary judgement. These Arabic or Persian passages in simplified script have no punctuation. Some may have interrupted order. || is a divider supplied by the test, not a source word. Do not guess the proportions. Read the words in exactly the given order, without adding or dropping words. Does the entire left part convey one or more connected thoughts, allowing it to start or end mid-sentence? Same question for the entire right part. Does the same sense carry across the mark? Use Y if clear, N if incoherent or meaning stops, U if uncertain. A recognizable small phrase or two in a disconnected list is not enough. Mark connected language F if primarily a familiar formula/list, P for other prose, D if it fails overall. For any continuous reading give a brief gloss of both sides including the point of connection. For a broken one identify a specific difficulty. Use one line per ID, e.g. L00|Y|N|N|D|brief reason. Use no tools. No summary."""


def select(out):
    allrows=read(out/'asked-test.csv')
    chosen={}
    for panel in ['BH','BH50']:
        valid=[r for r in allrows if r['arm']=='observed'and r['power']=='1'and r['panel']==panel]
        rank=lambda r:(max(float(r['first_'+k+'_screen'])for k in ('runs','words','markers')),r['tag'])
        for r in sorted(valid,key=rank)[:4]:chosen[r['tag']]=int(r['cut'])
    assert 'BH50.BH00177.3' in chosen
    return chosen


def run(raw,book,out,local):
    cuts=select(out)
    corpus={t:(r,v[0])for t,r,v in chosen(raw,book,out)if r['one_n']>=12}
    held=[(h,p,w)for k,h,p,w in train_books(raw)if k==4 and len(w)>=12 and all(w)]
    used={corpus[t][0]['pin']for t in cuts}
    blocks=[];missing=[]
    for tag,i in cuts.items():
        rec,(qx,qy,ix,m)=corpus[tag]
        n=len(ix)
        z=[qy[j][0]for j in ix]
        assert len(z)==n and digest(z)==m['sha256']
        blocks.append((tag,'candidate',tag,i,z,' '.join(map(str,ix))))
        a,b=edges(ix)
        lengths=(b-a+1).tolist()
        for role in ['real','reordered']:
            state=rng(tag+'.'+role+'.27151')
            valid=[(h,p,w)for h,p,w in held if h not in used and len(w)>=n]
            if not valid:missing.append((tag,role));continue
            h,p,w=valid[int(state.integers(len(valid)))]
            used.add(h)
            start=int(state.integers(len(w)-n+1))
            text=w[start:start+n]
            index=list(range(start,start+n))
            if role=='reordered':
                parts=np.split(index,np.cumsum(lengths)[:-1])
                for repeat in range(100):
                    order=state.permutation(len(parts))
                    idx=np.concatenate([parts[j]for j in order]).tolist()
                    if [w[j]for j in idx]!=text:break
                else:raise ValueError(tag)
                index=idx
            blocks.append((tag,role,h+'.'+p,i,[w[j]for j in index],' '.join(map(str,index))))
        need=Counter(method._groups(qy)[j]for j in ix)
        pool=[]
        for k,(r,(_,y,_,_))in corpus.items():
            if r['pin']in used or len(y)<n:continue
            g=method._groups(y)
            if not need-Counter(g):pool.append((k,y,g))
        state=rng(tag+'.markers.27151')
        if not pool:missing.append((tag,'markers'));continue
        k,y,g=pool[int(state.integers(len(pool)))]
        used.add(corpus[k][0]['pin'])
        positions=defaultdict(list)
        for j,c in enumerate(g):positions[c].append(j)
        idx=sorted(j for c,nc in need.items()for j in state.choice(positions[c],nc,replace=False))
        assert len(idx)==n and Counter(g[j]for j in idx)==need
        blocks.append((tag,'markers',k,i,[y[j][0]for j in idx],' '.join(map(str,idx))))
    print('missing',missing,'size',len(blocks))
    state=rng('asked-blind.27151')
    state.shuffle(blocks)
    deck=[];secret=[]
    for j,(tag,role,src,i,z,ix)in enumerate(blocks,1):
        key=f'L{j:02}'
        secret.append(dict(item=key,tag=tag,kind=role,source=src,n=len(z),cut=i,
                           positions_from_zero=ix,sha256=digest(z)))
        deck.append(key+' '+' '.join(z[:i])+' || '+' '.join(z[i:]))
    write(out/'asked-blind.csv',secret)
    for i in range(0,len(deck),8):
        (local/f'letters{i//8+1}.txt').write_text(QUESTION+'\n\n'+'\n'.join(deck[i:i+8])+'\n')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
