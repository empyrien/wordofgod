"""Enumerate witnesses to each step directly from the source, without the join graph."""
import csv
from pathlib import Path
import sys
from collections import defaultdict,Counter

import study as s
from span import segments
sys.path.insert(0,str(s.HERE.parent/'all-records'))
import inclusion


def pairs(words,k):
    for i in range(len(words)-k):
        yield i,tuple(words[i:i+k+1])


def rows(root,source,dest):
    raw=list(s.frozen_rows(source,'full'))
    new={x['id']:x for x in raw if x['kind']=='new'}
    paths={x['passage']:x['words'] for x in s.frozen_rows(source,'full','-passages')}
    ref={j:paths[x['passage']] for j,x in new.items()}
    starts=defaultdict(set)
    hits=defaultdict(list)
    for passage in ref.values():
        for _,edge in pairs(passage,7):
            starts[edge[0]].add(edge)
    count=0
    for pin,fam,paragraphs in inclusion.readings(root):
        count+=1
        for segment in segments(paragraphs):
            a=[(w,n,i) for n,i,t,w in segment if w]
            w=[t[0] for t in a]
            for i in range(len(w)-7):
                if w[i] in starts:
                    key=tuple(w[i:i+8])
                    if key in starts[w[i]]:
                        hits[key].append((pin,fam,*a[i][1:],*a[i+7][1:]))
    assert count==12312
    with dest.open('x',encoding='utf-8') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow(['id','start1','keys','families','pin','family','start_par','start_word','end_par','end_word'])
        for j,passage in sorted(ref.items()):
            counts=Counter()
            for i,edge in pairs(passage,7):
                witnesses=hits[edge]
                n=len({r[1] for r in witnesses})
                counts[n]+=1
                assert n>=2, (j,i)
                for r in sorted(witnesses):
                    table.writerow([j,i+1,' '.join(edge),n,*r])
            print(j[:5],len(passage),sorted(counts.items()))


if __name__=='__main__':
    rows(*(Path(z) for z in sys.argv[1:]))
