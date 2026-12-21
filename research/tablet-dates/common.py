"""Catalogue dates, manuscript volumes, text families and the split into halves. Shared by every step."""
import csv, re, sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
sys.path.insert(0, str(HERE.parent / "all-records"))
import inventory as I          # noqa: E402
from inclusion import GROUPS   # noqa: E402

FIRST, LAST = 1290, 1309       # the years in which the catalogue has plain dates in number
PLAIN = re.compile(r"(1[23]\d\d)(?:-(\d\d))?(?:-(\d\d))?\s*(?:\[[^\]]*\])?$")
QUERY = re.compile(r"(1[23]\d\d)(?:-(\d\d))?(?:-(\d\d))?\s*\?[\s?]*(?:\[[^\]]*\])?$")
TAG = re.compile(r"<[^>]+>")


def date(text):
    """(kind, year, month, day). kind: plain, query, earlier (1290 or earlier), early (ca. 1289-1290?), other, none."""
    t = text.strip()
    if not t:
        return "none", None, None, None
    for kind, rule in (("plain", PLAIN), ("query", QUERY)):
        m = rule.match(t)
        if m:
            y, mo, d = (int(x) if x else None for x in m.groups())
            if mo is not None and not 1 <= mo <= 12:
                return "other", None, None, None
            return kind, y, mo, d
    if t.startswith("1290") and "or earlier" in t:
        return "earlier", 1290, None, None
    if t.startswith("ca. 1289-1290?"):
        return "early", 1290, None, None
    return "other", None, None, None


def year(y, m, d):
    """A date as a decimal year. A missing month or day counts as the middle of what is known."""
    if m is None:
        return y + .5
    return y + (m - 1) / 12 + ((d - .5) / 30 if d else .5) / 12


def sigla(field):
    return [p.strip() for p in re.split(r",\s*", TAG.sub("", field)) if p.strip()]


def volumes(field):
    """The manuscript volumes, or the printed volumes, that a record is listed in."""
    out = set()
    for s in sigla(field):
        v = re.split(r"[:#. ]", s)[0]
        out.add(re.sub(r"(?<=\d)[a-z]$", "", v))
    return out - {""}


def tablets(folder):
    """Every record of Bahá'u'lláh with a typed text. No text is returned here, only its size and catalogue data."""
    rows = {}
    for pin, row, raw in I.records(Path(folder), "BH"):
        kind, y, m, d = date(row["Date"])
        rows[pin] = dict(pin=pin, row=row, raw=raw, kind=kind, y=y, m=m, d=d,
                         t=year(y, m, d) if kind in ("plain", "query") else None,
                         family=GROUPS[pin]["main"], codices=volumes(row["Manuscripts"]),
                         prints=volumes(row["Publications"]), period=row["Period"].strip()[:1],
                         label=row["Period"].strip(), volume=row["Volume_title"].strip())
    return rows


def blocks(rows):
    """Join tablets that share a year and month (or a year, if that is all there is) or a text family."""
    parent = {}
    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    dated = [r for r in rows.values() if r["kind"] == "plain" and FIRST <= r["y"] <= LAST]
    for r in dated:
        when = f"{r['y']}" + (f"-{r['m']:02d}" if r["m"] else "")
        for key in (("date", when), ("family", r["family"])):
            a, b = find(("pin", r["pin"])), find(key)
            if a != b:
                parent[a] = b
    out = defaultdict(list)
    for r in dated:
        out[find(("pin", r["pin"]))].append(r["pin"])
    return [sorted(v) for v in out.values()]


def split(rows):
    """Deal whole blocks to two halves, year by year, largest first, always to the half that is behind.
    The order of equal blocks and the first turn come from a hash of the first record number."""
    size, half = Counter(), {}
    h = lambda b: sha256(("tablet-dates:" + b[0]).encode()).hexdigest()
    groups = defaultdict(list)
    for b in blocks(rows):
        years = Counter(rows[p]["y"] for p in b)
        groups[min(y for y in years if years[y] == max(years.values()))].append(b)
    for y in sorted(groups):
        for b in sorted(groups[y], key=lambda b: (-len(b), h(b))):
            a, c = size["dev", y], size["test", y]
            if a == c:
                a, c = size["dev"], size["test"]
            side = "dev" if a < c else "test" if c < a else ("dev", "test")[int(h(b), 16) % 2]
            size[side, y] += len(b); size[side] += len(b)
            for p in b:
                half[p] = (side, b[0])
    return half


def write(path, rows, fields=None):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields or list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def main(folder):
    rows = tablets(folder)
    half = split(rows)
    write(HERE / "split.csv", [dict(pin=p, block=b, half=s, date=rows[p]["row"]["Date"].strip()) for p, (s, b) in sorted(half.items())])
    print("records with text", len(rows), Counter(r["kind"] for r in rows.values()))
    for s in ("dev", "test"):
        pins = [p for p in half if half[p][0] == s]
        bs = Counter(half[p][1] for p in pins)
        print(s, "tablets", len(pins), "blocks", len(bs), "largest", bs.most_common(5))
        print("  years", sorted(Counter(rows[p]["y"] for p in pins).items()))
    dev = {p for p in half if half[p][0] == "dev"}; test = set(half) - dev
    from inclusion import assert_separate
    print("families separate", assert_separate(dev, test))
    cod = Counter(c for p in dev for c in rows[p]["codices"])
    left = []
    for p in test:
        shared = sum(1 for q in dev if rows[q]["codices"] & rows[p]["codices"])
        left.append(len(dev) - shared)
    left.sort(); print("dev tablets left after leaving out shared volumes: min, quartiles, max",
                       left[0], left[len(left)//4], left[len(left)//2], left[3*len(left)//4], left[-1])


if __name__ == "__main__":
    main(sys.argv[1])
