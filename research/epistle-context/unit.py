"""Check a named, independently delimited block against whole transcriptions.
python3 -B unit.py RAW OUT typed15.docx typed26.docx
"""
from collections import defaultdict
from hashlib import sha256
import csv
import json
from pathlib import Path
import sys

from boundary import page_text, least, tests
from network import clean, eastern, list_witnesses, write
from prayers import texts, at
from typed import letters

PIN = 'BH00043'


def index_runs(a, minimum):
    """Index once. Then return all maximal exact runs, including ties. Zero-based."""
    positions = defaultdict(list)
    for j in range(len(a)-minimum+1):
        positions[a[j:j+minimum]].append(j)

    def find(b):
        for i in range(len(b)-minimum+1):
            for j in positions.get(b[i:i+minimum], ()):
                if i and j and a[j-1] == b[i-1]:
                    continue
                n = minimum
                while j+n<len(a) and i+n<len(b) and a[j+n] == b[i+n]:
                    n += 1
                yield j, i, n
    return find


def volume(out, v, path, paras, query):
    s, loc = page_text(path)
    here = list(index_runs(query, 24)(s))
    rows = [(j,k,n,*loc[k],*loc[k+n-1]) for j,k,n in here]
    write(out,'runs-%d.csv'%v, 'query typed letters start_page start_docx end_page end_docx', rows)
    # Locate the complete block without guessing individual paragraph boundaries.
    # Restrict global edit-distance work to the physical pages of the cited item.
    lo,hi = {15:(325,334),26:(328,338)}[v]
    a = next(i for i,(p,_) in enumerate(loc) if p == lo)
    b = max(i+1 for i,(p,_) in enumerate(loc) if p == hi)
    segment = s[a:b]
    score, end = least(query, segment)
    rev, back = least(query[::-1], segment[:end][::-1])
    assert rev == score
    start, stop = a+end-back, a+end
    covered = bytearray(len(query))
    for j,k,n in here:
        if start <= k and k+n <= stop:
            covered[j:j+n] = bytes([1])*n
    table = []
    j = 0
    for p,t in paras.items():
        l = len(t)
        table.append([p,j,l,sum(covered[j:j+l])])
        j += l
    assert j == len(query)
    write(out,'coverage-%d.csv'%v,'paragraph first length in_exact_runs',table)
    # ¶36 and ¶78 are checked visually, as are the editorial remarks and titles.
    return dict(sha256=sha256(path.read_bytes()).hexdigest(), window=[lo,hi],
                start=start, stop=stop, start_page_docx=loc[start], end_page_docx=loc[stop-1],
                query_letters=len(query), witness_letters=stop-start, distance=score,
                longest_exact=max(n for j,k,n in here if start<=k and k+n<=stop),
                in_exact_runs=sum(covered), paragraphs_with_exact_text=sum(t[3]>0 for t in table),
                first40=s[start:start+40]==query[:40], last40=s[stop-40:stop]==query[-40:])


def catalogue(raw, out):
    rows = {x['PIN']:x for x in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    shelves,_ = list_witnesses(rows)
    table = []
    for shelf, entries in sorted(shelves.items()):
        items = sorted(entries)
        for j,(_,k,anchor,_,_) in enumerate(items):
            if k != PIN:
                continue
            for z in range(max(0,j-8),min(len(items),j+9)):
                pos,pin,cite,_,fragment = items[z]
                same = int(clean(rows[pin]['Date'])==clean(rows[PIN]['Date']))
                tied = sum(u[0]==pos for u in items)>1
                table.append((anchor,z-j,pin,cite,int(fragment),int(tied),
                              clean(rows[pin]['Date']),same))
    write(out,'shelves.csv','anchor delta pin witness part tied date same_day',table)
    start = eastern('بنام گوینده پاینده')
    return sorted(p for p,r in rows.items() if start in eastern(r['First line (original)']))


def compare(raw, out):
    _,_,ends,words = next(row for row in texts(raw) if row[0]==PIN)
    a,b = ends[35],ends[76]-1
    x = tuple(words[a:b])
    assert len(x)==2782 and min(x)>0
    scan = index_runs(x, 12)
    hits = []
    seen = 0
    for pin,f,wends,w in texts(raw):
        if pin==PIN:
            continue
        seen += 1
        v = tuple(w)
        for i,j,n in scan(v):
            hits.append([pin,f,at(ends,a+i),at(wends,j),n])
    write(out,'other-works.csv','pin family from_query from_witness words',sorted(hits,key=lambda x:-x[-1]))
    return dict(other_records=seen, longest_in_other=max((h[-1] for h in hits),default=0),
                records_with_twelve=len(set(h[0] for h in hits)))


def main(raw, out, d15, d26):
    tests()
    assert list(index_runs('abcdxefgh', 3)('abczefgh'))==[(0,0,3),(5,4,4)]
    out.mkdir()
    paras = {}
    nwords = 0
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        if line.startswith(PIN+'\t'):
            _,p,*w = line.split()
            if 37<=int(p)<=77:
                if int(p)==77:
                    assert letters(w.pop())==letters('انتهی')
                nwords += len(w)
                paras[int(p)] = letters(''.join(w))
    assert list(paras) == list(range(37,78))
    query = ''.join(paras.values())
    assert nwords == 2782
    result = {'words':nwords, 'catalogue_opening':catalogue(raw,out), 'word_runs':compare(raw,out)}
    for v,path in ((15,d15),(26,d26)):
        result[str(v)] = volume(out,v,path,paras,query)
    (out/'summary.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
