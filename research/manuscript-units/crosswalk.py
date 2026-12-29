"""Compare all detected spans with the catalogue body text.
python3 -B crosswalk.py RAW SCREEN OUT
Exact maximal runs of at least 24 letters. Locations are normalized letter offsets.
"""
from collections import defaultdict
import csv
import json
from pathlib import Path
import re
import sys
from units import chain, least, letters, list_witnesses, sources, write, K


def collect(raw):
    rows = defaultdict(list)
    for ln in (raw/'forms.tsv').open(encoding='utf8'):
        x = ln.split()
        if len(x)>2:
            rows[x[0]].append(letters(''.join(x[2:])))
    return {p:''.join(v) for p,v in rows.items()}


def best(q,s):
    """Score the whole shorter side against the longer. Record the entire length too."""
    rev = len(q)>len(s)
    if rev:
        q,s = s,q
    d,b = least(q,s)
    dr,back = least(q[::-1],s[:b][::-1])
    assert d==dr
    return int(rev),b-back,b,d


def overlaps(tags, books):
    index = defaultdict(list)
    for tag,q in tags.items():
        for j in range(len(q)-K+1):
            index[q[j:j+K]].append((tag,j))
    for p,s in books.items():
        bucket = defaultdict(list)
        for i in range(len(s)-K+1):
            for tag,j in index.get(s[i:i+K], ()):
                q = tags[tag]
                if tag[0]==p or (i and j and q[j-1]==s[i-1]):
                    continue
                size = K
                while j+size<len(q) and i+size<len(s) and q[j+size]==s[i+size]:
                    size += 1
                bucket[tag].append((j,i,size))
        for tag,runs in bucket.items():
            q = tags[tag]
            coverage = chain(runs)
            if 2*coverage >= min(len(q),len(s)):
                yield tag,p,(len(q),len(s),coverage,max(k for _,_,k in runs),*best(q,s))


def main(raw, screen, out):
    flagged = defaultdict(list)
    for r in csv.DictReader((screen/'matches.csv').open()):
        if r['passed']=='1':
            flagged[r['pin'],int(r['first']),int(r['shift'])].append(int(r['volume']))
    tags = {(c.pin,c.first,c.delta):c.text for c in sources(raw) if (c.pin,c.first,c.delta) in flagged}
    assert set(tags)==set(flagged)
    catalogue = {x['PIN']:x for x in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    shelves,_ = list_witnesses(catalogue)
    records = collect(raw)
    fam = {x['pin']:x['family'] for x in csv.DictReader((raw/'records.csv').open(encoding='utf8'))}
    table = []
    for tag,p,detail in overlaps(tags,records):
        refs = [cite for v in flagged[tag] for _,pin,cite,_,_ in shelves['INBA'+str(v),'page'] if pin==p]
        table.append([*tag,p,int(fam[p]==fam[tag[0]]),*detail,' '.join(refs)])
    out.mkdir()
    write(out,'overlaps.csv','host first shift other same_family query_letters other_letters covered longest shorter_is_other start end cost other_in_volume',sorted(table))
    (out/'scope.json').write_text(json.dumps(dict(queries=len(tags),record_bodies=len(records),
        recovered=len(table),queries_with_recovery=len(set(tuple(r[:3]) for r in table))),indent=2)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
