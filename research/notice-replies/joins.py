"""Check both proposed joins on each host and the known one in 49 volumes.
python3 -B joins.py RAW DOCS MORE OUT
"""
from bisect import bisect_right
from collections import Counter,defaultdict
import csv,json
from itertools import accumulate
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'letter-packet'))
from packet import U,controls,locate,index,collapse,extra,scan


def main(raw,docs,more,out):
    tests=controls()
    cases={r['report']:r for r in csv.DictReader((HERE/'cases/inclusions.csv').open())
           if r['decision']=='kept' and r['panel']=='extension'}
    bank=list(csv.DictReader((HERE/'challenge/joint.csv').open()))
    assert len(cases)==len(bank)==40
    need={r[k] for r in bank for k in ('report','block','E','F')}
    words=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] in need:
            p,n,*w=line.split()
            words[p].extend(map(U.letters,w))
    queries=[]
    table=[]
    alternatives=[]
    for r in bank:
        host,target=r['report'],r['block']
        row=cases[host]
        assert row['block']==target
        i=int(row['left'])
        h=words[host]
        context=h[i-24:i]
        assert len(context)==24
        body=''.join(h)
        actual=''.join(words[target])
        for p in [host,target]+sorted({r['E'],r['F']}-{target}):
            nxt=h[i:i+24] if p==host else words[p][:24]
            assert len(nxt)==24 and all(nxt+context)
            q=''.join(context+nxt)
            cost,end=U.least(q,body)
            if host==p:
                assert cost==0 and body[sum(map(len,h[:i-24])):].startswith(q)
            elif target!=p:
                t=''.join(words[p])
                d=U.least(t,actual)[0]
                e=U.least(actual,t)[0]
                f,g=U.least(t,body)
                same=int(d*100<=12*len(t) or e*100<=12*len(actual))
                aliases=int(f*100<=12*len(t))
                alternatives.append([host,target,p,len(actual),len(t),d,e,same,f,g,aliases])
            tag='control' if p==host else 'recorded' if p==target else 'alternative'
            table.append([len(queries)+1,host,p,tag,int(p==r['E']),int(p==r['F']),
                          int(p==r['E'] and r['E_accept']=='1'),int(p==r['F'] and r['F_accept']=='1'),
                          len(q),cost,int(cost*100<=12*len(q))])
            queries.append(q)
    assert min(map(len,queries))>=60
    keys=index(queries)
    found=[]
    seen=set()
    for lib in (scan.sources(docs),extra(more)):
        for v,lines in lib:
            assert v not in seen
            seen.add(v)
            offsets=list(accumulate(len(t) for t,p,k in lines))
            text=''.join(t for t,p,k in lines)
            for j,a,b,d in collapse(locate(queries,keys,text)):
                assert U.least(queries[j],text[a:b])[0]==d and 100*d<=12*len(queries[j])
                p1,p2=[lines[bisect_right(offsets,x)][1] for x in (a,b-1)]
                found.append([*table[j][:4],v,p1,p2,a,b,d,len(queries[j])])
    assert len(seen)==49
    hits={r[0] for r in found}
    summary=dict(artificial=tests,volumes=len(seen),queries=Counter(t[3] for t in table),
                 in_host=Counter(t[3] for t in table if t[-1]),
                 in_companions=Counter(t[3] for t in table if t[0] in hits),
                 matching_original=sum(x[7] for x in alternatives),whole_in_host=sum(x[-1] for x in alternatives))
    out.mkdir()
    U.write(out,'joins.csv','id host block role E F E_accept F_accept letters host_edits host_match',
            table)
    U.write(out,'alternatives.csv','host target alternative target_length alt_length alt_in_target target_in_alt similar alt_in_host stop whole_present',alternatives)
    U.write(out,'locations.csv','id host block role volume start_page end_page start stop edits letters',found)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Use assertions')
    main(*(Path(p) for p in sys.argv[1:]))
