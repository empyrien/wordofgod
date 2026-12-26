"""Documentary word locations, not resolved geographic entities.
python3 -B routes.py RAW OUT
"""
from collections import defaultdict
import csv
from itertools import combinations
import json
from pathlib import Path
import re
import sys

from network import eastern, write

NAMES = {'shahrud':r'شاه *رود','sabzivar':r'سبز *وار','khadra':r'خضرا(?:ء)?(?= |$)',
         'khurasan':r'خراسان','mashhad':r'مشهد','kha':r'ارض *خا(?:ء)?(?= |$)',
         'volume':r'يك *جلد','ashgabat':r'عشق *اباد|ارض *عشق(?= |$)'}


def main(raw, out):
    rx = {k:re.compile(v) for k,v in NAMES.items()}
    hits, all_pins = [], set()
    idx = defaultdict(set)
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        v = line.split()
        if len(v) < 3 or not re.fullmatch('BH[0-9]+', v[0]):
            continue
        p, para = v[0], int(v[1])
        text = ' '.join(map(eastern, v[2:]))
        if not text.strip():
            continue
        all_pins.add(p)
        for name, r in rx.items():
            for found in r.finditer(text):
                idx[name].add(p)
                hits.append((p,para,text[:found.start()].count(' ')+1,
                             text[:found.end()].count(' ')+1,name))
    seen = {}
    for n in range(1,5):
        for group in combinations(NAMES, n):
            rows = set.intersection(*(idx[key] for key in group))
            if n==1 or 'kha' in group or 'shahrud' in group:
                seen['+'.join(group)] = dict(documents=len(rows),
                                             pins=sorted(rows) if len(rows)<=20 else None)
    out.mkdir()
    write(out,'places.csv','pin paragraph first last term',sorted(hits))
    (out/'routes.json').write_text(json.dumps(dict(numbered_nonempty=len(all_pins),counts=seen),
                                              indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
