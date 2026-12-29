"""Shared code: the three groups of tablets, their words, the frozen rule and its scoring.

Not run by itself. The scripts score.py, companion.py, apply.py and sample.py import it.
"""
import ast, random, re, sys
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "recipient-names"))
import common as K  # noqa: E402  (also gives K.inventory)

NAMES = {n for n in K.TABLE.values() if len(n) >= 3}
CALL = {"يا", "ويا", "فيا", "اي", "واي"}
TITLES = set("جناب اقا ميرزا ملا حاجي حاج شيخ استاد كربلايي مشهدي سيد مير".split())
# Names of the table not read as a person when called. The first twelve were called at least 8 times in the development half
# and named the catalogue's recipient less than one time in four (names and epithets of God, «ورقه» leaf, «امه الله» handmaid
# of God, «طوبي» blessed, Khadíjih and others spoken to in passing). The last five are names of God, added without counting.
GOD = set("اسد امهالله حبيب خديجه سلطان طوبي عزيز عسكر مالك محبوب مقصود ورقه غني غفار غفور ستار جبار".split())
NABIL = "نبيل"
LIMIT = 100  # the call must begin within the first 100 words of the tablet
SEED, SHUFFLES = 20261218, 10000


def part(pin):
    return "test" if int(pin[2:]) % 2 else "dev"


def words_of(paragraph):
    """Normalised words of a paragraph, two-word names joined as the table writes them («عبد الحسين» → عبدالحسين,
    «ابا القاسم» → ابوالقاسم), each with the number of the original word where it begins."""
    flat = [(w, i) for i, raw in enumerate(paragraph.split()) for w in K.norm(raw).split()]
    out, k = [], 0
    while k < len(flat):
        w, i = flat[k]
        if k + 1 < len(flat):
            a = "ابو" if w in ("ابا", "ابي") else w
            nxt = flat[k + 1][0]
            if len(nxt) > 2 and a + nxt in NAMES:
                out.append((a + nxt, i)); k += 2; continue
        out.append((w, i)); k += 1
    return out


def tablets(folder, which):
    """which: dev (even number, recipient known), test (odd number, recipient known) or silent (Recipient field empty).
    Only Bahá'u'lláh's tablets. A tablet outside the group asked for is skipped before its text is read."""
    for pin, row, raw in K.inventory.records(Path(folder), "BH"):
        field = row["Recipient"].strip()
        if which == "silent":
            if field:
                continue
            who = None
        else:
            if not field or part(pin) != which:
                continue
            who = K.recipient(field)
            if not who:
                continue
            who = who[0]
        raw_paras = K.inventory.paragraphs(raw)
        paras = [words_of(p) for p in raw_paras]
        if any(paras):
            yield dict(pin=pin, row=row, names=who, raw=raw_paras, paras=[[w for w, _ in p] for p in paras],
                       where=[[i for _, i in p] for p in paras], words=sum(map(len, paras)))


def name_at(p, j):
    """The person named from word j on: (names, index after the name, cue), or None.
    Up to two titles are skipped. «X قبل Y» is X-Y, «X بعد Y» is Y-X, and نبيل in such a code is محمد (both 92).
    A second name directly after the first is joined to it («يا علي اكبر»)."""
    k = j
    while k < len(p) and k < j + 2 and p[k] in TITLES:
        k += 1
    if k >= len(p) or p[k] not in NAMES or p[k] in GOD:
        return None
    x = p[k]
    if k + 2 < len(p) and p[k + 1] in ("قبل", "بعد") and (p[k + 2] in NAMES or p[k + 2] == NABIL) and p[k + 2] not in GOD:
        a, b = x, p[k + 2]
        if p[k + 1] == "بعد":
            a, b = b, a
        a, b = ("محمد" if a == NABIL else a), ("محمد" if b == NABIL else b)
        if (a, b) == ("علي", "محمد"):
            return None  # the Báb
        return ((a, b) if a != b else (a,)), k + 3, "code"
    if k + 1 < len(p) and p[k + 1] in NAMES and p[k + 1] not in GOD and p[k + 1] != x:
        return (x, p[k + 1]), k + 2, "call"
    return (x,), k + 1, "call"


