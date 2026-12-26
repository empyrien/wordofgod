"""Locate the three strict-panel boundaries in the 49 companion readings.
python3 -B witnesses.py RAW RESULTS DOCS MORE OUT
"""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import accumulate
from bisect import bisect_right,bisect_left
from difflib import SequenceMatcher
import sys
import inline
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'notice-order'))
from material import written,table,store,extra,scan,U
from anchors import anchored,make


def census(raw,folder,docs,more,out):
    spans=table(folder/'spans.csv')
    hosts={r['host'] for r in spans}
    blocks=written(raw,hosts)
    seq={h:[inline.letters(w) for i,forms in sorted(pp.items()) for w in forms] for h,pp in blocks.items()}
    queries={}
    bodies={}
    for r in spans:
        h,i=r['host'],int(r['slot'])
        l,a,b=map(int,[r['from_word'],r['start'],r['stop']])
        w=seq[h]
        assert inline.STOP.fullmatch(w[b])
        body=w[a:b]
        bodies[h,i]=body
        for k,q in [('notice',''.join(w[l:a])[-100:]),('left',''.join(body)[:100]),('right',''.join(body)[-100:])]:
            if len(q)>=40:queries[h,i,k]=q
    ix=make(queries)
    support=defaultdict(set)
    gaps=[]
    hits=[]
    copies=[]
    seen=set()
    for source in (scan.sources(docs),extra(more)):
        for v,z in source:
            seen.add(v)
            qwords=[t[0] for t in z]
            text=''.join(qwords)
            starts=list(accumulate(map(len,qwords),initial=0))
            loc={}
            for k,rr in anchored(text,ix,queries):
                for a,b,d in rr:
                    hits.append([*k,v,len(queries[k]),a,b,d,len(rr)])
                if len(rr)==1:loc[k]=rr[0]
            for (h,i),body in bodies.items():
                notice=loc.get((h,i,'notice'))
                left=loc.get((h,i,'left'))
                right=loc.get((h,i,'right'))
                if left is None or right is None:continue
                a,b=left[0],right[1]
                if not a<b:continue
                dist=notice[1]-a if notice else ''
                n=len(''.join(body))
                comparable=abs(n-(b-a))<=max(600,n//2)
                located=comparable and notice is not None and abs(dist)<=12
                j=bisect_right(starts,a)-1
                k=bisect_left(starts,b)
                copies.append([h,i,v,dist,a,b,j,k,k-j,len(body),n,b-a,z[j][1],z[k-1][1],int(located)])
                if located:
                    support[h,i].add(v)
                    # A candidate word-level discrepancy is a prompt to inspect. It is not a critical apparatus.
                    for kind,lo,hi,x,y in SequenceMatcher(None,body,qwords[j:k],autojunk=False).get_opcodes():
                        if y-x>=12 and y-x-(hi-lo)>=12:
                            gaps.append([h,i,v,lo,hi,j+x,j+y,hi-lo,y-x,kind])
    assert len(seen)==49
    full=[]
    for h in sorted(hosts):
        rows=[(t,i) for t,i in bodies if t==h]
        vols=set.intersection(*(support[r] for r in rows))
        pairs={v:[(i,a,b) for t,i,w,d,a,b,*rest in copies if w==v and t==h and rest[-1]] for v in vols}
        good=[]
        for v,seqs in pairs.items():
            seqs.sort()
            if all(x[2]<=y[1] for x,y in zip(seqs,seqs[1:])):good.append(v)
        full.append([h,len(rows),sum(bool(support[r]) for r in rows),' '.join(map(str,sorted(vols))),' '.join(map(str,sorted(good)))])
    out.mkdir()
    U.write(out,'locations.csv','host slot side volume letters start stop edits alternatives',hits)
    U.write(out,'copies.csv','host slot volume overlap first last word stop words original_words original_letters letters p1 p2 close_notice',copies)
    U.write(out,'discrepancies.csv','host slot volume original_left original_right typed_left typed_right old new tag',gaps)
    U.write(out,'groups.csv','host slots supported shared ordered',full)
    counts=dict(hosts=len(hosts),slots=len(spans),queries=len(queries),volumes=len(seen),
                supported=sum(row[2] for row in full),entire_in_order=sum(bool(row[4]) for row in full),
                large_differences=len(gaps))
    store(out/'counts.json',counts)
    print(counts)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    census(*(Path(s) for s in sys.argv[1:]))
