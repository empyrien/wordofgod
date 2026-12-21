"""Collate preselected readings and screen the two original-language PI panels."""

from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import c, save  # noqa: E402

PARTS = ["قدر حرفين", "وكيف فوق ذلك", "وقد نزلنا في مبادي الاختلافات"]
CANDIDATE = " ".join(PARTS)
L, R = "الاختلاف", "كلماتا"
PHRASES = [
    *PARTS,
    CANDIDATE,
    L + " قدر",
    "مبادي الاختلاف",
    L + " " + R,
    "ما يحب الله الاختلاف",
    "كلهم حق في ظهورهم",
    "ان لا يختلفون",
    "يرفع بها الاختلاف",
    "من شجرة واحدة",
    "عن اولي الحجاب",
    "الجلال الجليل",
    "يحصي درجاتها",
]


def fold(s):
    return c.inv.normalize(s)


def join_waw(s):
    output = []
    pending = ""
    for word in fold(s).split():
        if word == "و":
            pending += word
        else:
            output.append(pending + word)
            pending = ""
    if pending:
        output.append(pending)
    return " ".join(output)


def chars(s):
    return fold(s).replace(" ", "")


def grade(row):
    a = row["reading"]
    res = {
        "witness": row["witness"],
        "score": "",
        "status": "",
        "positions": "",
        **{str(i + 1): "" for i in range(3)},
    }
    if row["left"] != "yes" or row["right"] == "no":
        res["status"] = "different-anchor"
        return res
    if a == "?":
        res["status"] = "unresolved"
        return res
    s = join_waw(a)
    if not s:
        res["status"] = "absent"
        res["score"] = "0"
        for i in range(3):
            res[str(i + 1)] = "0"
        return res
    b = s.split()
    if len(b) != 10:
        raise ValueError("an unequal length reading needs manual alignment")
    positions = "".join(
        "+" if w == z else "-" for w, z in zip(b, CANDIDATE.split(), strict=True)
    )
    res.update(
        score=str(positions.count("+")),
        positions=positions,
        status="conditional"
        if row["right"] != "yes"
        else "full"
        if s == CANDIDATE
        else "partial",
    )
    for i, (u, v) in enumerate([(0, 2), (2, 5), (5, 10)]):
        res[str(i + 1)] = str(int(" ".join(b[u:v]) == PARTS[i]))
    return res


def run(base, out):
    scores = [grade(r) for r in c.read(HERE / "readings.csv")]
    c.write(out / "agreements.csv", scores)
    counts = Counter()
    hits, config = [], {}
    for prefix in ["BB", "BH"]:
        for k, _, raw in c.inv.records(base, prefix):
            counts[prefix] += 1
            for i, p in enumerate(c.inv.paragraphs(raw), 1):
                line = chars(p)
                if not line:
                    continue
                if (k == "BB00005" and i in (1539, 1540)) or (
                    k == "BB00108" and i in (22, 23, 40)
                ):
                    config[k, i] = line
                for phrase in PHRASES_ASC:
                    if phrase in line:
                        hits.append(
                            dict(
                                phrase=PHRASES_ASC[phrase],
                                record=k,
                                paragraph=i,
                                occurrences=line.count(phrase),
                            )
                        )
    for phase in (23, 22, 40):
        assert (
            chars(
                {23: "كلهم حق في ظهورهم", 22: "ما يحب الله الاختلاف", 40: CANDIDATE}[
                    phase
                ]
            )
            in config["BB00108", phase]
        )
    a = config["BB00108", 40]
    b = config["BB00005", 1540]
    assert a.startswith(chars(L + CANDIDATE + R))
    assert config["BB00108", 22].endswith(L)
    assert L + R in b
    assert chars("كلهم حق في ظهورهم") in config["BB00005", 1539]
    c.write(out / "hits.csv", hits)
    save(
        out / "counts.json",
        {
            "documents": dict(counts),
            "documents_with_match": {
                phrase: {
                    p: len(
                        {
                            r["record"]
                            for r in hits
                            if r["phrase"] == phrase and r["record"].startswith(p)
                        }
                    )
                    for p in counts
                }
                for phrase in PHRASES
            },
        },
    )
    return hits, scores


PHRASES_ASC = {chars(x): x for x in PHRASES}
if __name__ == "__main__":
    run(Path(sys.argv[1]), HERE)
