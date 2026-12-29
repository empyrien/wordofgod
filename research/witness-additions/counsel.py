"""Compare BH00788 by ordered clauses. Coordinates refer to companion words, not page lines.
python3 -B counsel.py PREPARED_INVENTORY SCAN_DIR OUTDIR
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from math import log
import sys

from gather_sites import HERE, letters, read, write, doc_words


def segments(raw):
    ps = {}
    with (raw/'forms.tsv').open() as f:
        for line in f:
            if line.startswith('BH00788\t'):
                pin, p, *w = line.split()
                ps[int(p)] = w
    labels = read(HERE/'counsel-cuts.csv')
    bodies, next_word = {}, {}
    for r in reversed(labels):
        u, p, i = int(r['unit']), int(r['paragraph']), int(r['start0'])
        words = ps[p][i:next_word.get(p,len(ps[p]))]
        assert i >= 0 and words
        bodies[u] = words
        next_word[p] = i
    assert set(next_word)==set(range(3,10)) and all(x==0 for x in next_word.values())
    assert [w for u in sorted(bodies) for w in bodies[u]]==sum([ps[p] for p in range(3,10)],[])
    return labels, {u:bodies[u] for u in sorted(bodies)}


def anywhere(needle,text):
    """Global query, free endpoints in target. Keep one start for each possible end."""
    previous = [(0,i) for i in range(len(text)+1)]
    for i,c in enumerate(needle,1):
        row=[(i,0)]
        for j,d in enumerate(text,1):
            a,x=previous[j-1]
            b,y=previous[j]
            e,z=row[-1]
            row.append(min((a+int(c!=d),x),(b+1,y),(e+1,z)))
        previous=row
    return sorted((ed,start,end) for end,(ed,start) in enumerate(previous) if start<end)


def locate(raw,scan,dest):
    labels,bodies=segments(raw)
    path=next(Path(r['docx']) for r in read(scan/'prep/witness-manifest.tsv') if r['witness']=='36')
    w=list(doc_words(path))
    ix={int(r['paragraph']):int(r['word_offset']) for r in read(scan/'prep/coordinates.tsv') if r['witness']=='36'}
    first,stop=ix[4649],ix[4704]
    tokens=[letters(s) for s in w[first:stop]]
    offsets=[0]
    for s in tokens:offsets.append(offsets[-1]+len(s))
    s=''.join(tokens)
    rows=[]
    for r in labels:
        u=int(r['unit'])
        needle=letters(''.join(bodies[u]))
        prev=[]
        for cost,b,e in anywhere(needle,s):
            if any(b<x and y<e for y,x in prev):continue
            prev.append((b,e))
            left=first+bisect_right(offsets,b)-1
            right=first+bisect_right(offsets,e-1)
            rows.append(dict(unit=u,paragraph=r['paragraph'],cue=r['cue'],choice=len(prev),
                             letters=len(needle),cost=cost,share=round(cost/len(needle),5),
                             start0=left,end0=right,offset=b-offsets[left-first],
                             trim=offsets[right-first]-e,page=302+(left>=ix[4666])+(left>=ix[4685])))
            if len(prev)==2:break
    write(dest/'matches.csv','unit paragraph cue choice letters cost share start0 end0 offset trim page',rows)
    return bodies,rows


def other_copies(bodies,scan,dest):
    from novelty import read as encoded
    import string
    alphabet=''.join(map(chr,range(ord('ء'),ord('غ')+1))) + ''.join(
        map(chr,range(ord('ف'),ord('ي')+1))) + 'پچژگ'
    enc=dict(zip(alphabet,string.ascii_letters+string.digits))
    forms={u:''.join(enc[x] for x in letters(''.join(body))) for u,body in bodies.items()}
    k=18
    keys=defaultdict(list)
    for u,s in forms.items():
        for j in range(len(s)-k+1):
            keys[s[j:j+k]].append((u,j))
    found=[]
    counts=Counter()
    for kind in ('records','witnesses'):
        for pin,_,s,offsets in encoded(scan/'prep'/f'{kind}.tsv'):
            counts[kind]+=1
            hits=defaultdict(list)
            for i in range(len(s)-k+1):
                seeds=keys.get(s[i:i+k])
                if seeds:
                    for u,j in seeds:hits[u].append((i,j))
            for u,points in hits.items():
                tol=len(forms[u])//5
                starts=set()
                for m,(i,j) in enumerate(points):
                    for ii,jj in points[m+1:]:
                        if ii-i>len(forms[u])+10:break
                        if ii-i>=k and jj-j>=k and abs((ii-jj)-(i-j))<=10:
                            starts.add(i-j)
                            break
                last=-10**6
                for start in sorted(starts):
                    if start-last<=tol:continue
                    left=max(0,start-tol)
                    right=start+len(forms[u])+tol
                    cost,b,e=anywhere(forms[u],s[left:right])[0]
                    p=b+left
                    if cost<=tol and p<=start+tol:
                        last=p
                        found.append(dict(kind=kind,name=pin,unit=u,start=p,end=e+left,
                                          startword=bisect_right(offsets,p)-1,
                                          cost=cost,letters=len(forms[u])))
    assert counts=={'records':23211,'witnesses':53},counts
    unique={(r['kind'],r['name'],r['unit'],r['start']):r for r in found}
    rows=sorted(unique.values(),key=lambda r:(r['kind'],r['name'],r['start'],r['unit']))
    write(dest/'echoes.csv','kind name unit start end startword cost letters',rows)
    print('Records with echoes',Counter((r['kind'],r['name']) for r in rows))


def ordered(hand,mode):
    keep=[i for i in range(1,32) if i not in (9,10) and (i!=6 or mode!='single')]
    which={'single':None,'earlier':302,'later':303}[mode]
    x=[int(r['unit']) for r in hand if int(r['unit'])!=6 or int(r['page'])==which]
    assert sorted(x)==keep
    return keep,x


def transitions(seq):
    return set(zip(seq,seq[1:]))


def statistics(hand,dest):
    raw=[int(r['unit']) for r in hand]
    entries=[]
    for mode in ['raw','single','earlier','later']:
        ref,arr=(list(range(1,32)),raw) if mode=='raw' else ordered(hand,mode)
        comparisons=[(x,y) for x,y in combinations(arr,2) if x!=y]
        shared=sorted(transitions(ref)&transitions(arr))
        assert len(transitions(arr))==len(arr)-1
        entries.append(dict(mode=mode,items=len(arr),unique=len(set(arr)),
                          joins=len(arr)-1,same=len(shared),
                          inv=sum(x>y for x,y in comparisons),pairs=len(comparisons),
                          shared=' '.join(f'{x}-{y}' for x,y in shared)))
    for page in [302,303]:
        a=[int(r['unit']) for r in hand if int(r['page'])==page]
        pairs=list(combinations(a,2))
        entries.append(dict(mode='in-page-'+str(page),items=len(a),unique=len(set(a)),
                          joins=len(a)-1,same=len(transitions(a)&transitions(range(1,32))),
                          inv=sum(x>y for x,y in pairs),pairs=len(pairs),shared=''))
    write(dest/'orders.csv','mode items unique joins same inv pairs shared',entries)


def comparison(bodies,hand,dest):
    from weights import similarities,np
    from shared_addresses import words
    matrices={}
    features={}
    for mask in ['original','masked']:
        ignore=set() if mask=='original' else {'الله','من'}
        docs={i:set(w for w in words(' '.join(body)) if len(w)>=4 and w not in ignore)
              for i,body in bodies.items()}
        df=Counter(w for d in docs.values() for w in d)
        wt={w:1+log((len(docs)+1)/(1+n)) for w,n in df.items()}
        features[mask]=docs
        for metric in ['lexical','abjad']:
            matrices[mask,metric]=np.zeros((32,32),dtype=np.float64)
        for i,j in combinations(docs,2):
            for metric,v in similarities(docs[i],docs[j],wt).items():
                m=matrices[mask,metric]
                m[i,j]=m[j,i]=v
    stats=[]
    edges=[]
    draws=99999
    rng=np.random.default_rng(120763)
    for mode in ['single','earlier','later']:
        ref,arr=ordered(hand,mode)
        perm=np.tile(np.arange(32,dtype=np.int16),(draws+1,1))
        rest=sorted(set(ref)-{1,2,31},key=lambda i:(len(bodies[i]),i))
        k=len(rest)//2
        for half in (rest[:k],rest[k:]):
            perm[1:,half]=rng.permuted(perm[1:,half],axis=1)
        for (mask,metric),mat in matrices.items():
            def score(a):
                return mat[perm[:,a[:-1]],perm[:,a[1:]]].mean(axis=1)
            x,y=score(ref),score(arr)
            diff=x-y
            count=int((abs(diff[1:])>=abs(diff[0])-1e-12).sum())
            stats.append(dict(mode=mode,vocab=mask,metric=metric,pi=round(float(x[0]),9),
                              inba=round(float(y[0]),9),difference=round(float(diff[0]),9),
                              extreme=count,draws=draws,p=(count+1)/(draws+1)))
            if mode=='single':
                for label,a in [('PI',ref),('INBA36',arr)]:
                    for i,j in zip(a,a[1:]):
                        edges.append(dict(source=label,first=i,second=j,vocab=mask,metric=metric,
                                          score=round(float(mat[i,j]),9)))
    high=0
    for k,r in enumerate(sorted(stats,key=lambda r:r['p'])):
        high=max(high,min(1,(len(stats)-k)*r['p']))
        r['holm']=round(high,7)
    write(dest/'scores.csv','mode vocab metric pi inba difference extreme draws p holm',stats)
    write(dest/'links.csv','source first second vocab metric score',edges)


def main(raw,scan,dest):
    dest.mkdir(exist_ok=True)
    bodies,rows=locate(raw,scan,dest)
    hand=read(HERE/'counsel-hand.csv')
    matched=sorted((r for r in rows if r['share']<=.30),key=lambda r:r['start0'])
    assert [r['unit'] for r in matched]==[int(r['unit']) for r in hand]
    assert [r['page'] for r in matched]==[int(r['page']) for r in hand]
    statistics(hand,dest)
    comparison(bodies,hand,dest)
    other_copies(bodies,scan,dest)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(s) for s in sys.argv[1:]))
