"""Independently check the inventory split, normalized forms and reported paths.

No import from the search code. Work only with discovery families. The file
checks and group split are also useful without running the whole search.
"""

import argparse
from array import array
from bisect import bisect_right
from itertools import groupby
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
import tarfile
import unicodedata

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parent
INV = STUDIES / "partial-inventory"
PRAYER = "BB00432"
FOLDS = dict(zip("آأإٱیکىۀة", "اااايكيهه"))


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            digest.update(block)
    return digest.hexdigest()


def include(label, prayer):
    digest = hashlib.sha256(f"opus-second/{label}".encode()).digest()
    return label == prayer or int.from_bytes(digest, "big") % 3 != 2


def inventory():
    rows = read_csv(STUDIES / "text-families" / "components.csv")
    coverage = {r["pin"]: r for r in read_csv(INV / "coverage.csv")}
    master = {r["pin"]: r["main"] for r in rows}
    assert set(coverage) == set(master) and len(master) == len(rows) == 12312
    selected = {p: g for p, g in master.items() if include(g, master[PRAYER])}
    others = set(master) - set(selected)
    assert set(selected.values()).isdisjoint(master[p] for p in others)
    sizes = {r["pin"]: int(r["words"]) for r in rows if r["pin"] in selected}
    assert (len(sizes), len(set(selected.values())), sum(sizes.values())) == (8213, 8041, 4200625)
    return selected, coverage, sizes


def tokens(paragraph):
    # Preserve the source token number before the study's waw handling.
    pieces = []
    for char in unicodedata.normalize("NFKC", paragraph):
        if char in "ـ\u200c\u200d" or unicodedata.category(char)[0] == "M":
            continue
        if char.isalpha() and "ARABIC" in unicodedata.name(char, ""):
            pieces.append(FOLDS.get(char, char))
        else:
            pieces.append(" ")
    return "".join(pieces).split()


def discovery(folder):
    """Take only selected IDs out of the tar files. No reserve paragraphs."""
    manifest = json.loads((INV / "snapshot.json").read_text(encoding="utf-8"))
    selected, coverage, sizes = inventory()
    seen = set()
    for name, expected in manifest["sha256"].items():
        path = folder / name
        assert file_hash(path) == expected, name
        if not name.startswith("original-"):
            continue
        with tarfile.open(path, mode="r:") as archive:
            for entry in archive:
                pin = Path(entry.name).name.removesuffix(".txt")
                if pin not in selected or not entry.isfile():
                    continue
                assert pin not in seen, pin
                seen.add(pin)
                data = archive.extractfile(entry).read()
                assert hashlib.sha256(data).hexdigest() == coverage[pin]["original_sha256"], pin
                text = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
                paragraphs = [s.strip() for s in re.split(r"\n[ \t]*\n+", text.strip()) if s.strip()]
                assert len(paragraphs) == int(coverage[pin]["paragraphs"]), pin
                grouped = [tokens(s) for s in paragraphs]
                assert sum(map(len, grouped)) == sizes[pin], pin
                yield pin, selected[pin], grouped
    assert seen == set(selected)


def shape(word):
    # Distinct codes for final and non-final positions. Code point, not ink.
    fixed = ["جحخچ", "ذد", "ژرز", "شس", "ضص", "ظط", "غع"]
    classes = fixed + ["بتثپني", "فق"]
    last = fixed + ["پثتب"]
    return "".join(
        next((g[0] for g in (last if i == len(word) else classes) if ch in g), ch)
        for i, ch in enumerate(word, 1)
    )


def known_pairs():
    positive = [
        ("يحسبون", "يحسنون"), ("يسقين", "يشفين"), ("زينت", "زينب"),
        ("حيتان", "جنتان"), ("زمرا", "رمزا"), ("الغرس", "العرش"),
    ]
    negative = [("ن", "ت"), ("فق", "قف"), ("ك", "گ"), ("في", "فت"), ("حيتان", "حيطان")]
    for a, b in positive:
        assert shape(a) == shape(b), (a, b)
    for a, b in negative:
        assert shape(a) != shape(b), (a, b)
    return len(positive), len(negative)


