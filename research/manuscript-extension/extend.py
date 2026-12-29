"""Run the original screen on the specified further transcriptions.
python3 -B extend.py RAW DOCUMENTS OUT
Include typed15.docx. Convert legacy .doc sources as described in README.
"""
import csv
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'manuscript-units'))
import units
import crosswalk

GROUPS = {'extracts': [33,81,38,66,84,49,57,44,22,74,35,45,47,36,42,83],
          'reports': [27,28,7]}


def main(raw, docs, out):
    if not __debug__:
        raise ValueError('keep the original assertions active')
    out.mkdir()
    files = {}
    for r in csv.DictReader((HERE/'sources.tsv').open(),delimiter='\t'):
        n = int(r['volume'])
        if r['name'] == '-':
            print('Unavailable', n)
            continue
        p = docs/r['name']
        if sha256(p.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Different bytes from '+p.name)
        files[n] = p.with_suffix('.docx')
        if not files[n].exists():
            raise FileNotFoundError(files[n])
    assert 15 in files
    units.SETS = {g:[v for v in vols if v in files] for g,vols in GROUPS.items()}
    units.VOLUMES = [15,*units.SETS['extracts'],*units.SETS['reports']]
    assert set(units.VOLUMES)==set(files)
    units.main(raw,out/'screen',*[files[v] for v in units.VOLUMES])
    original = HERE.parent/'manuscript-units'/'screen'/'queries.csv'
    assert original.read_text() == (out/'screen'/'queries.csv').read_text()
    crosswalk.main(raw,out/'screen',out/'copies')


if __name__ == '__main__':
    main(*(Path(a) for a in sys.argv[1:]))
