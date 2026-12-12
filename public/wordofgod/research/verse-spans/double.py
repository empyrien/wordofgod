"""Measure exact reuse, including the failures at fixed right edges."""
from forecast import *
from difflib import SequenceMatcher
from itertools import combinations
import csv,io


def longest(a,b):
    # Match continuous strings without relying on the alignment heuristic.
    lo,hi=0,min(len(a),len(b))+1
    while hi>lo+1:
        m=(lo+hi)//2
        grams={a[i:i+m] for i in range(len(a)-m+1)}
        if any(b[i:i+m] in grams for i in range(len(b)-m+1)):
            lo=m
        else:
            hi=m
    return lo


def windows(w,k):
    for i in range(len(w)-k+1):
        yield tuple(w[i:i+k]),i


def allpairs(Q,source):
    # Greedy alignment is not used in this screen. Count distinct covered words only.
    quin={g for g,i in windows(source,5)}
    idx=defaultdict(list)
    for n,w in Q.items():
        for g,i in windows(w,5):
            idx[g].append((n,i))
    shared=defaultdict(lambda:(set(),set()))
    exact=defaultdict(list)
    for g,occ in idx.items():
        if len(occ)<2:continue
        private=len({n for n,i in occ})==2 and g not in quin
        for (a,i),(b,j) in combinations(occ,2):
            if a==b:continue
            x,y=Q[a],Q[b]
            if private:
                l,r=shared[a,b]
                l.update(range(i,i+5))
                r.update(range(j,j+5))
            if i and j and x[i-1]==y[j-1]:continue
            k=5
            while i+k<len(x) and j+k<len(y) and x[i+k]==y[j+k]:k+=1
            if k>=10:exact[a,b].append((i+1,j+1,k))
    def rank(z):
        (a,b),(l,r)=z
        return -(len(l)+len(r)),a,b
    table=[dict(pair=[a,b],covered=[len(l),len(r)]) for (a,b),(l,r) in sorted(shared.items(),key=rank)]
    rows=[]
    for (a,b),spans in sorted(exact.items()):
        cover=[len({j for t in spans for j in range(t[k],t[k]+t[2])}) for k in (0,1)]
        rows.append(dict(pair=[a,b],longest=max(t[2] for t in spans),covered=cover,spans=sorted(spans)))
    return table,rows


def prefix(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))


def fixed(Q,C,src,base):
    anchors={n:{t['verse']:t for t in C[n]['ordered']} for n in (96,101)}
    out=[]
    for side in ('right','left'):
        def extract(w,t,shift=0,source=False):
            lo=shift+t['src' if source else 'word']-1
            hi=shift+t['stop' if source else 'end']
            return w[hi:hi+8] if side=='right' else w[lo-8:lo]
        donors={v:extract(Q[96],t) for v,t in anchors[96].items()}
        for v,t in anchors[96].items():
            x=donors[v]
            y=extract(Q[101],anchors[101][v])
            z=extract(src,t,base[8,v],True)
            assert len(x)==len(y)==len(z)==8
            out.append(dict(side=side,verse=v,predicted=' '.join(x),actual=' '.join(y),
                            source=' '.join(z),prefix=prefix(x,y),prefix_source=prefix(z,y),
                            donor_prefix={str(u):prefix(w,y) for u,w in donors.items() if u!=v},
                            found_in_quran=(' '+' '.join(x)+' ') in (' '+' '.join(src)+' ')))
    return out


def compare(Q,C):
    rows=[]
    for a,b in combinations(Q,2):
        x,y=Q[a],Q[b]
        def refs(k):
            c=C[k]
            return {(c['surah'],t['verse']) for t in c['ordered']} if len(c['ordered'])>=3 else set()
        same=refs(a)&refs(b)
        if not same and (a,b)!=(50,53):continue
        alignment=SequenceMatcher(None,x,y,autojunk=False).get_matching_blocks()
        rows.append(dict(pair=[a,b],shared=list(map(addr,sorted(same))),letters=longest(''.join(x),''.join(y)),
                         words=longest(tuple(x),tuple(y)),sizes=[len(x),len(y)],
                         aligned=sum(t.size for t in alignment),aligned5=sum(t.size for t in alignment if t.size>=5),
                         spans=[[i+1,j+1,k] for i,j,k in alignment if k>=5]))
    return rows


def run(folder,q,write):
    data=json.loads((HERE/'traces.json').read_text())
    Q={n:w for n,w,p in qa(folder)}
    C={int(t['chapter']):t for t in data['traces'] if t['group']!='BH'}
    src=[]
    base={}
    for ref,w in q.items():
        base[ref]=len(src)
        src.extend(w)
    rare,exact=allpairs(Q,src)
    assert Q[96][493:495]==['وان','الذين'] and Q[101][741:744]==['يا','اهل','الارض']
    result=dict(fixed=fixed(Q,C,src,base),comparison=compare(Q,C),pairs=len(Q)*(len(Q)-1)//2,
                exclusive5=rare,exact10=exact,after_turn=longest(tuple(Q[96][493:]),tuple(Q[101][741:])))
    save('pairs.json',result,write)
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow(['group','chapter_or_unit','surah','verses','words_in_unit','paragraphs','at_least_three'])
    for r in data['traces']:
        series=r['ordered']
        w.writerow([r['group'],r['chapter'],r['surah'],*[' '.join(str(z[x]) for z in series) for x in ['verse','word','paragraph']],int(len(series)>=3)])
    if write:(HERE/'map.csv').write_text(s.getvalue())
    assert (HERE/'map.csv').read_text()==s.getvalue()


if __name__=='__main__':
    run(*cli())
