"""Prepare indexed originals without generating any cross-work output.

Run from this directory with Python 3.9 or newer. No third-party modules.
python3 -B prepare.py /path/to/PI_browser/data/collection NEW_CACHE

The cache holds local text. Do not check it in or redistribute it.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in (
    "all-records", "explanations", "order-clues", "fragments", "two-names"
)]
from inclusion import GROUPS, inv, write
from commentary import ab_catalog
from original import forms
from sample import lang
from predict_pairs import verify_table, rows, val, ab

# Keep this experiment first when another study uses the same module name.
sys.path.insert(0, str(HERE))

# Same single exceptional character as ../order-clues/refrain.py.
ab["\u0674"] = 1
val.cache_clear()


def get(root):
    base = inv.catalog(root)
    base.update(ab_catalog(root))
    seen = set()
    for archive in inv.SNAPSHOT["sha256"]:
        if not archive.startswith("original-"):
            continue
        for name, raw in inv.contents(root, archive):
            k = name.removesuffix(".txt")
            if k in base:
                assert k not in seen
                seen.add(k)
                yield k, inv.paragraphs(raw)


def h(s):
    return sha256(s.encode()).hexdigest()


def prepare(root, dst):
    dst.mkdir()
    verify_table(root)
    assert val("الله") == 66 and val("باب") == 5 and val("بهاء") == 9
    assert val("كلشيء") == 361
    seq = [r[4] for r in rows]
    assert len(seq)==361 and all(val(w)>0 for w in seq)
    forms_index = {}
    summary = Counter()
    tokens = Counter()
    bad = Counter()
    canon = []
    records = []
    first = {}
    with (dst/"forms.tsv").open("w",encoding="utf8") as text, (dst/"records.tsv").open("w",encoding="utf8") as registry:
        for pin, paragraphs in get(root):
            fam = pin if pin[:2]=="AB" else GROUPS[pin]["main"]
            ws, vs, stops = [], [], []
            lines = []
            for nr, p in enumerate(paragraphs,1):
                clean = inv.normalize(p).split()
                display = forms(p)
                assert len(clean)==len(display)
                lines.append("\t".join([pin,str(nr),*display]))
                ws.extend(clean)
                stops.append(len(ws))
            # Local original spellings, including detached conjunctions and marks.
            print("\n".join(lines),file=text)
            for w in ws:
                if w not in forms_index:
                    forms_index[w] = len(forms_index)+1
                vs.append(forms_index[w])
            lab = lang(ws) if ws else "-"
            summary[pin[:2]] += 1
            tokens[pin[:2]] += len(ws)
            bad.update(c for w in ws if val(w)<0 for c in w if c not in ab)
            split = int(h("unread-ends-v1/"+fam),16)%5
            print(pin,fam,lab,split,len(stops),*stops,len(vs),*vs,file=registry)
            records.append(dict(pin=pin,family=fam,panel=pin[:2],lang=lab,split=split,
                                words=len(ws),paragraphs=len(stops),unknown=sum(val(w)<0 for w in ws)))
            if pin[:2]=="BB":
                first[pin]=[val(x) for x in ws[:72]]
            if pin[:2]!="AB" and pin==fam:
                canon.append(pin)
    first["names"]=[val(x) for x in seq[:72]]
    with (dst/"forms-index.tsv").open("w",encoding="utf8") as f:
        for w,i in forms_index.items():
            print(i,val(w),w,sep="\t",file=f)
    write(dst/"records.csv", sorted(records,key=lambda r:r["pin"]))
    (dst/"source-values.json").write_text(json.dumps(first,sort_keys=True,separators=(",",":"))+"\n")
    manifest = dict(revision=inv.SNAPSHOT["commit"],records=summary,words=tokens,
                    forms=len(forms_index),exceptional=bad,primary_ids=len(canon))
    print(manifest,flush=True)
    manifest["sha256"]={f.name:sha256(f.read_bytes()).hexdigest() for f in sorted(dst.iterdir())}
    (dst/"prepared.json").write_text(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    prepare(Path(sys.argv[1]),Path(sys.argv[2]))
