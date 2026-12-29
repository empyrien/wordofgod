"""Find inserted prayers by document before grouping related records.
Usage: python3 -B prayers.py RAW OUT. Standard library only.
"""
from collections import defaultdict
from bisect import bisect_right
import csv
import json
import random
import sys
from pathlib import Path


QUERIES = {'Lamp':('BH00018',76,76), 'Repentance':('BH00085',43,58)}
NAMED = {'Lamp': ['BH00038','AB00003'], 'Repentance': ['BH00005']}


def texts(raw):
    for line in (raw/'records.tsv').open(encoding='utf8'):
        p=line.split()
        if not p:
            continue
        k,f,lang,split,n=p[:5]
        n=int(n)
        ends=list(map(int,p[5:5+n]))
        w=list(map(int,p[6+n:]))
        assert len(w)==int(p[5+n]) and (not ends or ends[-1]==len(w))
        yield k,f,ends,[x if x>0 else -1 for x in w]


def index(words,k=6):
    return {tuple(words[i:i+k]) for i in range(len(words)-k+1)
            if min(words[i:i+k])>0}


def bits(x):
    d=defaultdict(int)
    for i,c in enumerate(x):
        if c>0:
            d[c] |= (1 << i)
    return d


def lcs(mask,y):
    # The bit in position j represents the incremental gain from
    # allowing the j-th word in the left-hand prefix.
    r=0
    for c in y:
        u=r | mask.get(c,0)
        r=u & ~(u-((r<<1)|1))
    return bin(r).count('1')


def path(x,y):
    # A separate ordinary dynamic program for the candidate window.
    m=[bytearray()]  # step lists, 0 match, 1 skip query, 2 skip witness
    prev=[0]*(len(y)+1)
    for a in x:
        s=[0]; row=bytearray([1])
        for j,b in enumerate(y,1):
            if a==b and a>0:
                s.append(1+prev[j-1]);row.append(0)
            elif prev[j]>=s[-1]:
                s.append(prev[j]);row.append(1)
            else:
                s.append(s[-1]);row.append(2)
        prev=s;m.append(row)
    i,j=len(x),len(y); pairs=[]
    while i and j:
        step=m[i][j]
        if not step:
            pairs.append((i-1,j-1))
        i-=step!=2
        j-=step!=1
    return list(reversed(pairs))


def window(mask,y,size,upper):
    # When no six-word filtered record can reach the cut, the global
    # LCS is only an upper bound, never interpreted as a local match.
    best=-1;loc=0
    for start in range(max(1,len(y)-size+1)):
        v=lcs(mask,y[start:start+size])
        if v>best:
            best=v;loc=start
        if v==upper:
            break
    return best,loc


def segment(e,words,aa,bb):
    assert 1 <= aa <= bb <= len(e)
    return words[(e[aa-2] if aa>1 else 0):e[bb-1]]


def check():
    assert segment([2,3,6],list(range(6)),1,2)==[0,1,2]
    assert segment([2,3,6],list(range(6)),2,3)==[2,3,4,5]
    r=random.Random(3907)
    for i in range(260):
        a=[r.randrange(-1,7) for _ in range(r.randint(1,23))]
        b=[r.randrange(-1,7) for _ in range(r.randint(1,39))]
        m=bits(a)
        top=lcs(m,b)
        assert top==len(path(a,b))
        size=5*len(a)//4
        best=max(len(path(a,b[j:j+size])) for j in range(len(b)))
        assert window(m,b,size,top)[0]==best


def at(ends,i):
    j=bisect_right(ends,i)
    return str(j+1)+':'+str(i-(ends[j-1] if j else 0)+1)


def longest(x,y):
    loc=defaultdict(list)
    for i,t in enumerate(x):
        if t>0:
            loc[t].append(i)
    peak=0; a=b=None;prev={}
    for j,t in enumerate(y):
        cur={}
        for i in loc[t]:
            n=cur[i]=prev.get(i-1,0)+1
            if n>peak:
                peak=n;a=i+1-n;b=j+1-n
        prev=cur
    return peak,a,b


def save(out,name,fields,rows):
    with (out/name).open('w',encoding='utf8',newline='') as fh:
        wr=csv.writer(fh,lineterminator='\n')
        wr.writerow(fields.split());wr.writerows(rows)


def main(raw,out):
    check()
    out.mkdir()
    selected={v[0] for v in QUERIES.values()}
    src={p:(f,ends,w) for p,f,ends,w in texts(raw) if p in selected}
    task={};report={}; results=[]; changes=[]
    for name,(pin,aa,bb) in QUERIES.items():
        f,e,words=src[pin]
        q=segment(e,words,aa,bb)
        assert len(q)>=6,(name,aa,bb)
        task[name]=(q,index(q),bits(q))
        report[name]={'source':pin,'size':len(q),'family':f,'windows_at_most':5*len(q)//4,
                      'other_records':0,'six_word_hits':0,'in_family_hits':0,'passes':[],
                      'named_without_six':[]}
    for p,f,e,w in texts(raw):
        byname={name:False for name in task}
        for i in range(len(w)-5):
            k=tuple(w[i:i+6])
            for name,(q,idx,_) in task.items():
                if not byname[name] and k in idx:
                    byname[name]=True
        for name,(q,idx,mask) in task.items():
            item=report[name];pin,a,b=QUERIES[name]
            if pin==p:
                continue
            item['other_records']+=1
            named=p in NAMED[name]
            if not byname[name]:
                if not named:
                    continue
                item['named_without_six'].append(p)
            else:
                item['six_word_hits']+=1
                item['in_family_hits']+=(item['family']==f)
            upper=lcs(mask,w)
            n,ia,ib=longest(q,w)
            cap=5*len(q)//4
            local=start=end=''
            samefam=int(item['family']==f)
            if 5*upper>=4*len(q) or named:
                local,loc=window(mask,w,cap,upper)
                pairs=[(i,j+loc) for i,j in path(q,w[loc:loc+cap])]
                assert len(pairs)==local
                if pairs:
                    start=at(e,pairs[0][1]);end=at(e,pairs[-1][1])
                if 5*local>=4*len(q) and byname[name]:
                    item['passes'].append([p,local,start,end])
                    # Save all non-matching intervals, including unmatched query ends.
                    prev=(-1,pairs[0][1]-1)
                    for i,j in pairs+[(len(q),pairs[-1][1]+1)]:
                        ai,bi=prev
                        if i>ai+1 or j>bi+1:
                            changes.append([name,p,ai+2,i,at(e,bi+1) if j>bi+1 else '',j-bi-1,
                                            ' '.join(map(str,q[ai+1:i])),' '.join(map(str,w[bi+1:j]))])
                        prev=i,j
            results.append([name,p,f,samefam,int(byname[name]),upper,local,start,end,n,
                            ia+1 if n else '',at(e,ib) if n else ''])
    save(out,'records.csv','query pin family same_family six overall_upper local_lcs start end run from_query from_other',
         sorted(results,key=lambda r:(r[0],-r[9],r[1])))
    save(out,'differences.csv','query pin query_from query_to witness_from witness_words query_ids witness_ids',changes)
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
