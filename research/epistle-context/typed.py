"""Align whole passages against the library's companion transcriptions, not the scans.
python3 -B typed.py RAW OUT INBA23.docx INBA39.docx INBA61.docx
No text exported. Each difference is identified by position and length.
"""
from array import array
from csv import writer
from hashlib import sha256
from pathlib import Path
import re
import sys
import unicodedata as ud
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from bisect import bisect_right
from itertools import accumulate


def letters(s):
    return re.sub(r"[^ء-غف-يپچژگ]", "", ud.normalize("NFKD", s).translate(
        str.maketrans("کیىۀہەؤئأإآٱ", "كييهههوياااا")))


def paras(path):
    root = ET.fromstring(ZipFile(path).read("word/document.xml"))
    return ["".join(el.text or "" for el in p.iter() if el.tag.endswith("}t"))
            for p in root.iter() if p.tag.endswith("}p")]


def align(a, b):
    """Unit edit costs, full query against any continuous interval of b.
    Earliest end if tied. Backtrack diagonally first. Return half-open spans.
    """
    n = len(b)
    d = [array('H', [0]) * (n + 1)]
    for i, x in enumerate(a, 1):
        prev = d[-1]
        row = array('H', [i])
        for j, y in enumerate(b, 1):
            row.append(min(prev[j-1] + (x != y), prev[j] + 1, row[-1] + 1))
        d.append(row)
    cost = min(d[-1])
    end = j = d[-1].index(cost)
    i = len(a)
    edits = []
    while i:
        x, y = i, j
        if j and d[i][j] == d[i-1][j-1] + (a[i-1] != b[j-1]):
            i -= 1
            j -= 1
            if a[i] == b[j]:
                continue
        elif d[i][j] == d[i-1][j] + 1:
            i -= 1
        else:
            j -= 1
        if edits and edits[-1][:2] == (x, y):
            x, y = edits.pop()[2:]
        edits.append((i, j, x, y))
    assert sum(max(x-i0,y-j0) for i0,j0,x,y in edits) <= cost
    return j, end, cost, edits[::-1]


# Library DOCX paragraph numbers here are 0-based and inclusive.
# Blank paragraphs count. See table for the actual manuscript page ranges.
CASES = [
    ('Oration','BH00018',56,57,39,272,274,'126-127'),
    ('Lamp', 'BH00018',76,76,39,296,298,'137-138'),
    ('Lamp', 'BH00018',76,76,23,481,481,'21'),
    ('Lamp-copy', 'BH08825',1,1,23,481,481,'21'),
    ('Repentance','BH00085',43,58,39,188,198,'85-90'),
    ('Repentance','BH00085',43,58,61,77,89,'26-32')
]


def main(raw, out, v23, v39, v61):
    assert align('abca','Zabcabca')[0:3] == (1,5,0)
    assert align('kot','XXkatYY')[2] == 1
    assert align('abcdef','qabczdef')[2] == 1
    assert align('abcqdef','zabcdef')[2] == 1
    out.mkdir()
    books = {23:v23,39:v39,61:v61}
    docs = {k:paras(v) for k,v in books.items()}
    assert letters(docs[23][480]) == letters('خط حضرت بهاءالله')
    refs = {r[1]:{} for r in CASES}
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        if not line.strip():
            continue
        p, k, *words = line.split()
        if p in refs:
            refs[p][int(k)] = words
    with (out/'typed.csv').open('w',newline='') as f, (out/'letter-edits.csv').open('w',newline='') as g:
        tab = writer(f,lineterminator='\n')
        dif = writer(g,lineterminator='\n')
        tab.writerow('passage pin volume pages sha256 words letters typed_letters edit_cost groups typed_start typed_end'.split())
        dif.writerow('passage pin volume query_offset typed_offset remove_letters add_letters query_word_before_or_at'.split())
        for name,pin,l,r,v,start,stop,pages in CASES:
            q = [letters(w) for k in range(l,r+1) for w in refs[pin][k]]
            a = ''.join(q)
            ends = list(accumulate(map(len,q)))
            b = ''.join(letters(p) for p in docs[v][start:stop+1]
                        if not re.fullmatch(r'[*\s]*ص\s*[0-9]+[*\s]*',p))
            left, right, cost, edits = align(a,b)
            assert right > left and cost < .20 * len(a), (name,v,left,right,cost)
            tab.writerow([name,pin,v,pages,sha256(books[v].read_bytes()).hexdigest(),len(q),len(a),
                          right-left,cost,len(edits),left,right])
            for i,j,x,y in edits:
                dif.writerow([name,pin,v,i,j-left,x-i,y-j,min(bisect_right(ends,i)+1,len(q))])
                if '--show' in sys.argv:
                    print(name,v,i, a[max(0,i-9):i]+'['+a[i:x]+']'+a[x:x+9], b[max(0,j-9):j]+'['+b[j:y]+']'+b[y:y+9])


if __name__ == '__main__':
    main(*[Path(a) for a in sys.argv[1:] if a != '--show'])
