"""Create a private manifest for original-to-DOCX companions and verify source bytes.
python3 -B inputs.py FIRST33 OTHER16 EXTRA4 PRIVATE.tsv
"""
from pathlib import Path
import csv,re,sys
from hashlib import sha256

HERE=Path(__file__).resolve().parent


def main(d1,d2,d3,out):
    result={}
    sources=[(d1,HERE.parent/n/'sources.tsv') for n in ('epistle-context','manuscript-extension')]
    sources+=[(d2,HERE.parent/'return-of-titles/catalogue25f.tsv'),(d3,HERE/'extension.tsv')]
    for folder,path in sources:
        with path.open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f,delimiter='\t'):
                m=re.fullmatch(r'(?:typed|ms)([0-9]+)\.docx?',r['name'])
                if not m:continue
                w=int(m.group(1))
                raw=folder/r['name']
                assert sha256(raw.read_bytes()).hexdigest()==r['sha256'],str(raw)
                docx=raw.with_suffix('.docx').resolve()
                row=[str(w),str(docx),sha256(docx.read_bytes()).hexdigest()]
                assert result.setdefault(w,row)==row
    assert len(result)==53
    with out.open('x') as f:
        put=csv.writer(f,delimiter='\t',lineterminator='\n')
        put.writerow(['witness','docx','sha256'])
        put.writerows(result[k] for k in sorted(result))


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(t) for t in sys.argv[1:]))