def calls(t):
    """Every place where a person is called by name with «يا» or Persian «اي» (not «يا ايها»), in reading order."""
    out, n = [], 0
    for pi, p in enumerate(t["paras"]):
        for i, w in enumerate(p):
            if w in CALL and i + 1 < len(p) and p[i + 1] not in ("ايها", "ايتها"):
                r = name_at(p, i + 1)
                if r:
                    out.append(dict(para=pi + 1, at=n + i, word=i, names=r[0], cue=r[2], end=r[1]))
        n += len(p)
    return out


def predict(t):
    """THE RULE. The first call of a person by name in the tablet, if it begins within its first LIMIT words; else None.
    High confidence: the prediction has two given names (a code with قبل/بعد, or two names together)."""
    c = calls(t)
    if not c or c[0]["at"] >= LIMIT:
        return None
    x = dict(c[0])
    x["high"] = len(x["names"]) == 2
    x["cue"] = ("code" if x["cue"] == "code" else "two names" if len(x["names"]) == 2 else "one name")
    x["later"] = [y["names"] for y in c[1:]]
    return x


def snippet(t, x, size=12):
    """At most 12 words of the original text, from the word before the call."""
    p = x["para"] - 1
    raw = t["raw"][p].split()
    a = t["where"][p][max(0, x["word"] - 1)]
    a = max(0, a - 1) if x["word"] == 0 else a
    return " ".join(raw[a:a + size])


def exact(pred, names):
    return tuple(pred) == tuple(names)


def partial(pred, names):
    return bool(set(pred) & set(names))


def shuffle_test(preds, truth, rng):
    """Deal the catalogue's names out again among the tablets with a prediction. Returns mean and p for exact and partial."""
    seen = (sum(map(exact, preds, truth)), sum(map(partial, preds, truth)))
    deck, null = list(truth), ([], [])
    for _ in range(SHUFFLES):
        rng.shuffle(deck)
        null[0].append(sum(map(exact, preds, deck)))
        null[1].append(sum(map(partial, preds, deck)))
    out = {}
    for k, s, z in (("exact", seen[0], null[0]), ("partial", seen[1], null[1])):
        out[k] = dict(observed=s, shuffled_mean=round(sum(z) / len(z), 2), shuffled_max=max(z),
                      precision=round(s / len(preds), 4) if preds else None,
                      shuffled_precision=round(sum(z) / len(z) / len(preds), 4) if preds else None,
                      p=(1 + sum(v >= s for v in z)) / (len(z) + 1))
    return out


def summary(rows, total, seed):
    """Coverage and precision of a list of scored rows, with the shuffle, for all predictions and the high-confidence ones."""
    out = dict(tablets=total)
    for label, sub in (("all", rows), ("high", [r for r in rows if r["high"]])):
        preds = [tuple(r["predicted"].split()) for r in sub]
        truth = [tuple(r["catalogue_names"].split()) for r in sub]
        out[label] = dict(predictions=len(sub), coverage=round(len(sub) / total, 4) if total else None,
                          **shuffle_test(preds, truth, random.Random(seed)))
    return out


def borrow(path, names, ns):
    """Take the named top-level definitions from another study's script without running the rest of it."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    keep = [n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.Assign)) and
            (getattr(n, "name", None) in names or any(getattr(t, "id", None) in names for t in getattr(n, "targets", []))))]
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(path), "exec"), ns)
    return ns


LINK = re.compile(r'<a href="([^"]*)">([^<]*)</a>')


def shelfmarks(field):
    """The Manuscripts field as plain text. An afnanlibrary.org viewer link is kept after its shelfmark."""
    out = []
    for item in field.split(","):
        item = item.strip()
        m = LINK.search(item)
        if m:
            url, mark = m[1].strip(), m[2].strip()
            item = f"{mark} {url}" if "afnanlibrary.org" in url else mark
        if item:
            out.append(item)
    return "; ".join(out)


def viewer(field):
    """The first afnanlibrary.org viewer link in the Manuscripts field, with its shelfmark."""
    for m in LINK.finditer(field):
        if "afnanlibrary.org" in m[1]:
            return m[1].strip(), m[2].strip()
    return None
