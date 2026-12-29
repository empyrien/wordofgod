"""Audit both directions with length- and author-matched replacements.
python3 -B matched.py RAW OUT
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
import read


A,B='BH00085','BH00018'


def at(doc,i):
    p,w=read.flat_to_para(doc['bounds'],i)
    return str(p)+':'+str(w+1)


def solve(m,docs,p,q):
    sub=read.pack_local(m,[docs[p],docs[q]])
    scores=[]
    for x,y in [(p,q),(q,p)]:
        u,v=docs[x]['nids'],docs[y]['nids']
        score,bridge,tests,limited=read.seam_score(m,u,v,sub)
        assert not limited
        row=dict(left=x,right=y,score=score,positions=tests)
        if bridge:
            left=read.run_weights(m,u,sub)[0]
            right=read.run_weights(m,v,sub)[1]
            i=max((i for i,w in enumerate(u) if w==bridge[0]),key=lambda k:left[k])
            j=max((j for j,w in enumerate(v) if w==bridge[1]),key=lambda k:right[k])
            f=i
            while f>0 and left[f]>0:
                f-=1
            g=j
            while g+1<len(v) and right[g]>0:
                g+=1
            key=u[i]*m.MULT+v[j]
            hits=m.GC[key]-sub[key]
            weight=math.log2(m.N/hits)
            assert abs(score-left[i]-weight-right[j])<1e-6
            row.update(a=i+1,b=j+1,left_at=at(docs[x],i),right_at=at(docs[y],j),
                       left_from=at(docs[x],f),right_to=at(docs[y],g),
                       left_weight=left[i],across_weight=weight,right_weight=right[j],
                       seen_elsewhere=hits,left_words=i-f+1,right_words=g-j+1)
        scores.append(row)
    return sorted(scores,key=lambda r:-r['score'])


def trace(docs,r):
    x,y=r['left'],r['right']
    i,j=r['a'],r['b']-1
    u=list(docs[x]['nids'][i-r['left_words']:i])
    v=list(docs[y]['nids'][j:j+r['right_words']])
    seen=defaultdict(list)
    for side,seq in [('left',u),('right',v)]:
        for a in range(len(seq)-2):
            seen[tuple(seq[a:a+3])].append((side,a))
    across=list(docs[x]['nids'][max(0,i-11):i])+list(docs[y]['nids'][j:j+11])
    assert len(across)==22
    test={tuple(across[z:z+12]):11-z for z in range(11)}
    assert len(test)==11
    first={k[0] for k in test}
    winners={'left':(0,),'right':(0,)}
    examples=[]
    spans=[]
    target=(u[-1],v[0])
    for p,d in docs.items():
        if p in (x,y):
            continue
        w=d['nids']
        for t in range(len(w)-1):
            if (w[t],w[t+1])==target:
                spans.append([p,at(d,t),at(d,t+1)])
            if w[t] in first and t+12<=len(w):
                h=test.get(tuple(w[t:t+12]))
                if h is not None:
                    examples.append([h,p,at(d,t)])
            if t+3>len(w):
                continue
            for side,a in seen.get((w[t],w[t+1],w[t+2]),()):
                seq=(u if side=='left' else v)
                if a and t and w[t-1]==seq[a-1]:
                    continue
                L=3
                while a+L<len(seq) and t+L<len(w) and w[t+L]==seq[a+L]:
                    L+=1
                if L>winners[side][0]:
                    winners[side]=(L,p,at(d,t),at(d,t+L-1),a+1)
    return dict(side_matches_length_pin_from_to_offset=winners,bridge_locations=spans,
                twelve_word_shared_spans=examples)


def main(raw,out):
    ids,_,_=read.load_forms_index(raw/'forms-index.tsv')
    docs,errors=read.load_records_tsv(raw/'records.tsv',ids)
    assert not errors
    read.attach_panels(docs,read.load_records_csv(raw/'records.csv'))
    m=read.build_model(docs)
    focus,reverse=solve(m,docs,A,B)
    assert abs(focus['score']-4419.933042124896)<1e-6
    result={'observed':focus,'other_direction':reverse,'evidence':trace(docs,focus)}
    ex={docs[p]['family'] for p in read.EXPOSED_PINS}
    def others(p):
        ref=docs[p]
        return sorted(q for q,d in docs.items() if d['panel']==ref['panel'] and
                      d['lang']==ref['lang'] and d['family'] not in ex and
                      9*ref['T']<=10*d['T']<=11*ref['T'])
    left,right=others(A),others(B)
    result['pools']={A:left,B:right}
    out.mkdir()
    keys='set best left right score positions a b left_at right_at left_from right_to left_weight across_weight right_weight seen_elsewhere left_words right_words'.split()
    with (out/'comparisons.csv').open('w',newline='') as g:
        writer=csv.DictWriter(g,fieldnames=keys,lineterminator='\n')
        writer.writeheader()
        for name,xx,yy in [('both',left,right),('fixed_first',[A],right),('fixed_second',left,[B])]:
            total=ge=eq=same=ge_same=0
            for a in xx:
                for b in yy:
                    if docs[a]['family']==docs[b]['family']:
                        continue
                    pairs=solve(m,docs,a,b)
                    for k,row in enumerate(pairs):
                        writer.writerow(dict(row,set=name,best=int(k==0)))
                    total+=1
                    best=pairs[0]
                    ge+=best['score']>=focus['score']
                    eq+=best['score']==focus['score']
                    for row in pairs:
                        if ((row['left']==focus['left'] and row.get('a')==focus['a']) or
                            (row['right']==focus['right'] and row.get('b')==focus['b'])):
                            same+=1
                            ge_same+=row['score']>=focus['score']
            result[name]=dict(total=total,at_least=ge,tied=eq,same_position=same,
                              same_position_at_least=ge_same)
    (out/'matched.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
