"""Which final words depend on the order of five terms? Diagnostic, after observation."""
from collections import Counter, defaultdict
from itertools import permutations, accumulate
from pathlib import Path
import sys

from after import HERE, GROUPS, inv, h, listnums, string, phrase, load, save, shuffled
from first_cards import pack
from lists import texts
from lists_show import read_site, trace, books

READERS = {7: ("bay", "cloud", "fir", "hawthorn"), 9: ("amber", "birch", "dove", "frost", "gray", "pearl")}
SALTS = "five-terms-v1"


def orders(raw, dest, out):
    site, _ = read_site(13)
    assert site["source"] == "BH10307" and site["code"] == "fa1"
    d = books(raw, {site["source"], site["destination"]})
    t = trace(site, d)
    act = listnums(site["positions"])
    lead = t["offset"]
    values = [r["value"] for r in t["steps"] if r["stage"] == "list"]
    assert len(set(values[::2])) == 5 and values[1::2] == [6]*4 and lead == 267
    paths = []
    records = []
    for order in permutations(range(5)):
        change = values.copy()
        change[::2] = [values[2*j] for j in order]
        p = tuple(accumulate(change, initial=lead))[1:]
        assert p[-1] == act[-1]
        paths.append(p)
        records.append(dict(order="".join(str(x+1) for x in order), steps=string(change),
                            positions=string(p), seven=h(phrase(dest, p[2:])), nine=h(phrase(dest, p))))
    assert paths[0] == act and paths[-1] == listnums(site["reverse"])
    assert len(set(paths)) == 120 and set(Counter(p[2:] for p in paths).values()) == {2}
    assert len(set(p[2:] for p in paths)) == 60
    save(out/"orders.csv", records)
    per_slot = []
    endings = []
    for i in range(9):
        nums = [p[i] for p in paths]
        per_slot.append(dict(slot=i+1, given=act[i], positions=len(set(nums)),
                             spellings=len({dest[n-1] for n in nums}), same_position=nums.count(act[i]),
                             same_word=sum(dest[n-1] == dest[act[i]-1] for n in nums)))
        suffix = [p[i:] for p in paths]
        strings = [phrase(dest, p) for p in suffix]
        endings.append(dict(length=9-i, positions=len(set(suffix)), strings=len(set(strings)),
                            same_positions=suffix.count(act[i:]), same_words=strings.count(strings[0])))
    save(out/"slots.csv", per_slot)
    save(out/"endings.csv", endings)
    return paths


def cases(dest, paths, n):
    groups = defaultdict(list)
    for j, p in enumerate(paths, 1):
        groups[p[-n:]].append(j)
    final = inv.normalize(dest[paths[0][-1]-1])
    plain = [tuple(range(i-n+1, i+1)) for i, w in enumerate(dest, 1) if i >= n and inv.normalize(w) == final]
    plain.sort(key=lambda p: h(f"{SALTS}/plain/{n}/{p[-1]}"))
    for kind, panel in (("order", groups), ("plain", {p: [] for p in plain[:12]})):
        seen = set()
        for p, ids in panel.items():
            present = phrase(dest, p)
            digest = h(present)
            row = dict(code="fa1", n=n, arm=kind, positions=string(p), order_indices=string(ids),
                       reference=int(1 in ids))
            yield row
            if digest in seen:
                continue
            seen.add(digest)
            q = shuffled(p[:-1], f"{SALTS}/{n}/{kind}/{digest}") + p[-1:]
            yield dict(row, arm="mix" if kind == "order" else "shuffle", positions=string(q))


def generate(raw, out, private):
    out.mkdir()
    private.mkdir(mode=0o700)
    dest = texts(raw)
    paths = orders(raw, dest["fa1"], out)
    for n, readers in READERS.items():
        records = list(cases(dest["fa1"], paths, n))
        pack(raw, records, 2, readers, out/str(n), private/str(n), f"{SALTS}/{n}", False, dest)


def overlap(raw, out):
    """Contiguous uses of the final seven, and pairs exactly six positions apart."""
    dest = [inv.normalize(w) for w in texts(raw)["fa1"]]
    p = listnums(read_site(13)[0]["positions"])
    seven = tuple(dest[i-1] for i in p[-7:])
    query = {(i, k): seven[i:i+k] for k in range(2, 8) for i in range(8-k)}
    assert len(set(query.values())) == len(query)
    lookup = {t: address for address,t in query.items()}
    first = set(seven)
    hits = defaultdict(list)
    with (raw / "forms.tsv").open(encoding="utf-8") as f:
        for line in f:
            if not line.startswith(("BB", "BH")):
                continue
            pin, paragraph, *words = line.rstrip().split("\t")
            text = tuple(inv.normalize(string(words)).split())
            assert len(text) == len(words)
            for i, unit in enumerate(text):
                if unit not in first:
                    continue
                for length in range(2, min(7, len(text)-i)+1):
                    key = lookup.get(text[i:i+length])
                    if key is not None:
                        hits[key].append((pin, paragraph, i+1))
    found = []
    for key, words in query.items():
        for author in ("BB", "BH"):
            z = [r for r in hits[key] if r[0].startswith(author)]
            found.append(dict(start=key[0]+1, length=key[1], phrase=string(words), author=author,
                              occurrences=len(z), records=len({r[0] for r in z}),
                              families=len({GROUPS[r[0]]["main"] for r in z}),
                              in_book=sum(r[0]=="BH00002" for r in z),
                              first=".".join(map(str,z[0])) if z else ""))
    out.mkdir()
    save(out/"adjacent.csv", found)
    checks = []
    for a,b in zip(p[::2], p[1::2]):
        x, y = dest[a-1], dest[b-1]
        pos = [i+1 for i in range(len(dest)-6) if dest[i]==x and dest[i+6]==y]
        assert a in pos and b == a+6
        checks.append(dict(first=a, second=b, word1=x, word2=y,
                           adjacent=sum(t==x and u==y for t,u in zip(dest,dest[1:])),
                           six=len(pos), starts=string(pos)))
    save(out/"six.csv", checks)


if __name__ == "__main__":
    if sys.argv[1] == "cards":
        generate(*map(Path, sys.argv[2:]))
    elif sys.argv[1] == "overlap":
        overlap(*map(Path, sys.argv[2:]))
    else:
        raise SystemExit("Choose cards or overlap")
