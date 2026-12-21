"""Index references to letters and numbers, keeping digits separate from prose."""

from collections import Counter, defaultdict
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree
import zipfile

from middle import HERE, c
from ends import SCHOOL, documents
from openings import save

PATTERNS = {
    "hm": r"(?:و|ف|ب|ل|ك|ال|وال|بحق)?ح *م(?:ع *س *ق)?",
    "names": r"(?:و|ف|ب)?(?:ال)?حا[ءا]? *(?:و *)?(?:ال)?ميم(?:ا)?",
    "maryam": r"(?:و|ب|ف|ل)?ك *ه *ي *ع *ص",
    "second": r"(?:و|ب|ف|ل)?ح *م *ع *س *ق",
    "width": r"(?:و|ف|ال|ب|بلا|بال)?(?:ثماني?[هة]? *(?:و *)?(?:ال)?اربع[يو]ن|ثمان *(?:و *)?اربع[يو]ن|چهل *(?:و *)?هشت)",
    "total": r"(?:و|ف|ب)?(?:الفي?ن|الفان|الفي) *و *(?:ثلث|ثلاث) *(?:ما[ئي]|م[ئي])(?:ت|[ةه])? *و *اربع[هة]?|(?:و|ف|ب)?دو *هزار *و *سي? *صد *و *چهار",
    "chart": r"[^ ]{0,4}ز(?:ا[يئ]|[يئ]|ا)رج[هةات]*",
    "chord": r"(?:و|ف|ب|ل|ك|فل|بال|وال|ال|فال|لل)?(?:وتر|اوتار)(?:ا|ه|ها)?",
    "verse": r"س[وؤ]ال *عظيم *الخلق",
    "line": r"لعمرك *ما *تدري *الضوارب",
}
OPS = {
    "product": r"[^ ]{0,4}(?:ضرب|يضرب|تضرب|مضروب|مضاعف|تكعيب|مجذور|تربيع|مربع|جذر|توان)[^ ]{0,5}",
    "number": r"[^ ]{0,4}(?:عدد|حساب|اعداد|ابجد|حاصل|مقدار|استنطاق)[^ ]{0,5}",
    "letter": r"[^ ]{0,4}(?:حرف|حروف|تكسير|جدول|قطر)[^ ]{0,5}",
    "mercy": r"(?:و|ب|ف|ال|وال|بال|ل|لل)?رحم[تةه](?:ه|ك|ي|نا)?",
}


def compiled(d):
    return {k: re.compile("(?<!\\S)(?:" + v + ")(?!\\S)") for k, v in d.items()}


PATS = compiled(PATTERNS)
HELP = compiled(OPS)


def school_text(folder):
    for key, meta in sorted(json.loads(SCHOOL.read_text()).items()):
        path = folder / meta["url"].rsplit("/", 1)[1]
        with zipfile.ZipFile(path) as z:
            root = ElementTree.fromstring(z.read("word/document.xml"))
        rows = []
        for i, node in enumerate(root.iterfind(".//{*}p"), 1):
            if i <= 4:
                continue
            s = "".join(
                a.text or "" if a.tag.endswith("}t") else " "
                for a in node.iter()
                if a.tag.rsplit("}", 1)[-1] in {"t", "tab", "cr", "br"}
            )
            rows.append((i, s))
        assert (
            c.sha256(
                " ".join(t for _, s in rows if (t := c.inv.normalize(s))).encode()
            ).hexdigest()
            == meta["text"]
        )
        yield key, rows


def raw_rows(base, folder):
    yield from school_text(folder)
    for k, raw in documents(base):
        yield k, list(enumerate(c.inv.paragraphs(raw), 1))


def dig(s):
    for hit in re.finditer(r"\d+(?:[٬,]\d{3})?", s):
        n = int(hit[0].replace(",", "").replace("٬", ""))
        if n in (48, 2304):
            yield n, hit.start()


