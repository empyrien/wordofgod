"""Check the support for fixed passages without changing or rebuilding the graph.

python3 -B research/opus-third/copy_check.py COLLECTION TRIAL OUTPUT
TRIAL = research/opus-third/trial. OUTPUT must be new.
"""
import csv
import itertools
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import study as s
sys.path.insert(0,str(s.HERE.parent/'all-records'))
import inclusion

MERGE={'BB00045':'BB00012','BB00236':'BB00230','BB00251':'BB00168'}
CUTS=(20,40,80)


@lru_cache(maxsize=140000)
def words(chunk):
    return tuple(s.spell(chunk))


def breaks(paras):
    part=[]
    for n,para in paras:
        i=0
        for j,t in enumerate(s.OMISSION.split(para)):
            if j and part:
                yield part
                part=[]
            for chunk in t.split():
                for w in words(chunk):
                    i+=1
                    if w.normal==s.END:
                        if part:
                            yield part
                        part=[]
                    else:
                        part.append((n,i,w.written,w.key))
    if part:
        yield part


def fetch(root,rows,steps):
    refs=defaultdict(set)
    for x in rows:
        if x['kind']=='held':
            continue
        for side in ['left','right']:
            a=x[side]
            refs[a['pin']].add((x['id'],side,*map(tuple,a['overlap'])))
    pins={q['pin'] for q in steps}
    seen=defaultdict(set)
    paths=defaultdict(list)
    starts=defaultdict(set)
    for d in steps:
        key=tuple(d['keys'].split())
        a=tuple(int(d[k]) for k in ('start_par','start_word','end_par','end_word'))
        seen[key].add((d['pin'],d['family'],*a))
        paths[d['id'],int(d['start1'])].append(key)
        starts[key[0]].add(key)
    unique={p:next(iter(set(v))) for p,v in paths.items() if len(set(v))==1}
    assert len(unique)==len(paths)
    found=defaultdict(dict)
    sides={}
    for pin,fam,paras in inclusion.readings(root):
        if pin not in pins|refs.keys():
            continue
        for part in breaks(paras):
            inds=[i for i,a in enumerate(part) if a[3]]
            text=[part[i][3] for i in inds]
            if pin in pins:
                for i in range(len(inds)-7):
                    if text[i] not in starts:
                        continue
                    key=tuple(text[i:i+8])
                    if key in starts[text[i]]:
                        at=(pin,fam,*part[inds[i]][:2],*part[inds[i+7]][:2])
                        assert at not in found[key]
                        found[key][at]=(text,i)
            if pin in refs:
                bypos={part[j][:2]:i for i,j in enumerate(inds)}
                for identifier,side,p,q in refs[pin]:
                    if p not in bypos:
                        continue
                    i,j=bypos[p],bypos[q]
                    assert i<=j and (identifier,side) not in sides
                    l,r=inds[max(0,i-10)],inds[min(len(inds)-1,j+10)]
                    before=part[l:inds[i]]
                    during=part[inds[i]:inds[j]+1]
                    after=part[inds[j]+1:r+1]
                    vs=[' '.join(z[2] for z in a) for a in [before,during,after]]
                    sides[identifier,side]=(pin,fam,*p,*q,*part[l][:2],*part[r][:2],*vs)
    assert len(sides)==sum(map(len,refs.values()))
    assert set(found)==set(seen)
    for k,v in found.items():
        assert set(v)==seen[k]
    for pos,key in unique.items():
        assert len(paths[pos])==len(found[key])
    return unique,found,sides


def span(p,q):
    a,i=p
    b,j=q
    assert a[i:i+8]==b[j:j+8]
    l,r=0,0
    while l<min(i,j) and a[i-1-l]==b[j-1-l]:
        l+=1
    while i+8+r<len(a) and j+8+r<len(b) and a[i+8+r]==b[j+8+r]:
        r+=1
    return l,8+l+r,r


def components(families,links,cut):
    parent={k:k for k in families}
    def root(k):
        while k!=parent[k]:
            k=parent[k]
        return k
    for (x,y),z in links.items():
        if z[0]>=cut:
            parent[root(x)]=root(y)
    return len(set(map(root,families)))


def tally(occ):
    fam={x[1] for x in occ}
    linked=defaultdict(tuple)
    for a,b in itertools.combinations(sorted(occ,key=lambda q:(q[1],q)),2):
        pair=(a[1],b[1])
        if pair[0]==pair[1]:
            continue
        l,n,r=span(occ[a],occ[b])
        if not linked[pair] or n>linked[pair][0]:
            linked[pair]=(n,l,r,*a,*b)
    assert len(linked)==len(fam)*(len(fam)-1)//2
    voice=len({MERGE.get(k,k) for k in fam})
    return [len(occ),len(fam),voice]+[components(fam,linked,k) for k in CUTS],linked


def checks():
    assert span((list("abcdefghij"),1),(list("yabcdefghijk"),2))==(1,10,1)
    assert span((list("abcdefghij"),0),(list("abcdefghk"),0))==(0,8,0)
    assert components('ABC',{('A','B'):(40,),('B','C'):(60,)},40)==1
    assert components('ABC',{('A','B'):(40,),('B','C'):(60,)},41)==2
    assert list(breaks([(1,"هذا ... امر انتهى هنا")]))==[
        [(1,1,"هذا","هذا")],[(1,2,"امر","امر")],[(1,4,"هنا","هنا")]]


def write(out,name,headers,rows):
    with (out/(name+'.csv')).open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(headers.split())
        w.writerows(rows)


def main(root,trial,out):
    checks()
    with (trial/'tail/steps.csv').open() as f:
        steps=list(csv.DictReader(f))
    rows=list(s.frozen_rows(trial/'k7','full'))
    order,found,readings=fetch(root,rows,steps)
    assert len(order)==len({(d['id'],d['start1']) for d in steps})
    base={d['id']:d for d in rows if d['kind']!='held'}
    info={key:tally(v) for key,v in found.items()}
    out.mkdir(exist_ok=False,parents=True)
    write(out,'sides','id kind side pin family p1 w1 p2 w2 context_p1 context_w1 context_p2 context_w2 before overlap after',
          ([i,base[i]['kind'],side,*values] for (i,side),values in sorted(readings.items())))
    write(out,'votes','id step occurrences labels prior local20 local40 local80',
          ([i,t,*info[key][0]] for (i,t),key in sorted(order.items())))
    headers='id step n before after '+ ' '.join(f'{q}_{side}' for side in (1,2) for q in 'pin family p1 w1 p2 w2'.split())
    write(out,'links',headers,
          ([i,t,*values] for (i,t),key in sorted(order.items()) for _,values in sorted(info[key][1].items())))
    for i in sorted(set(t[0] for t in order)):
        counts=[info[k][0] for (j,t),k in sorted(order.items()) if j==i]
        print(i[:5],len(counts),[sum(n<2 for n in col) for col in list(zip(*counts))[1:]])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
