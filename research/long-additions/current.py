"""Check every candidate against a second public PI Browser snapshot.
python3 -B current.py BASE NEW RAW DOCS SCREEN NEW_OUT
Run on the two named snapshots only. No manuscript wording is exported.
"""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
from compare import Index, U
from scan import HERE

sys.path.insert(0, str(HERE.parent/'number-readings'))
from prepare import inv, forms

NEW = '3d000ce1471d5a85b8904fcece5e9aa2d7994618'


def files(root, name, new):
    if not new:
        yield from inv.contents(root, name)
        return
    with tarfile.open(root/name, 'r:') as t:
        for item in t:
            if item.isfile():
                yield PurePosixPath(item.name).name, t.extractfile(item).read()


def dataset(root, new):
    meta = dict(files(root, 'metadata.tar', new))
    excluded = set(json.loads(meta['withheld-original-ids.json']))
    table = meta['Partial Inventory v6.01.csv'].decode('utf-8-sig')
    info = {r['PIN']:r for r in csv.DictReader(io.StringIO(table))}
    data = {}
    for name in sorted(n for n in inv.SNAPSHOT['sha256'] if n.startswith('original-')):
        for file, content in files(root, name, new):
            pin = file.removesuffix('.txt')
            if pin in excluded:
                continue
            assert pin not in data
            data[pin] = content
    return data, excluded, info


def main(base, latest, raw, docs, screen, out):
    rows = [{k:(int(v) if k!='pin' else v) for k,v in r.items()}
            for r in csv.DictReader((screen/'locations.csv').open())]
    hosts = set(r['pin'] for r in rows)
    hashes = {n:sha256((latest/n).read_bytes()).hexdigest()
              for n in sorted(inv.SNAPSHOT['sha256']) if n.startswith('original-') or n=='metadata.tar'}
    expected = HERE/'current'/'hashes.json'
    if expected.exists():
        assert hashes==json.loads(expected.read_text())
    before, old_ex, old_info = dataset(base, False)
    after, new_ex, new_info = dataset(latest, True)
    assert new_ex==old_ex
    add = sorted(after.keys()-before.keys())
    changed = sorted(p for p in before.keys()&after.keys() if before[p]!=after[p])
    removed = sorted(before.keys()-after.keys())
    assert hosts<=after.keys() and hosts<=before.keys()
    index = Index(raw, rows)
    index.build(raw, docs)
    def test(data, pins):
        matches = []
        for p in pins:
            seq = ''.join(U.letters(w) for para in inv.paragraphs(data[p]) for w in forms(para))
            hits = set()
            for i in range(len(seq)-23):
                for j,_,target in index.windows.get(seq[i:i+24],()):
                    if seq.startswith(target, i): hits.add(j+1)
            for length in index.lengths:
                for i in range(len(seq)-length+1):
                    for j,_,target in index.windows.get(seq[i:i+length],()):
                        if seq.startswith(target, i): hits.add(j+1)
            if hits: matches.append([p,sorted(hits)])
        return matches
    summary = dict(revision=NEW, hosts=len(hosts),
                   host_text_changed=sorted(set(changed)&hosts),
                   host_catalogue_changed=sorted(p for p in hosts if old_info[p]!=new_info[p]),
                   withheld_count=len(new_ex), same_withheld_list=True,
                   added=add, changed=changed, removed=removed,
                   old_hits=test(before,changed+removed),new_hits=test(after,changed+add))
    out.mkdir()
    for name,obj in [('hashes',hashes),('delta',summary)]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
