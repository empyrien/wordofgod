"""Read place letters, town surnames and plainly written towns.

python3 towns.py COLLECTION   counts what can be tested. It compares nothing.
"""
import csv, importlib.util, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent / "partial-inventory"), str(HERE.parent / "recipient-names")]
import common as K
from inventory import records
spec = importlib.util.spec_from_file_location("namecode", HERE.parent / "name-code" / "code.py")
namecode = importlib.util.module_from_spec(spec)
spec.loader.exec_module(namecode)
LETTER = {K.norm(k): v for k, v in namecode.LETTER.items()}
HEADS = {K.norm(x) for x in "ارض مدينه ديار بلد بلاد".split()}
ORDINARY = set("را يا با تا ها ا و".split())  # also common words, so not read as the first letter
# Towns whose names are also common words are not looked for in the running text.
NOT_PLAIN = {"Qum", "Nur", "Khuy", "Lar", "Sidih", "Marv", "Sari", "Mashhad", "Arak"}
TOWNS = {}
SURNAME, ENGLISH = {}, {}
for row in csv.DictReader((HERE / "towns.csv").open(encoding="utf-8")):
    TOWNS[row["town"]] = K.norm(row["arabic"])
    for s in filter(None, row["surnames"].split("|")):
        SURNAME[s] = row["town"]
    for s in filter(None, row["english"].split("|")):
        ENGLISH[s] = row["town"]


def words(raw):
    return K.norm(raw.decode("utf-8-sig")).split()


def head(w):
    return w in HEADS or (w[:1] in "وبلف" and w[1:] in HEADS) or w in {"ال" + h for h in HEADS}


def codes(w):
    """(position, letters) for every place word followed by a letter or by letters joined with و."""
    out = []
    for i, x in enumerate(w[:-1]):
        if not head(x):
            continue
        j, first = i + 1, w[i + 1]
        joined = j + 1 < len(w) and (w[j + 1] == "و" and j + 2 < len(w) and w[j + 2] in LETTER
                                     or len(w[j + 1]) > 1 and w[j + 1][0] == "و" and w[j + 1][1:] in LETTER)
        if first not in LETTER or first in ORDINARY and not (first == "ها" and joined):
            continue
        letters = LETTER[first]
        j += 1
        while j < len(w) and len(letters) < 4:
            if w[j] == "و" and j + 1 < len(w) and w[j + 1] in LETTER:
                letters += LETTER[w[j + 1]]; j += 2
            elif len(w[j]) > 1 and w[j][0] == "و" and w[j][1:] in LETTER:
                letters += LETTER[w[j][1:]]; j += 1
            elif len(w[j]) == 1 and w[j] in LETTER and w[j] not in ORDINARY:
                letters += LETTER[w[j]]; j += 1
            else:
                break
        out.append((i, letters))
    return out


def surname(field):
    """Towns in the recipient's surname or after 'in', 'of' or a comma."""
    field = field.replace("’", "'").replace("‘", "'")
    found = {SURNAME[t] for t in re.findall(r"[A-Za-z']+", field) if t in SURNAME}
    found |= {ENGLISH[t] for t in re.findall(r"(?:\bin |\bof |, )([A-Z][A-Za-z']+)", field) if t in ENGLISH}
    return frozenset(found)


def plain(w):
    """Towns written out in full."""
    text = " " + " ".join(w) + " "
    return frozenset(t for t, a in TOWNS.items() if t not in NOT_PLAIN and
                     any(f" {p}{a} " in text for p in ("", "و", "ب", "ل")))


def matches(letters, town):
    """The fixed rule: first letter of the name (or the second if it begins with alif), the others later in order."""
    a = TOWNS[town].replace(" ", "")
    for start in ((0, 1) if a[0] == "ا" else (0,)):
        if a[start] == letters[0]:
            k = start + 1
            for l in letters[1:]:
                k = a.find(l, k) + 1
                if not k:
                    break
            else:
                return True
    return False


def load(folder):
    for pin, row, raw in records(folder):
        w = words(raw)
        c = codes(w)
        if c:
            yield pin, row, w, c


if __name__ == "__main__":
    rows = list(load(Path(sys.argv[1])))
    for a in ("BB", "BH"):
        r = [x for x in rows if x[0][:2] == a]
        s = [x for x in r if surname(x[1]["Recipient"])]
        p = [x for x in r if plain(x[2])]
        print(a, len(r), "texts,", sum(len(x[3]) for x in r), "places;", len(s), "with a surname or town,",
              len({x[1]["Recipient"] for x in s}), "distinct recipients;", len(p), "with a town written out;",
              sum(len(l) > 1 for x in r for _, l in x[3]), "with two letters or more")
