"""Check surface forms of five titles. Retain every extra preposition or suffix.
No claim that a regular expression identifies Arabic roots perfectly.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import sys
from read_streams import family
from intact_spans import save, library
from three_ends import positions
from five_links import gaps, TARGET, names
from number_lookup import write

HERE = Path(__file__).resolve().parent
VOWELS = ("", "ا", "ي", "ك", "ه", "نا", "ها", "هم", "كم", "يه", "يته", "يتي", "يتك", "ية", "يت")
EXPANDED = VOWELS + ("يتها",)
PRAISE = ("حبب", "قصد", "عبد", "حمد")
FILL = PRAISE + ("عرف", "وصف")
MODES = ("basic", "extra")
SOURCES = ("BB", "BH", "AB", "IT")


@lru_cache(maxsize=180000)
def match(w):
    if "م" not in w or "و" not in w or len(w) < 5 or len(w) > 12:
        return None
    token = w
    pre = ""
    if token.startswith("و"):
        pre = "و"
        token = token[1:]
    wide = False
    if token[:1] in ("ب", "ل", "ف", "ك"):
        pre += token[0]
        token = token[1:]
        wide = True
    article = token.startswith("ال") or (pre.endswith("ل") and token.startswith("ل"))
    if article:
        n = 2 if token.startswith("ال") else 1
        pre += token[:n]
        token = token[n:]
    if len(token) < 5 or token[0] != "م" or token[3] != "و":
        return None
    r = token[1:3] + token[4]
    s = token[5:]
    if not r.isalpha() or s not in EXPANDED or (article and s):
        return None
    assert pre + "م" + r[:2] + "و" + r[-1] + s == w
    return r, pre, s, wide or s not in VOWELS


def forms(w):
    return [(i, x[0], x[1], x[2], x[3]) for i, t in enumerate(w) if (x := match(t))]


def chunks(t):
    if not t:
        return
    j = 0
    for i in range(1, len(t)):
        if t[i][0] - t[i - 1][0] > 20:
            yield t[j:i]
            j = i
    yield t[j:]


def pack(a, ps, ns):
    ids = [t[0] for t in a]
    return dict(
        at=[j + 1 for j in ids],
        local=positions(ps, ns, ids),
        gaps=gaps(ids),
        core=[t[1] for t in a],
        prefix=[t[2] for t in a],
        suffix=[t[3] for t in a],
    )


def scan(w, ps, ns, m):
    runs = []
    planned = defaultdict(list)
    for c in chunks(m):
        if len(c) < 3:
            continue
        if len(c) >= 4 and len({z[1] for z in c}) >= 4:
            runs.append(pack(c, ps, ns))
        r = tuple(t[1] for t in c)
        for j in range(len(r) - 2):
            if r[j : j + 3] in (PRAISE[:3], ("حبب", "عبد", "قصد")):
                planned["suffixes"].append(
                    dict(
                        **pack(c[j : j + 6], ps, ns),
                        order=names(r[j : j + 3]),
                        four=r[j : j + 4] == PRAISE,
                        six=r[j : j + 6] == FILL,
                    )
                )
    indexed = [(x, i) for i, x in enumerate(m) if x[1] in TARGET]
    for k in [4, 5]:
        for j in range(len(indexed) - k + 1):
            a = indexed[j : j + k]
            first = a[0][1]
            last = a[-1][1]
            t = [v[0] for v in a]
            v = [u[1] for u in t]
            if len(set(v)) < k or max(gaps([x[0] for x in t])) > 20:
                continue
            row = pack(t, ps, ns)
            planned[str(k)].append(
                dict(
                    **row,
                    words=[w[q[0]] for q in t],
                    order=names(v),
                    equal=len(set(row["gaps"])) == 1,
                    unbroken=last - first == k - 1,
                )
            )
    return runs, planned


def checks():
    tests = {
        "معروف": ("عرف", "", "", False),
        "وللموصوف": ("وصف", "ولل", "", True),
        "والمحبوب": ("حبب", "وال", "", False),
        "ومعروفيته": ("عرف", "و", "يته", False),
        "محبوبا": ("حبب", "", "ا", False),
        "مقصوديتها": ("قصد", "", "يتها", True),
        "والمعبودا": None,
        "والعزيز": None,
    }
    for x, y in tests.items():
        assert match(x) == y
    w = "معروف وصف محبوبا لموصوف معروفيته محمود ومعبودي".split()
    assert len(forms(w)) == 6


def main(paths, details):
    checks()
    report = {}
    data = {}
    for mode in MODES:
        data[mode] = dict(runs=[], titles=[], totals=defaultdict(Counter))
    for k, w, ps, ns in library(paths):
        m = forms(w)
        if not m:
            continue
        for mode in MODES:
            tab = data[mode]
            s = k[:2]
            marks = [t for t in m if mode == "extra" or not t[4]]
            rec = tab["totals"][s]
            rec["marks"] += len(marks)
            rec["target"] += sum(t[1] in TARGET for t in marks)
            runs, planned = scan(w, ps, ns, marks)
            for r in runs:
                rec["runs"] += 1
                rec["multiline"] += int(r["local"][0][0] != r["local"][-1][0])
                rec["words_in_runs"] += len(r["at"])
                tab["runs"].append(dict(pin=k, family=family(k), **r))
            if not planned:
                continue
            tab["titles"].append(dict(pin=k, family=family(k), **planned))
            for t in planned.get("suffixes", []):
                rec[t["order"]] += 1
                rec["CDEF"] += int(t["four"])
                rec["CDEFAB"] += int(t["six"])
            for n in ("4", "5"):
                for t in planned.get(n, []):
                    rec[n + "_any"] += 1
                    rec[n + "_run"] += int(t["unbroken"])
                    rec[n + "_even"] += int(t["equal"])
    save(data, details)
    for mode, v in data.items():
        orders = {s: Counter() for s in SOURCES}
        clusters = {}
        qualified = []
        for row in v["titles"]:
            k = row["pin"]
            for item in row.get("5", []):
                orders[k[:2]][item["order"]] += 1
            eq = [t["local"][0][0] for t in row.get("5", []) if t["equal"]]
            if any(b - a <= 20 for a, b in zip(eq, eq[1:])):
                clusters[k] = eq
            if row.get("5") or any(t["four"] for t in row.get("suffixes", [])):
                qualified.append(
                    dict(
                        pin=k,
                        fives=row.get("5", []),
                        praise=[t for t in row.get("suffixes", []) if t["four"]],
                    )
                )
        report[mode] = dict(
            totals=v["totals"], orders=orders, clusters=clusters, series=qualified
        )
    return report


if __name__ == "__main__":
    write(main(sys.argv[1:4], sys.argv[4]), sys.argv[5])
