"""Use one extraction policy across the Labib print, without hand corrections.
Requires pypdf 6.21.4 for the locked file. Body starts after its header tokens.
"""

from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
import re, sys
from radical_context import parse, BASIC, EXTRA, build, LETTERS
from name_shapes import ORDER
from number_lookup import write
from circle_text import conjunctions
from stage import normalize, read


def labib(path):
    from pypdf import PdfReader

    assert (
        sha256(Path(path).read_bytes()).hexdigest()
        == "f9a728ba5504dce3d452ea6778a318cf92f88a01072268c818472e52d4b479ec"
    )
    doc = PdfReader(path)
    pages = " ".join(t.extract_text() for t in doc.pages[20:46])
    text = normalize(pages)
    assert len(text.split("بسم")) == 21
    for i, unit in enumerate(text.split("بسم")[1:], 1):
        body = re.split("عبد[ها]* ?الذكر(?: |$)", unit)
        assert len(body) == 2, (i, len(body))
        words = body[0].split()
        if words[-1] == "مهر":
            words.pop()
        # Number of printed words after bism before the body.
        skip = {2: 4, 3: 2, 12: 4, 19: 5}.get(i, 3)
        yield i, tuple(conjunctions(" ".join(words[skip:])).split())


def partial(path):
    docs = defaultdict(list)
    for k, n, t in read(path):
        if k not in ORDER:
            continue
        i = ORDER.index(k) + 1
        if n > {1: 1, 20: 2}.get(i, 3):
            docs[i].extend(conjunctions(t).split())
    yield from sorted(docs.items())


def apart(words):
    s = " ".join(words)
    return tuple(re.sub(r"(?<!\S)((?:و|ل|ول)?هو)(?=ال\S+)", r"\1 ", s).split())


def names(w, experiment=False):
    out = [(form, g) for m, form, g in parse(w) if m == "article"]
    if experiment and len(w) == 7 and w.startswith("الم") and w[4] == "ي" and set(w) <= LETTERS:
        out.append(("H", w[3] + w[5:]))
    return out


def near(a, b):
    a, b = sorted([a, b], key=len)
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    return len(b) == len(a) + 1 and any(a == b[:j] + b[j + 1 :] for j in range(len(b)))


def transcript(rows, split=False, experimental=False):
    results = []
    frequency = Counter()
    alphabet = {}
    for i, w in rows:
        if split:
            w = apart(w)
        enc = [names(t, experimental) for t in w]
        alphabet[i] = "".join(
            c
            for c in sorted(LETTERS)
            if c not in "".join(w).translate(str.maketrans("ةؤئ", "هوي"))
        )
        for j, (x, y, z) in enumerate(zip(w, w[1:], w[2:])):
            if x == y:
                continue
            for a, g in enc[j]:
                for b, h in enc[j + 1]:
                    ext = EXTRA | ({"H"} if experimental else set())
                    if g != h or not (a in BASIC and b in ext or b in BASIC and a in ext):
                        continue
                    forecast = build("article", g, "F")
                    grade = "exact" if z == forecast else "one" if near(z, forecast) else "far"
                    frequency[grade] += 1
                    results.append(
                        dict(
                            i=i,
                            j=j + 1,
                            pair=[x, y],
                            root=g,
                            shape=a + b,
                            forecast=forecast,
                            observed=z,
                            grade=grade,
                        )
                    )
    return dict(summary=frequency, examples=results, alphabet=alphabet)


def collate(left, right):
    out = []
    for trial in left:
        candidates = [r for r in right if r["i"] == trial["i"] and r["root"] == trial["root"]]
        out.append(
            dict(
                i=trial["i"],
                pair=trial["pair"],
                prediction=trial["forecast"],
                actual=trial["observed"],
                distance=trial["grade"],
                same_pair=[q["observed"] for q in candidates if trial["pair"] == q["pair"]],
                other_pair=[
                    [q["pair"], q["observed"]] for q in candidates if trial["pair"] != q["pair"]
                ],
            )
        )
    return out


def main(path, local):
    out = {}
    versions = {"PI": list(partial(local)), "print": list(labib(path))}
    for name, docs in versions.items():
        for split, exp, key in [
            (False, False, "literal"),
            (True, False, "separate_huwa"),
            (True, True, "additional_shape"),
        ]:
            out[name + "." + key] = transcript(docs, split, exp)
    out["align"] = collate(
        out["PI.literal"]["examples"], out["print.additional_shape"]["examples"]
    )
    return out


if __name__ == "__main__":
    write(main(*sys.argv[1:3]), sys.argv[3])