def inspect(base, school, out):
    counts = defaultdict(Counter)
    cues = []
    numbers = []
    parallel = {}
    for k, rows in raw_rows(base, school):
        group = k[:2]
        counter = counts[group]
        counter["documents"] += 1
        for p, s in rows:
            t = c.inv.normalize(s)
            if k in ("SA063", "SA064") and p >= 6:
                parallel[k, p] = t
            for n, at in dig(s):
                counter["digits" + str(n)] += 1
                numbers.append(
                    dict(
                        pin=k,
                        p=p,
                        location=at + 1,
                        number=n,
                        product=int(bool(HELP["product"].search(t))),
                        letter=int(bool(HELP["letter"].search(t))),
                        cue=int(
                            any(
                                PATS[tag].search(t)
                                for tag in ("hm", "names", "maryam", "second")
                            )
                        ),
                    )
                )
            # Candidate selection uses fully normalized base letters only.
            flat = t.replace(" ", "")
            if not any(
                st in flat
                for st in (
                    "حم",
                    "حا",
                    "كهي",
                    "اربع",
                    "چهل",
                    "الف",
                    "هزار",
                    "زاي",
                    "زائ",
                    "زيرج",
                    "زئرج",
                    "زارج",
                    "وتر",
                    "اوتار",
                    "عظيمالخلق",
                    "تدريالضوارب",
                )
            ):
                continue
            for tag, rx in PATS.items():
                for hit in rx.finditer(t):
                    counter[tag] += 1
                    word = t.count(" ", 0, hit.start()) + 1
                    words = t.split()
                    j = word - 1
                    stop = j + len(hit[0].split())
                    near = " ".join(words[max(0, j - 30) : stop + 30])
                    cues.append(
                        dict(
                            pin=k,
                            p=p,
                            word=word,
                            kind=tag,
                            form=hit[0],
                            **{n: int(bool(r.search(near))) for n, r in HELP.items()},
                            width=int(bool(PATS["width"].search(near))),
                            chart=int(bool(PATS["chart"].search(near))),
                        )
                    )
    a = {p: t for (k, p), t in parallel.items() if k == "SA063"}
    b = {p: t for (k, p), t in parallel.items() if k == "SA064"}
    assert a == b and set(b) == set(range(6, 131))
    data = []
    for g, d in sorted(counts.items()):
        data.append(
            dict(
                section=g,
                **{
                    tag: d[tag]
                    for tag in ("documents", *PATTERNS, "digits48", "digits2304")
                },
            )
        )
    c.write(out / "phrases.csv", cues)
    c.write(out / "figures.csv", numbers)
    c.write(out / "index.csv", data)
    return cues, numbers, b


def poems(d):
    long = d[108].split("هكذا ")[1].split(" فانه ")[0].replace(" ", "")
    expanded = d[129].split("الصورة ")[1].split(" وهو ")[0].replace(" ", "")
    without = "".join(x for j, x in enumerate(expanded, 1) if j not in {5, 23, 32})
    assert all(expanded[j - 1] == "ن" for j in (5, 23, 32))
    assert len(long) == 48 and len(expanded) == 46 and len(without) == 43
    return {
        "paragraphs_6_through_130_identical": True,
        "model_one": {"expanded": long, "length": len(long)},
        "model_two": {
            "as_displayed": expanded,
            "letters": len(expanded),
            "tanwin_positions": [5, 23, 32],
            "before_tanwin": without,
            "length": len(without),
            "with_5": len(without) + 5,
        },
    }


def main(base, school, out):
    out.mkdir(exist_ok=True, parents=True)
    r, n, d = inspect(base, school, out)
    a = poems(d)
    save(out / "poems.json", a)
    print("Locations", len(r), len(n))
    print(
        "With square or number of 48",
        Counter(
            (v["pin"][:2], v["kind"])
            for v in r
            if (v["product"] or v["width"])
            and v["kind"] not in ("width", "chord", "chart")
        ),
    )
    return r, n, a


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
