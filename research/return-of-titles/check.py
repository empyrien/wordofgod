"""Recheck the four sites in original file bytes or XML, plus the cut on NLAI p. 172.
python3 -B check.py RAW DOCS NEW_OUT
"""
from forecast import read, U, HERE
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import csv
import hashlib
import json
import re


def original(doc):
    if doc.suffix=='.doc':
        # This specific legacy file stores our context contiguously as UTF-16LE.
        return U.letters(doc.read_bytes().decode('utf-16-le','ignore'))
    with ZipFile(doc) as z:
        body=ET.fromstring(z.read('word/document.xml'))
    # Retain all text nodes, even material missed by the word-run parser.
    # Remove only explicit starred page numbers and their single page prefix.
    # Tags can split a word or marker. Keep actual whitespace when joining.
    content=''.join(body.itertext())
    return U.letters(re.sub(r'\*+\s*ص\s*\d+\s*\*+', '',content))


def main(raw,docs,out):
    rows=list(csv.DictReader((HERE/'joined'/'hits20.csv').open()))
    q={p:w for p,w in read(raw) if p in {r['pin'] for r in rows}|{'BH00383'}}
    libs={}
    for name in ['epistle-context','manuscript-extension']:
        for row in csv.DictReader((HERE.parent/name/'sources.tsv').open(),delimiter='\t'):
            libs[row['name']]=row['sha256']
    def checked(name):
        doc=docs/name
        assert hashlib.sha256(doc.read_bytes()).hexdigest()==libs[name]
        return doc
    xml=ET.parse(checked('additional-tablets-bahaullah.xhtml'))
    paras={n.get('id'):U.letters(''.join(e.itertext())) for e in xml.iter() if e.tag.endswith('}p')
           for n in e if n.get('id')}
    table=[]
    for i,compare in [(0,26),(2,35),(3,32),(4,0)]:
        r=rows[i]
        p,v=r['pin'],int(r['volume'])
        j,k=int(r['cut']),int(r['resume'])
        w=q[p]
        a,b,c=[''.join(w[s:t]) for s,t in [(j-20,j),(j,k),(k,k+20)]]
        f='typed%d.%s'%(v,'doc' if v==84 else 'docx')
        s=original(checked(f))
        assert a+c in s and a+b+c not in s, (p,v)
        assert w[j-2:j]==w[k-2:k] and len(b)>0
        other=original(checked(f'typed{compare}.docx')) if compare else ''
        if p=='BH00512':
            assert a+b+c in paras['543005618']
        table.append([p,f,r['page'],j,k,k-j,len(a),len(b),len(c),s.count(a+c),s.count(a+b+c),compare or '',
                      other.count(a+b+c) if other else '',a+b+c in paras['543005618'] if p=='BH00512' else ''])
    bh=[(int(n),[U.letters(x) for x in a if U.letters(x)]) for line in (raw/'forms.tsv').open()
        if line.startswith('BH00383\t') for _,n,*a in [line.split()]]
    body=''.join(paras[n] for n in '932032951 853148758 049161694 552434490 311481252 434413643 626640046 584026043 497318997'.split())
    assert body==''.join(q['BH00383'])
    def before(n):return sum(len(w) for i,w in bh if i<n)
    stop=before(12)+dict(bh)[12].index(U.letters('انصاف'))
    start=before(6)
    counts={}
    for label,j,k in [('letter',0,len(q['BH00383'])),('paras_6_11',start,before(12)),('gap_at_172',start,stop)]:
        counts[label]=dict(start=j,stop=k,words=k-j,letters=len(''.join(q['BH00383'][j:k])))
    assert stop-start==673
    out.mkdir()
    U.write(out,'direct.csv','pin source page start stop words left interval right short_count long_count other other_long_count official_long',table)
    (out/'nlai.json').write_text(json.dumps(counts,indent=2)+'\n')
    print(counts)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
