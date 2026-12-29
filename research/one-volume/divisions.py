"""Compare entire normalized records before using editorial boundaries as data."""
from pathlib import Path
from itertools import accumulate
from hashlib import sha256
import sys
import json
from xml.etree import ElementTree as ET

from candidates import eastern, table

PINS = {"BH00383": "311481252", "BH00085": "909173048", "BH00018": "463278222"}


def main(raw, out):
    xml = raw.parent / 'additional-tablets-bahaullah.xhtml'
    root = ET.parse(xml).getroot()
    parent = {c: p for p in root.iter() for c in p}
    out.mkdir()
    pi = {k: [] for k in PINS}
    for line in (raw/'forms.tsv').open(encoding='utf-8'):
        k, *rest = line.split('\t',1)
        if k in pi:
            n, *words = rest[0].split()
            assert int(n) == len(pi[k])+1
            pi[k].append(eastern(''.join(words)))
    rows, summary = [], {}
    for pin, anchor in PINS.items():
        a, = [e for e in root.iter() if e.get('id') == anchor]
        doc = parent[parent[a]]
        assert all(p.tag.endswith('}p') for p in doc)
        refs = [next(x.get('id') for x in p.iter() if x.get('id')) for p in doc]
        brl = [eastern(''.join(p.itertext())) for p in doc]
        if pin == 'BH00383':
            assert brl[0] == eastern("جناب حیدر قبل علی علیه بهآء اللّه الأبهی")
            brl, refs = brl[1:], refs[1:]
        text = ''.join(brl)
        assert text == ''.join(pi[pin])
        ends = dict(zip(accumulate(pi[pin]),range(1,len(pi[pin])+1)))
        lib = dict(zip(accumulate(brl),refs))
        common = set(lib) & set(ends)
        summary[pin] = {'pi': len(pi[pin]), 'library_body':len(brl),
                        'library_address_excluded': int(pin == 'BH00383'),
                        'same_internal_breaks':len(common)-1,
                        'normalized_letters':len(text),
                        'sha256':sha256(text.encode()).hexdigest()}
        for i in sorted(set(lib) | set(ends)):
            rows.append([pin, i, ends.get(i,''), lib.get(i,''), int(i in common)])
    table(out, 'boundaries', 'pin through_letter pi_paragraph brl_anchor shared', rows)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
