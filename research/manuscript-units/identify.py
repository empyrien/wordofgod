"""Test two catalogue assignments and retain the contradictory evidence.
python3 -B identify.py RAW OUT typed15.docx typed26.docx typed31.docx typed51.docx
"""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from units import index_runs, letters, page_text, least, write, chain, list_witnesses


def span(q, s):
    d, b = least(q, s)
    rev, length = least(q[::-1], s[:b][::-1])
    assert d == rev
    return d,b-length,b


def main(raw,out,*paths):
    out.mkdir()
    host = {p:{} for p in ('BH00040','BH00042')}
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        if line.partition('\t')[0] in host:
            pin,n,*w = line.split()
            host[pin][int(n)] = [letters(x) for x in w]
    parts = [('Ali','BH00040',91,92,1), ('LutfAli','BH00042',38,40,1),
             ('opening42','BH00042',1,2,0)]
    qs = {}
    for label,p,a,b,drop in parts:
        w = [x for k in range(a,b+1) for x in host[p][k]]
        if drop:
            assert w.pop()=='انتهي'
        qs[label] = ''.join(w)
    assert len(qs['Ali'])==486 and len(qs['LutfAli'])==1102
    table,verses,docs = [], [], {}
    for pin in host:
        s = ''.join(''.join(w) for w in host[pin].values())
        docs[pin]=(s,[(0,0)]*len(s))
    assert len(paths)==4
    hashes = {}
    catalogue = {x['PIN']:x for x in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    shelves,_ = list_witnesses(catalogue)
    for v,path in zip([15,26,31,51],paths):
        name = 'INBA'+str(v)
        hashes[name]=sha256(path.read_bytes()).hexdigest()
        s,loc = docs[name]=page_text(path)
        cite = [row[2] for row in shelves[name,'page'] if row[1]=='BH00042']
        # Compare against the whole volume, not just this cited position.
        for pin,paras in host.items():
            src = ''.join(''.join(w) for w in paras.values())
            runs = list(index_runs(src,24)(s))
            i,j,n = max(runs,key=lambda x:x[2],default=(0,0,0))
            verses.append([name,' '.join(cite),pin,len(src),len(runs),n,i,j,loc[j][0]])
    for label,q in qs.items():
        for w,(s,loc) in docs.items():
            d,a,b = span(q,s)
            runs = list(index_runs(q,24)(s[a:b]))
            longest = max((n for i,j,n in index_runs(q,1)(s[a:b])),default=0)
            table.append([label,w,len(q),d,a,b,*loc[a],*loc[b-1],chain(runs),longest])
    write(out,'identifications.csv','query against letters cost begin end page docx end_page end_docx covered longest_in_alignment',table)
    write(out,'whole.csv','volume cite_as_42 source letters runs24 longest24 source_offset volume_offset page',verses)
    (out/'documents.json').write_text(json.dumps(hashes,indent=2)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
