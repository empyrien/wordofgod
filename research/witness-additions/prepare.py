"""Adapter for the project's normalization, with a caller-supplied witness manifest.
python prepare.py RESEARCH RAW MANIFEST OUTPUT_DIR
Manifest TSV: witness<TAB>docx<TAB>sha256; SHA refers to the supplied converted DOCX bytes.
Outputs one line per record/volume, coordinates only in later results, paragraph/page map.
"""
import argparse
import csv
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import re
import string
import sys


def run(research,raw,manifest,out):
    sys.path.insert(0,str(research/'epistle-context'))
    from typed import letters,paras
    chars=''.join(chr(x) for x in range(ord('ء'),ord('غ')+1))+''.join(chr(x) for x in range(ord('ف'),ord('ي')+1))+'پچژگ'
    mapping=dict(zip(chars,string.ascii_letters+string.digits))
    def encode(form):return ''.join(mapping[c] for c in letters(form))
    fam={r['pin']:r['family'] for r in csv.DictReader((raw/'records.csv').open())}
    out.mkdir()
    with (out/'records.tsv').open('w') as f:
        seen=set()
        for record,rows in groupby((line.split() for line in (raw/'forms.tsv').open() if line.strip()),lambda r:r[0]):
            assert record not in seen,record;seen.add(record)
            words=[x for row in rows for w in row[2:] if (x:=encode(w))]
            if words:f.write(f'{record}\t{fam[record]}\t{" ".join(words)}\n')
    with (out/'witnesses.tsv').open('w') as f,(out/'coordinates.tsv').open('w') as coord,(out/'witness-manifest.tsv').open('w') as audit:
        coord.write('witness\tword_offset\tpage\tparagraph\n');audit.write('witness\tdocx\tsha256\twords\n')
        seen=set()
        for item in csv.DictReader(manifest.open(),delimiter='\t'):
            identity=item['witness'];assert identity not in seen,identity;seen.add(identity)
            path=Path(item['docx']);digest=sha256(path.read_bytes()).hexdigest()
            if digest!=item['sha256']:raise ValueError('changed bytes: '+str(path))
            words=[];page=0
            for i,p in enumerate(paras(path)):
                m=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',p)
                if m:page=int(m[1] or m[2]);p=p[m.end():]
                block=[x for w in p.split() if (x:=encode(w))]
                if block:
                    coord.write(f'{identity}\t{len(words)}\t{page}\t{i}\n');words.extend(block)
            f.write(f'{identity}\t{identity}\t{" ".join(words)}\n')
            audit.write(f'{identity}\t{path}\t{digest}\t{len(words)}\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('research',type=Path);parser.add_argument('raw',type=Path);parser.add_argument('manifest',type=Path);parser.add_argument('out',type=Path);a=parser.parse_args()
    run(a.research,a.raw,a.manifest,a.out)
