"""For control texts with a known match, find every assured right-hand ending.
Usage: python3 -B endpoint.py COLLECTION TRIAL OUT (new folder), or no arguments for checks.
"""
import itertools
from collections import defaultdict, Counter
from pathlib import Path
import sys
import span
import study as s


def ends(sequence,words):
    words=tuple(words)
    width=5*len(words)//4
    need=(4*(len(words)-8)+4)//5
    lefts=list(itertools.combinations(words[:4],3))
    since_break=0
    for i,token in enumerate(sequence):
        if not token:
            since_break=i+1
            continue
        if token!=words[-1] or i-since_break+1 < 3+need+4:
            continue
        if tuple(sequence[i-3:i+1])!=words[-4:]:
            continue
        # Work back from an exact, contiguous final four. Try the latest start first.
        for j in range(i-3-need-3,max(since_break,i+1-width)-1,-1):
            choices=[]
            for triplet in lefts:
                if sequence[j]!=triplet[0]:
                    continue
                # Earliest second and third word allow the largest space for the overlap.
                p=j+1
                for want in triplet[1:]:
                    while p<i-3 and sequence[p]!=want:
                        p+=1
                    if p>=i-3:
                        break
                    p+=1
                else:
                    n=s.in_order(sequence[p:i-3], words[4:-4])
                    if n>=need:
                        choices.append((n,-p))
            if choices:
                n,bound=max(choices)
                yield j,-bound-1,n,i
                break


def trial():
    target='abcdeFGHijklmno'.lower()
    assert len(target)==15
    assert list(ends(target,target))==[(1,3,7,14)]
    assert not list(ends(target[:-1],target))
    assert not list(ends(target[2:],target))
    assert not list(ends(target[:-2]+'z'+target[-1],target))
    assert not list(ends(list(target[:9])+[None]+list(target[9:]),target))
    assert list(ends(target[1:6]+target[7:],target))==[(0,2,6,12)]
    assert len(list(ends(target+'zzz'+target,target)))==2
    assert not list(ends(target[:6]+'z'*7+target[6:],target))
    # Direct split-and-subsequence enumeration for altered targets.
    for i in range(16):
        for j in range(i,16):
            seq=target[:i]+'xy'+target[j:]+'zzo'
            observed={d:a for a,b,c,d in ends(seq,target)}
            expected={}
            for right in range(len(seq)-3):
                if seq[right:right+4]!=target[-4:]:
                    continue
                for start in range(max(0,right+4-18),right):
                    if any(s.in_order(seq[start:q],target[:4])>=3 and s.in_order(seq[q:right],target[4:-4])>=6
                           for q in range(start+3,right)):
                        expected[right+3]=start
            assert observed==expected


def full_boundaries(group,corpus,pairs,rows,targets):
    all_ends=[]
    by_pin=defaultdict(list)
    for pair in pairs:
        by_pin[pair["pin"]].append(pair)
    lookup={w:i for i,w in enumerate(corpus.names)}
    for r,pin in enumerate(corpus.pins):
        if pin not in by_pin:
            continue
        init=corpus.starts[r]
        seq=corpus.ids[init:corpus.starts[r+1]]
        for pair in by_pin[pin]:
            name=pair['id']
            words=[lookup.get(w,-1) for w in rows[name]]
            exact={tuple(b) for a,b in pair['exact']}
            found=set()
            for j,q,n,i in ends(seq,words):
                y=tuple(corpus.place(init+i)[1:])
                found.add(y)
                assert (y in exact)==(list(seq[i-len(words)+1:i+1])==words)
                h={k:pair[k] for k in ('id','pin','kind','role','family')}
                all_ends.append(dict(h,group=group,start=corpus.place(init+j)[1:],
                                     left_ends=corpus.place(init+q)[1:],overlap_n=n,to=list(y),
                                     whole=y in exact,**span.measures(targets[name],span.more(corpus,init+i+1))))
            assert exact<=found
    return all_ends


def summary(data):
    counts=[]
    for source,ls in itertools.groupby(sorted(data,key=lambda x:(x['group'],x['kind'],x['role'])),
                                       key=lambda x:(x['group'],x['kind'],x['role'])):
        a=list(ls)
        full=[r for r in a if r["complete"]]
        counts.append({"source":source,"endpoints":len(a),"in_place":sum(x["fixed"] for x in full),
                       "full_both":len(full),"all_ten":sum(x["fixed"]==10 for x in full),
                       "any_prefix":sum(x["prefix"]>0 for x in full),
                       "sum_prefix":sum(x["prefix"] for x in full),
                       "records":len({x['pin'] for x in a}),"queries":len({x['id'] for x in a})})
    return counts


def audit(collection,trial_root,out):
    base=trial_root/'check-span2'
    targets=s.load_json(base/'targets.json')
    rows={r['kind']+'/'+r['id']:r['words'] for r in s.frozen_rows(trial_root/'k7','full')}
    assert len(rows)==len(targets)==24
    whole=[]
    hits=[]
    for group in ('primary','ab','quran','incipits','prayers'):
        data=s.load_json(base/(group+'.json'))
        if group not in ('primary','ab'):
            assert not data['hits'] and not data['loose']
            continue
        c=s.collection(collection) if group=='primary' else next(s.outside_texts(collection))[1]
        assert len(c.pins)==data['counts']['records']
        whole.extend(full_boundaries(group,c,data['loose'],rows,targets))
        hits.extend(dict(h,group=group) for h in data['hits'])
        del c
    def edge(h):
        return (h["group"],h["id"],h["pin"],*h["to"])
    def tail(h):
        return {k:h[k] for k in ('family','role','n','next','right_n','complete','prefix','fixed')}
    unique={}
    spanids=set()
    for x in hits:
        item=edge(x)
        spanids.add(item+tuple(x["from"]))
        if item in unique:
            assert tail(x)==tail(unique[item])
        else:
            unique[item]=x
    assert len(whole)==len(set(map(edge,whole)))
    exact={edge(x):tail(x) for x in hits if x['original_exact']}
    assert exact=={edge(x):tail(x) for x in whole if x['whole']}
    out.mkdir(exist_ok=False)
    s.save_json(out/'all-ends.json',whole)
    s.save_json(out/'ends-summary.json',{"total_rows":len(hits),"distinct_spans":len(spanids),
                                        "spelling":summary(list(unique.values())),"direct":summary([x for x in whole if x['whole']]),
                                        "assured":summary(whole),"additional":summary([x for x in whole if not x['whole']])})


if __name__=='__main__':
    trial()
    if sys.argv[1:]:
        audit(*(Path(a) for a in sys.argv[1:]))
