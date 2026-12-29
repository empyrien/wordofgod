"""Build blinded cards before looking for a numerical fit. The entire
number neighbourhood is examined, with the high-priority subset marked.
python3 -B witness_cards.py RAW COLLECTION OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from numeral_advice import alphabet, records, write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "partial-inventory"))
import inventory as inv

BASE = re.compile(r"[وف]?(?:[بكل]?(?:ال)?|لل)عدد")
OBJ = re.compile(r"[وف]?(?:[بكل]?(?:ال)?|لل)عدد(?:ه|ها|هما|هم|كم|نا|ش|شان)")
TERM = re.compile(r"[وفبكل]?(?:ال)?(?:شاهد|مشهود)")
MID = {
    "اسم",
    "كلمه",
    "كلمة",
    "الاسم",
    "الكلمه",
    "الكلمة",
    "لفظ",
    "اللفظ",
    "ان",
    "اين",
    "اينكه",
    "هان",
    "هذا",
    "هذه",
    "نام",
    "حرف",
    "الحرف",
    "اسماء",
    "ذكر",
    "لِاسم",
}
WIT = "شاهد مشهود الشاهد المشهود ذكرالشاهد".split()
NUMS = set(
    (
        "صفر واحد واحده واحدا احد احدي اثنا اثني اثنان اثنين اثنتان اثنتين اثنتا اثنتي اثن عشر اثنعشر اثنيعشر ثلاث ثلث اربع اربعه خمس ست سبع ثمان ثمني ثمانيه تسع عشر عشره عشرين عشرون احدعشر عشرات الف الاف الوف مليون مائه مئه ماءه مائة مئة مائه مائه مأتان مئتان مائتان مئتين مائتين ثلثين ثلاثين ثلاثون اربعون اربعين خمسين خمسون ستون ستين سبعون سبعين ثمانون ثمانين تسعون تسعين يك يكي يک دو سه چهار جهار پنج شش هفت هشت نه ده يازده دوازده سيزده چهارده پانزده شانزده هفده هجده نوزده نوزد بيست سي چهل پنجاه شصت هفتاد هشتاد نود صد دويست سيصد چهارصد پانصد هزار الفين ماتين ميتين تسعه ثلثه ثلاثه مءه مليان"
    ).split()
)


def numeric(w):
    s = w.removeprefix("و").removeprefix("ال")
    return any(
        q in NUMS
        or q.rstrip("ةها") in NUMS
        or re.fullmatch(r"(?:ثلاث|ثلث|اربع|خمس|ست|سبع|ثمان|تسع)(?:[هة]?عشر[هة]?|ما[ئء]?[ةه])", q)
        for q in (w, s)
    )


def h(x):
    return sha256(x.encode()).hexdigest()


def definite(w):
    return w.startswith("ال") and len(w) > 3


def run(r, col, o, d):
    o.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    _, v = alphabet(r)
    pins = {}
    num = {i for i, w in enumerate(v) if "عدد" in w}
    for p, f, l, b, w in records(r, ("BB", "BH")):
        x = [v[t] for t in w]
        s = "".join(x)
        if "عدد" not in s:
            continue
        indices = {i for i, t in enumerate(w) if t in num}
        ends = []
        k = 0
        for a in x:
            k += len(a)
            ends.append(k)
        for z in re.finditer("عدد", s):
            if (i := bisect_right(ends, z.start())) != bisect_right(ends, z.end() - 1):
                indices.add(i)
        if indices:
            pins[p] = (f, l, b, x, indices)
    found = []
    groups = Counter()
    for p, meta, raw in inv.records(col):
        if p not in pins:
            continue
        f, l, b, x, indices = pins.pop(p)
        paragraphs = inv.paragraphs(raw)
        assert len(b) == len(paragraphs)
        dig = defaultdict(list)
        tokens = []
        for a, para in enumerate(paragraphs):
            for segment in re.split(r"(\d+)", para):
                if segment.isdigit():
                    dig[len(tokens)].append(segment)
                else:
                    tokens.extend(inv.normalize(segment).split())
            assert len(tokens) == b[a], (p, a)
        assert tokens == x
        for i in sorted(indices):
            z = x[i]
            para = bisect_right(b, i)
            a = max(i - 40, b[para - 2] if para >= 2 else 0)
            j = min(i + 41, b[min(len(b) - 1, para + 1)])
            before = x[max(a, i - 9) : i]
            after = x[i + 1 : min(j, i + 6)]
            tags = set()
            if BASE.fullmatch(z):
                tags.add("number")
            if OBJ.fullmatch(z):
                tags.add("pronoun")
            if "عددال" in "".join(x[i : i + 5]):
                tags.add("joined")
            if "number" in tags or "pronoun" in tags:
                if after:
                    tags.add("article" if definite(after[0]) else "other-front")
                    if after[0] in MID or any(t in MID for t in after[:2]):
                        tags.add("named")
                    if after[0] == "الواحد":
                        tags.add("known")
                if any(
                    definite(q) or (q.startswith(("وال", "بال", "فال")) and len(q) > 4)
                    for q in before
                ):
                    tags.add("back")
            if any(t in "".join(x[a:j]) for t in WIT):
                tags.add("witness-near")
            if any(TERM.fullmatch(t) for t in x[a:j]):
                tags.add("witness")
            if "عدد" not in z:
                tags.add("split")
            if any(dig.get(t) for t in range(a, j + 1)):
                tags.add("digit")
            if any(numeric(q) for q in x[a:j]):
                tags.add("spelled")
            scope = (
                "primary"
                if tags & {"article", "named", "back", "joined", "pronoun", "witness-near", "split"}
                else ("context" if tags & {"number", "spelled", "digit"} else "audit")
            )
            if "تعدد" in z or "معدد" in z or z.startswith(("اعداد", "الاعداد", "تعدد")):
                tags.add("related")
            # Do not use the values of any word in selecting or showing cards.
            line = []
            for t in range(a, j):
                if t in b and t != a:
                    line.append("¶")
                if t in dig:
                    line.extend(dig[t])
                line.append(("‹" + x[t] + "›") if i == t else x[t])
            if j == len(x):
                line.extend(dig.get(j, []))
            key = h("witness28 " + p + " " + str(i))
            found.append(
                [
                    key,
                    p,
                    f,
                    l,
                    para + 1,
                    i + 1,
                    scope,
                    " ".join(sorted(tags)),
                    z,
                    " ".join(line),
                    a + 1,
                    j,
                ]
            )
    assert not pins
    table = []
    private = []
    lookup = {}
    for n, (_, p, f, l, k, i, scope, tags, z, s, a, j) in enumerate(sorted(found), 1):
        label = f"W{n:04d}"
        lookup.setdefault(s, label)
        table.append([label, p, f, l, k, i, scope, tags, lookup[s], a, j, h(s)])
        private.append([label, p, k, i, z, tags, s])
        groups[p[:2], scope] += 1
    write(
        o,
        "witness-index",
        "code pin family estimated_language paragraph position stage cues first begin end sha256",
        table,
    )
    write(d, "checks", "code pin paragraph position surface cues text", private)
    print(len(table), len(lookup), groups)
    print(Counter(q for r in table for q in r[7].split()))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