def binary(path, kind="i"):
    data = array(kind)
    with path.open("rb") as stream:
        data.fromfile(stream, path.stat().st_size // data.itemsize)
    return data


def grammatical(word):
    # Literal interpretation of the affix rule. It is not a morphological parser.
    for group in ("[وف]", "(?:ال|بال|كال|لل)", "[بسكل]", "[اتني]"):
        word = re.sub("^" + group + "(?=.{3})", "", word, count=1)
    word = re.sub(r"(?<=...)(?:هما|كما|تما|هم|هن|كم|كن|تم|نا|ها|ني|وا|ون|ين|ان|ات)$", "", word)
    return re.sub(r"(?<=...)[اتكنهي]$", "", word)


def lexical(left, right):
    # "Lexical" under the plan. Surface forms can still belong to one root.
    if left[0] in "يتن" and right[0] in "يتن" and left[1:] == right[1:]:
        return False
    return grammatical(left) != grammatical(right)


class Audit:
    def __init__(self, output):
        text = output / "text"
        self.panel = output / "panels" / "searched"
        self.names = (text / "names.txt").read_text(encoding="utf-8").splitlines()
        self.idx = {v: k for k, v in enumerate(self.names)}
        assert len(self.idx) == len(self.names)
        self.records = json.loads((self.panel / "records.json").read_text())
        self.raw = binary(self.panel / "old.bin")
        self.words = binary(self.panel / "words.bin")
        self.flags = binary(self.panel / "flag.bin", "B")
        cols = binary(self.panel / "paragraphs.bin")
        self.rows = [tuple(cols[i:i + 5]) for i in range(0, len(cols), 5)]
        self.by_id = {r[0]: i for i, r in enumerate(self.records)}
        self.locate = {(self.records[r][0], n): p for p, (_, _, r, n, _) in enumerate(self.rows)}
        self.text = text

    def check_input(self, folder):
        """Re-read the original archives and verify the word behind each table entry."""
        before = array("i", [-1]) * len(self.words)
        unjoined = defaultdict(set)
        typed = (self.text / "typed.txt").read_text(encoding="utf-8").splitlines()
        normalized = [tokens(w) for w in typed]
        spelling = binary(self.panel / "form.bin")
        seen = 0
        display_misses = 0
        for pin, label, paragraphs in discovery(folder):
            seen += 1
            unjoined.setdefault(label, set())
            r = self.by_id[pin]
            _, group, _, _, p, stop, orig_size, short = self.records[r]
            assert group == label
            source = skipped = 0
            for n, words in enumerate(paragraphs, 1):
                first = source + 1
                source += len(words)
                if len(words) - words.count("و") < 8:
                    skipped += 1
                    continue
                a, b, rec, number, start = self.rows[p]
                assert (r, n, first) == (rec, number, start)
                k = a
                pending = 0
                for o, w in enumerate(words, first):
                    if w == "و":
                        pending += 1
                        continue
                    assert self.raw[k] == o and self.flags[k] // 2 == pending, (pin, n, o)
                    before[k] = self.idx[w]
                    if normalized[spelling[k]] != [w]:
                        display_misses += 1
                    unjoined[label].add(self.idx[w])
                    pending = 0
                    k += 1
                assert k == b
                p += 1
            assert (source, skipped, p) == (orig_size, short, stop)
        assert seen == len(self.by_id) == len(self.records)
        assert -1 not in before
        raw_uses = Counter()
        for forms in unjoined.values():
            raw_uses.update(forms)
        assert all(raw_uses[w] == n for w, n in enumerate(binary(self.text / "early.bin")))
        split = 0
        for a, b, r, _, _ in self.rows:
            members = unjoined[self.records[r][1]]
            for k in range(a, b):
                i = before[k]
                word = self.names[i]
                if word.startswith("و") and len(word) >= 5:
                    j = self.idx.get(word[1:])
                    if j is not None and raw_uses[j] - int(j in members) >= 5:
                        i = j
                        split += 1
                assert self.words[k] == i and (self.flags[k] & 1) == (i != before[k]), k
        return dict(records=seen, families=len(unjoined),
                    original_tokens=sum(r[6] for r in self.records),
                    included_paragraphs=len(self.rows), scored_tokens=len(self.words),
                    detached=split, typed_form_mismatches=display_misses)

    def groups(self):
        for label, records in groupby(self.records, key=lambda r: r[1]):
            group = list(records)
            yield label, group[0][4], group[-1][5]

    def present(self, start, end):
        words = set()
        pairs = set()
        for a, b, *_ in self.rows[start:end]:
            words.update(self.words[a:b])
            pairs.update(zip(self.words[a:b - 1], self.words[a + 1:b]))
        return words, pairs

    def check_pairs(self):
        """Rebuild family support and the margins from every included place."""
        self.support, self.pairs = Counter(), Counter()
        self.bygroup = {}
        for group, start, stop in self.groups():
            word_types, pair_types = self.present(start, stop)
            self.support.update(word_types)
            self.pairs.update(pair_types)
            self.bygroup[group] = (start, stop)
        self.incoming, self.outgoing = Counter(), Counter()
        for (x, y), weight in self.pairs.items():
            self.outgoing[x] += weight
            self.incoming[y] += weight
        self.total = sum(self.incoming.values())
        key = binary(self.text / "pair_keys.bin", "q")
        count = binary(self.text / "pair_counts.bin")
        assert len(self.pairs) == len(key) == len(count)
        assert all(x < y for x, y in zip(key, key[1:]))
        assert all(self.pairs[divmod(k, 2 ** 20)] == n for k, n in zip(key, count))
        return dict(word_types=len(self.support), pair_types=len(self.pairs), family_pairs=self.total)

    def leave_out(self, group):
        local, seen = self.present(*self.bygroup[group])
        plus = Counter(y for x, y in seen)
        minus = Counter(x for x, y in seen)
        vocab = len(self.support) - sum(self.support[w] == 1 for w in local)
        total = self.total - len(seen)

        def value(x, y):
            p = (self.incoming[y] - plus[y] + .5) / (total + .5 * vocab)
            n = self.pairs[x, y] - int((x, y) in seen)
            m = self.outgoing[x] - minus[x]
            raw = math.log((n + 5 * p) / ((m + 5) * p))
            return max(-3_000_000, min(3_000_000, math.floor(raw * 1e6 + 0.5)))

        def established(w):
            return len(self.names[w]) >= 3 and self.support[w] - int(w in local) >= 5
        return value, established

    def place(self, p, i):
        _, _, r, n, first = self.rows[p]
        return dict(pin=self.records[r][0], paragraph=n,
                    record_word=self.raw[i], word=self.raw[i] - first + 1)

    def check_paths(self, output):
        from neighbors import table, ALPHABET

        def load(name):
            return json.loads((output / name).read_text(encoding="utf-8"))

        selected = load("maps/selected.json")["selected"]
        translations = [table(m) for m in [ALPHABET] + [s["image"] for s in selected]]
        paths = defaultdict(list)
        starts = [r[0] for r in self.rows]
        for m in range(len(translations)):
            base = "real" if m == 0 else f"controls/{m:02d}"
            items = load(f"{base}/passages.json")
            best = load(f"{base}/best.json")
            for i, item in enumerate(items + ([best] if best else [])):
                paths[item["family"]].append((m, "best" if i == len(items) else "passage", item))
        prayer = load("real/prayer.json")
        if prayer.get("passage"):
            paths[self.records[self.by_id[prayer["record"]]][1]].append((0, "prayer", prayer["passage"]))
        if prayer.get("best"):
            best = dict(prayer["best"])
            i = best.pop("at")
            p = bisect_right(starts, i) - 1
            for edge in ("start", "end"):
                best[edge] += i - starts[p]
            paths[self.records[self.by_id[prayer["record"]]][1]].append(
                (0, "prayer max", dict(paragraph=p, run=best)))
        counts, verified = Counter(), []
        for label, entries in paths.items():
            gain, established = self.leave_out(label)
            for m, kind, item in entries:
                inner, last = translations[m]

                def key(w):
                    return w[:-1].translate(inner) + w[-1].translate(last)
                p, run = item["paragraph"], item["run"]
                base, stop, r, *_ = self.rows[p]
                assert label == self.records[r][1]
                start, end = base + run["start"], base + run["end"]
                assert base <= start <= end < stop
                ray = run["words"]
                original = self.words[start:end + 1]
                assert len(ray) == len(original)
                next_part = item.get("next", {})
                add = next_part.get("words", [])
                assert not add or len(add) == 8 and end + 8 < stop
                target = ray + add
                changed = [self.words[start + i] != v for i, v in enumerate(target)]
                assert run["changed"] + next_part.get("changed", []) == changed
                keep = 0
                ids = set()
                for i, v in enumerate(target):
                    x, y = self.names[self.words[start + i]], self.names[v]
                    if x != y:
                        assert key(x) == key(y) and established(v)
                        if i < len(ray) and lexical(x, y):
                            ids.add(y)
                        keep = 0
                    elif len(x) >= 3:
                        keep += 1
                        assert keep < 3
                assert len(ids) >= 4
                for j in (0, -1):
                    assert lexical(self.names[original[j]], self.names[ray[j]])
                joins = [gain(x, y) if changed[i] or changed[i + 1] else None
                         for i, (x, y) in enumerate(zip(target, target[1:]))]
                k = len(ray) - 1
                assert sum(v or 0 for v in joins[:k]) == run["score"]
                if add:
                    assert sum(v or 0 for v in joins[k:]) == next_part["gain"]
                if "text" in item:
                    text = item["text"]
                    assert joins[:k] == text["joins"]
                    assert text["typed"].split() == [self.names[i] for i in original]
                    assert text["second"].split() == [self.names[i] for i in ray]
                    assert text["first"] == self.place(p, start) and text["last"] == self.place(p, end)
                counts["real" if m == 0 else "control"] += 1
                counts["available_continuations"] += bool(add)
                counts["scored_joins"] += sum(v is not None for v in joins)
                if kind == "passage" and not item["doubt"]:
                    side = "real" if m == 0 else "control"
                    for i, v in enumerate(ray):
                        if changed[i]:
                            change = "lexical" if lexical(self.names[original[i]], self.names[v]) else "grammatical"
                            counts[f"{side}_{change}"] += 1
                        else:
                            counts[f"{side}_unchanged"] += 1
                if m == 0:
                    longest = max([len(list(g)) for flag, g in groupby(changed[:len(ray)]) if not flag] or [0])
                    verified.append(dict(**self.place(p, start), kind=kind, words=len(ray),
                                         different=sum(changed[:len(ray)]), distinct_lexical=len(ids),
                                         longest_unchanged=longest, score=run["score"],
                                         exclusion=item.get("doubt", ""), continuation=bool(add)))
        return dict(checked=dict(counts), real=verified)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("output", type=Path, help="study.py output, after 'run'")
    parser.add_argument("checks", type=Path, help="separate directory for the independent evidence")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Verification requires assertions. Remove -O.")
    out = args.checks
    out.mkdir(parents=True, exist_ok=True)

    def save(name, data):
        (out / name).write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=1) + "\n",
                                encoding="utf-8")
    data = Audit(args.output)
    summary = dict(shape_checks=known_pairs(), inputs=data.check_input(args.collection),
                   pairs=data.check_pairs())
    save("alignment.json", summary)
    print(summary, flush=True)
    paths = data.check_paths(args.output)
    save("paths.json", paths)
    print(paths["checked"], flush=True)
    from neighbors import audit_pairs
    neighbors = audit_pairs(data, args.output, out / "pair-positions.csv")
    save("proximity.json", neighbors)
    print(neighbors["contrasts"])


if __name__ == "__main__":
    main()
