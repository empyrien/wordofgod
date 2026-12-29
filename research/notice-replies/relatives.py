"""Compare a three-person request and its three addresses, without guessing at substitutions.
python3 -B relatives.py RAW DOCS FURTHER OUT
"""
import csv,json,sys
from bisect import bisect_right
from itertools import accumulate
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'letter-packet'))
from packet import U,controls,locate,index,collapse,extra,scan,read
HOST='BH00180'
MOTHER='BH05200'
WIFE='BH05152'


def near(q,s):
    cost,b=U.least(q,s)
    d,n=U.least(q[::-1],s[:b][::-1])
    assert d==cost
    return b-n,b,cost


def main(raw,docs,more,out):
    controls()
    sources=defaultdict(dict)
    for l in (raw/'forms.tsv').open():
        if l.partition('\t')[0] in (HOST,MOTHER,WIFE):
            p,n,*w=l.split()
            sources[p][int(n)]=[U.letters(t) for t in w]
    h=sources[HOST]
    assert h[24][-1]=='انتهي'
    segments=[h[17]+h[18],h[20]+h[21],h[23]+h[24][:-1]]
    queries=list(map(''.join,segments))
    parts=['man','mother','wife']
    controls18=[]
    keys=index(queries)
    close=[]
    nbooks=nrecords=0
    def record(name,words,mode):
        text=''.join(words)
        ends=list(accumulate(map(len,words)))
        for j,a,b,d in collapse(locate(queries,keys,text)):
            close.append([parts[j],mode,name,bisect_right(ends,a)+1,bisect_right(ends,b-1)+1,
                          a,b,len(queries[j]),d])
        return text,ends

    for library in (scan.sources(docs),extra(more)):
        for v,doc in library:
            nbooks+=1
            full,ends=record(v,[w for w,p,n in doc],'volume')
            if v==18:
                for j in [15,18,21,24,25]:
                    q=''.join(h[j])
                    a,b,d=near(q,full)
                    controls18.append([j,len(q),d,a,b])
                start=controls18[0][-1]
                stop=controls18[-1][-2]
                x,y=bisect_right(ends,start),bisect_right(ends,stop-1)+1
                assert 0<start<stop and ends[x-1]==start and ends[y-1]==stop
                local=full[start:stop]
                t=next(i for i in range(x,y) if doc[i][0]=='مخصوص')
                assert ''.join(w for w,p,n in doc[t:t+3])=='مخصوصهريك'
                short=dict(left=x+1,right=y,words=y-x,letters=stop-start,notice_tokens=y-t,
                           para_start=doc[x][2],para_end=doc[y-1][2],source_ordinal='one based')
    for p,w in read(raw):
        if p==HOST:continue
        nrecords+=1
        record(p,w,'inventory')
    assert nbooks==49 and nrecords==23211
    comparisons=[]
    for pin,i,n in [(MOTHER,1,1),(WIFE,2,2)]:
        body=''.join(w for k,v in sources[pin].items() if k>=n for w in v)
        q=queries[i]
        d=U.least(q,body)[0]
        e=U.least(body,q)[0]
        # Complete-to-complete Levenshtein via explicit rows for these two short texts.
        prev=list(range(len(body)+1))
        for a in q:
            r=[prev[0]+1]
            for k,b in enumerate(body):
                r.append(min(prev[k+1]+1,r[-1]+1,prev[k]+(a!=b)))
            prev=r
        comparisons.append([parts[i],pin,n,len(q),len(body),prev[-1],d,e])
    combined=sum((h[i] for i in h),[])
    i=2005
    q=combined[i-24:i]
    typed=sum((v for v in sources[WIFE].values()),[])
    def check(context,candidate):
        snippet=''.join(context+candidate[:24])
        d=U.least(snippet,''.join(combined))[0]
        return dict(letters=len(snippet),edits=d)
    original=check(q,typed)
    assert original==dict(letters=176,edits=22)
    alt=check(combined[sum(len(h[j]) for j in range(1,23))-24:sum(len(h[j]) for j in range(1,23))],
              typed[len(sources[WIFE][1]):])
    summary=dict(volumes=nbooks,other_records=nrecords,
                 segment_lengths=list(map(len,segments)),total_tokens=sum(map(len,segments)),
                 interval_18=short,initial_join=original,invocation_join=alt)
    out.mkdir()
    U.write(out,'parallels.csv','recipient source reference token_first token_last start stop letters edits',close)
    U.write(out,'bodies.csv','recipient block start_paragraph host_letters block_letters global_edits host_in_block block_in_host',comparisons)
    U.write(out,'context.csv','paragraph letters edits start stop',controls18)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary,close,comparisons)


if __name__=='__main__':
    if not __debug__:raise ValueError('Use assertions')
    main(*(Path(p) for p in sys.argv[1:]))
