"""Produce a small index from the frozen stage outputs. Refuse to replace anything."""
import gzip
import csv
import io
import sys
from pathlib import Path
from hashlib import sha256

here=Path(__file__).resolve().parent
folders={'00-debug':'debug','01-census':'census','02-cut-key':'02-cut-key',
         '03-cuts':'cuts','04-fold':'04-fold','05-plant':'05-plant','06-score':'06-score',
         '07-author':'07-author','09-sort-key':'09-sort-key','10-sorted':'10-sorted','11-report':'11-report'}
for comparison in ('plan-','short-'):
    for f in ('01-census','04-fold','05-plant','06-score'):
        folders[comparison+f]=comparison+f
numbers="id record paragraph word_a word_b author language passage size_a size_b gap order_a order_b in_step expected can_move".split()


def subset(data):
    field=io.StringIO()
    w=csv.DictWriter(field,fieldnames=numbers,lineterminator='\n')
    w.writeheader()
    for r in csv.DictReader(io.StringIO(data.decode('utf8'))):
        w.writerow({k:r[k] for k in numbers})
    return field.getvalue().encode()


def keep(p,b):
    if p.exists():
        assert p.read_bytes()==b,p
        return
    with p.open('xb') as f:
        f.write(b)


def pack(source,dest):
    assert source.is_dir() and not (source/"08-reserve").exists()
    for name,alias in folders.items():
        src=source/name
        out=dest/alias
        out.mkdir(parents=True,exist_ok=True)
        for key in ('seal.json','prompts.json','census.json','limits.json','result.json','cuts.json',
                    'report.md','report.json','tally.json','fold.json'):
            if (src/key).is_file():
                keep(out/key,(src/key).read_bytes())
        if not (src/'orders.csv').is_file():
            continue
        raw=subset((src/'orders.csv').read_bytes())
        path=out/'positions.csv.gz'
        if not path.exists():
            with path.open('xb') as f:
                with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as z:
                    z.write(raw)
        assert gzip.decompress(path.read_bytes())==raw
        print(name,len(raw.splitlines())-1,sha256(raw).hexdigest())


if __name__=='__main__':
    assert len(sys.argv)==3
    pack(*map(Path,sys.argv[1:]))
