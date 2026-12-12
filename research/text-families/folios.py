"""Align the Afnan Library typescript and the BB00002 record, without OCR."""
from pathlib import Path
import argparse
import re
import sys
import csv
import io
from bisect import bisect_left, bisect_right
from itertools import accumulate
from collections import Counter, defaultdict

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'partial-inventory'))
from inventory import normalize, paragraphs, records

EXTRAS = {4:244, 6:245, 10:239, 14:241, 16:242, 18:243, 32:240}
DISPLACED = {10:30, 14:34, 16:36, 18:38}
# Numbers 10, 14, 16 and 18 use the trailing pages instead of the repeats.
# The 56–63 sequence and the rescan's transposition are separate.
def locate(n):
    a = n+4
    if 56 <= n <= 61:
        a += 2
    if 62 <= n <= 63:
        a -= 6
    if n in DISPLACED:
        a = EXTRAS[n]
    alt = EXTRAS.get(n, '') if n not in DISPLACED else ''
    b = {30:32,31:31}.get(n, n+1)
    return a, alt, b


def scan_checks():
    mapping = {i:locate(i) for i in range(3,235)}
    pairs = {i:j for i,_,j in mapping.values()}
    pairs.update({i:j for _,i,j in mapping.values() if i})
    pairs.update({i+4:locate(n)[2] for i,n in DISPLACED.items()})
    assert sorted(pairs) == list(range(7,246))
    assert sorted({j for i,alt,j in mapping.values()}) == list(range(4,236))
    assert len({i for i,alt,j in mapping.values()}) == 232
    rows = list(csv.DictReader((HERE/'scans.csv').open()))
    verified = set()
    for r in rows:
        if r['standard_pdf'] and r['rescan_pdf']:
            i,j = int(r['standard_pdf']),int(r['rescan_pdf'])
            assert pairs[i] == j,(i,j)
            verified.add(i)
    revisit = set()
    for r in csv.DictReader((HERE/'repair.csv').open()):
        i,j = int(r['standard_pdf']),int(r['comparison_pdf'])
        ok = int(r['points'])>=10 and int(r['vertical_pct'])>=32 and int(r['horizontal_pct_of_height'])>=13
        if r['check']=='plus20':
            assert ok == (pairs[i]==pairs[j])
            if ok:
                assert i in verified
                verified.add(j)
        else:
            assert pairs[i] == j
            revisit.add(i)
            if ok:
                verified.add(i)
    assert revisit | verified == set(pairs)
    return verified


def texts(collection, doc):
    s=doc.read_text(encoding='utf-8-sig')
    s=s[s.index('و به نستعين'):]
    cut=list(re.finditer(r'(?m)^\s*ص\s*(\d+)\s*$',s))
    assert [int(m[1]) for m in cut]==list(range(4,235))
    pages=[normalize(s[a:b]).replace(' ','') for a,b in zip(
        [0]+[m.end() for m in cut], [m.start() for m in cut]+[len(s)])]
    _,_,raw=next(records(collection,'BB00002'))
    p=[normalize(x).split() for x in paragraphs(raw)]
    return pages, p


def unique(s,k):
    index={}
    for j in range(len(s)-k+1):
        token=s[j:j+k]
        index[token]=None if token in index else j
    return index


def align(pages,p,k=23):
    # Global longest ordered run of unique anchors. Overlapping positions
    # are location evidence only. They are never independent observations.
    src=''.join(pages)
    words=[w for v in p for w in v]
    target=''.join(words)
    first=unique(src,k)
    second=unique(target,k)
    ends=list(accumulate(map(len,pages)))
    we=list(accumulate(map(len,words)))
    pe=list(accumulate(map(len,p)))
    hits=[]
    tails,indices,parents=[],[],[]
    for key,x in first.items():
        y=second.get(key)
        if x is None or y is None: continue
        i=bisect_right(ends,x)
        if x+k>ends[i]: continue
        j=bisect_left(tails,y)
        parents.append(indices[j-1] if j else -1)
        if j==len(tails):
            tails.append(y)
            indices.append(len(hits))
        else:
            tails[j],indices[j]=y,len(hits)
        hits.append((i+3,x,y))
    idx=indices[-1]
    anchors=[]
    while idx!=-1:
        anchors.append(hits[idx])
        idx=parents[idx]
    anchors.reverse()
    loc=defaultdict(list)
    for n,x,y in anchors:
        loc[n].append((x,y))
    print('Anchor length',k,'ordered',len(anchors),'of',len(hits),'pages',len(loc))
    print('Normalized letters',len(src),len(target))
    print('Fewest anchors',sorted((len(loc[n]),n) for n in range(3,235))[:4])
    a=sorted(((x2-x-k,n, x, y2-y-k,bisect_right(we,y)+1)
              for (n,x,y),(_,x2,y2) in zip(anchors,anchors[1:])),reverse=True)
    print('Largest unanchored spans in typed file', a[:3])
    print('Largest in inventory', sorted(a,key=lambda v:-v[3])[:3])
    verified=scan_checks()
    rows=[]
    for n in range(3,235):
        i,alt,j=locate(n)
        state='image' if i in verified else 'reviewed'
        if loc[n]:
            w1=bisect_right(we,loc[n][0][1])+1
            w2=bisect_right(we,loc[n][-1][1]+k-1)+1
            q1=bisect_left(pe,w1)+1
            q2=bisect_left(pe,w2)+1
        else:
            w1,w2,q1,q2=['']*4
        rows.append([n,i,alt,j,state,q1,q2,w1,w2,len(loc[n])])
    return rows


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('collection',type=Path)
    cli.add_argument('doc',type=Path)
    cli.add_argument('--create',action='store_true')
    args=cli.parse_args()
    pages,p=texts(args.collection,args.doc)
    rows=align(pages,p)
    long=align(pages,p,35)
    print('First paragraph stable at 35 letters',sum(r[5]==s[5] for r,s in zip(rows,long)))
    out=io.StringIO()
    wr=csv.writer(out,lineterminator='\n')
    wr.writerow(['page','standard_pdf','other_standard_pdf','rescan_pdf','check',
                 'first_paragraph','last_paragraph','first_word','last_word','ordered_anchors'])
    wr.writerows(rows)
    name=HERE/'folios.csv'
    if args.create:
        name.write_text(out.getvalue(),encoding='utf-8')
    elif name.read_text(encoding='utf-8')!=out.getvalue():
        raise ValueError('Folio table differs')


if __name__=='__main__':
    main()
