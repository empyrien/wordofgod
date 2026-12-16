"""Render ordered controls for masked review and record prior overlap."""

from collections import Counter
from itertools import accumulate
from hashlib import sha256
from pathlib import Path
import sys

from intact_spans import library, load as unpack, payload
from intact_middle import PERMS
from intact_read import analyze
from distance_cases import cases, digest
from stride_controls import key
from number_lookup import write
from read_screen import load

HERE = Path(__file__).resolve().parent


def prepare(paths, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    data = load(HERE / "shared-frames.json")
    exhibit = {}
    for k, p in data["panels"].items():
        if k[1:] in ("BH", "BB"):
            for panel in ("all", "far"):
                for r in p[panel]["leaders"]:
                    identity = (k, r["pin"], tuple(r["tag"]), r["first_piece"])
                    item = exhibit.setdefault(identity, dict(row=r, panels=[]))
                    assert r == item["row"]
                    item["panels"].append(panel)
    want = {k[1] for k in exhibit}
    books = {k: w for k, w, _, _ in library(paths, want)}
    source = unpack("shared-spans.json.gz")
    assert data["order_checksum"] == sha256(payload(source)).hexdigest()
    earlier = unpack("intact-spans.json.gz")["panels"]
    previous = {
        q["sha256"]
        for fn in ["intact-review.json", "middle-review.json"]
        for q in load(HERE / fn)["rows"]
    }
    reps = {}
    texts = {}
    items = []

    def add(panel, case, variant, bits, copied=None):
        if not bits:
            return
        w = [t for b in bits for t in b]
        dg = digest(w)
        uid = key("shared-label", panel, case, variant)[:10].upper()
        identity = reps.setdefault(dg, uid)
        texts[identity] = " ".join(w)
        row = dict(
            uid=uid,
            case=case,
            group=panel,
            kind=variant,
            scored_as=identity,
            count=len(w),
            sha256=dg,
            joins=list(accumulate(map(len, bits)))[:-1],
            prior_page=dg in previous,
        )
        if copied is not None:
            row["inherited"] = copied
        items.append(row)

    details = []
    for (label, pin, tag, j), entry in sorted(exhibit.items()):
        groups = next(r["groups"] for r in source["panels"][label]["records"] if r["pin"] == pin)
        gr = next(g for g in groups if tuple(g["tag"]) == tag)
        bits = [books[pin][a:b] for a, b in gr["spans"]]
        assert sha256(payload(bits)).hexdigest() == gr["digest"]
        base = bits[j - 1 : j + 5]
        row = entry["row"]
        case = pin + "." + str(j) + "." + sha256(payload(tag)).hexdigest()[:5]
        assert len(base) == 6
        assert row["locations"] == [[a + 1, b] for a, b in gr["spans"][j - 1 : j + 5]]
        earlier_record = next((q for q in earlier[label]["chosen"] if q["pin"] == pin), None)
        before = [u[:2] for u in earlier_record["locations"]] if earlier_record else []
        full = next(
            (t for t in range(0, len(before) - 5, 6) if before[t : t + 6] == row["locations"]),
            None,
        )
        details.append(
            dict(
                case=case,
                group=label,
                panels=entry["panels"],
                tag=tag,
                locations=row["locations"],
                prior_exact=sum(x in before for x in row["locations"]),
                prior_fixed_block=None if full is None else full // 6 + 1,
            )
        )
        add(label, case, "reading", base, row["inherited"])
        if row["alternative"] is not None:
            add(
                label,
                case,
                "alternative",
                [base[x] for x in PERMS[row["alternative"]]],
                row["alternative_inherited"],
            )
        add(label, case, "next", bits[j + 5 : j + 11])
    control = load(HERE / "intact-middle.json")["positive"]["results"]["three"]["cases"]
    info = {r["id"]: r for r in control}
    seen = Counter()
    for m, _, t in cases(paths[0], HERE / "distance-prose.tsv"):
        if m["length"] != 45 or m["change"] != "intact":
            continue
        kind = m["language"] + "-" + ("source" if m["kind"] == "source" else "composed")
        seen[kind] += 1
        if not 4 <= seen[kind] <= 6:
            continue
        u = [t[i : i + 3] for i in range(13, 31, 3)]
        add(kind, m["id"], "positive", u)
        add(kind, m["id"], "permuted", [u[x] for x in PERMS[info[m["id"]]["alternative"]]])
    assert len(seen) == 4 and set(seen.values()) == {12}
    assert len({q["uid"] for q in items}) == len(items)
    sheets = {}
    for k in "ab":
        order = sorted(texts, key=lambda t: key("shared-sequence", k, t))
        sheet = "".join(u + "\t" + texts[u] + "\n" for u in order).encode()
        (folder / (k + ".tsv")).write_bytes(sheet)
        sheets[k] = sha256(sheet).hexdigest()
    return dict(total=len(items), distinct=len(reps), sheet=sheets, locations=details, rows=items)


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        analyze(*sys.argv[2:4], load(sys.argv[4]))
    elif sys.argv[1] == "--rate":
        write(analyze(*sys.argv[2:4]), sys.argv[4])
    else:
        write(prepare(sys.argv[1:4], sys.argv[4]), sys.argv[5])
