"""Check two printed letter catalogues, their explanations and the 22-letter control.
Use normalized paragraphs from the pinned editions. Preserve transcription disagreements.
"""

from collections import Counter, defaultdict
from itertools import chain, zip_longest
from pathlib import Path
import json
import re
import sys

from names import dump, write, HERE
from rectangle import LINE, ABC, AXIS, abjad, order_info, string, step, take, serial, witness
from sources import inv
from school import canonical, document, source


def norm(s):
    return inv.normalize(s).replace(" ", "")


def value(s):
    return sum(abjad(ABC.index(c)) for c in s)


def part(s, left, right=None):
    return s.split(left, 1)[1].split(right, 1)[0] if right else s.split(left, 1)[1]


def texts(path, key):
    meta = json.loads((HERE.parent / "points-and-direction/school-sources.json").read_bytes())[key]
    file = meta["url"].rsplit("/", 1)[1]
    _, x = source(path, file)
    assert (
        canonical(x.w) == meta["text"]
        and canonical([x.loc(i) for i in range(len(x.w))]) == meta["positions"]
    )
    return [""] + list(document(Path(path) / file))


def counterpart(s):
    assert sorted(s) == sorted(ABC)
    return {t: s[(i + 14) % 28] for i, t in enumerate(s)}


def changes(x, y):
    return [(j, c, t) for j, (c, t) in enumerate(zip_longest(x, y, fillvalue=""), 1) if c != t]


def layouts(path):
    first = witness(path)
    raw = texts(path, "SK070")
    ex = {}
    printed = {}
    for n in range(47, 54):
        letters = norm(part(raw[n], ":"))
        printed[f"SK070.{n}"] = letters
    for p in (47, 48):
        assert printed[f"SK070.{p}"][28:] == "لا"
    expl = inv.normalize(raw[61]).split()
    for i, n, skip in [(672, 8, 7), (710, 4, 4), (730, 10, 9), (766, 7, 2), (785, 27, 14)]:
        s = "".join(expl[i - 1 : i + n - 1])
        assert s == string(step(skip))[: len(s)]
        ex[skip] = dict(position=i, letters=s, length=len(s))
    assert ex[14]["length"] == 28
    for j, line in enumerate(first, 1):
        printed[f"SA064.{j}"] = line
    printed["SK070.61"] = ex[14]["letters"]
    # Test the stated order 51 with three groups rotated after the first.
    predicted = {
        "SK070.47": first[-1] + "لا",
        "SK070.48": ABC + "لا",
        "SK070.49": string(step(7)),
        "SK070.50": string(step(4)),
        "SK070.51": string(chain.from_iterable(LINE[i::4] for i in (0, 2, 3, 1))),
        "SK070.52": string(step(9)),
        "SK070.53": string(step(2)),
        "SK070.61": string(step(14)),
        **{f"SA064.{j}": string(step(k)) for j, k in [(1, 9), (2, 1), (3, 4), (4, 7)]},
    }
    assert all(predicted[f"SK070.{p}"] == printed[f"SK070.{p}"] for p in [49, 50, 52])
    assert changes(predicted["SK070.53"], printed["SK070.53"]) == [(27, "ض", "ص")]
    q = {}
    pairs = defaultdict(list)
    for k, line in printed.items():
        goal = predicted.get(k, "")
        goal28 = goal[:28]
        observed = line[:28]
        q[k] = row = dict(
            letters=line,
            proposed=goal,
            missing="".join(c for c in ABC if c not in observed),
            repeated="".join(c for c in ABC if observed.count(c) > 1),
            differences=changes(goal, line) if goal else None,
            matches_after_four=sum(x == y for x, y in zip(observed[4:], goal28[4:])) if goal else None,
        )
        # Restrict to the actual first 28 characters, and mark the appended ligature separately.
        row["extra"] = line[28:]
        for version, v in [(k, observed), (k + "*", goal28 if goal != line else "")]:
            if sorted(v) != sorted(ABC):
                continue
            opp = counterpart(v)
            assert counterpart(v[::-1]) == opp
            assert all(opp[opp[c]] == c and c != opp[c] for c in ABC)
            index = "".join(opp[t] for t in ABC)
            pairs[index].append(version)
    write(
        "other-orders.csv",
        "item observed extra proposed differences_from_proposed missing repeated",
        [
            (
                k,
                r["letters"],
                r["extra"],
                r["proposed"],
                " ".join(f"{p}-{u}-{v}" for p, u, v in r["differences"] or []),
                r["missing"],
                r["repeated"],
            )
            for k, r in q.items()
        ],
    )
    write(
        "counterparts.csv",
        "orders heads partners pairs",
        [
            (
                " ".join(tags),
                ABC,
                s,
                " ".join(a + b for a, b in zip(ABC, s) if ABC.index(a) < ABC.index(b)),
            )
            for s, tags in pairs.items()
        ],
    )
    return dict(catalogue=q, explanations=ex, counterpart_systems=pairs)


def turns():
    rows = []
    reverse = LINE[::-1]
    ends = (27, *LINE[1:-1], 0)
    inner = (0, *LINE[1:-1][::-1], 27)
    assert take(inner, ends) == reverse
    seen = defaultdict(set)
    powers = set()
    for k in (1, 2, 4, 7, 14, 28):
        reading = step(k)
        assert take(reading, step(28 // k)) == LINE
        x = LINE
        p = order_info(reading)["period"]
        for t in range(p + 1):
            if k in (2, 14):
                if t == 9:
                    assert x == inner
                assert p == 18
            if k == 2 and t == 2:
                assert x == step(4)
            if k == 14 and t == 2:
                assert x == step(7)
            assert take(reverse, x) == take(x, reverse)
            for sign, order in [("normal", x), ("opposite", x[::-1])]:
                sig = "".join(str(AXIS.index(j) + 1) for j in take(order, AXIS))
                n = sum(i == j for i, j in enumerate(order))
                powers.add(order)
                seen[sig].add(order)
                rows.append(
                    (
                        k,
                        t,
                        sign,
                        serial(order),
                        string(order),
                        n,
                        sig,
                        string(take(order, AXIS)),
                        int(order == ends),
                        int(order == reverse),
                        int(order == inner),
                    )
                )
            x = take(x, reading)
    assert len(powers) == 36
    assert {k: len(v) for k, v in seen.items()} == {k: 9 for k in ("1234", "1324", "4321", "4231")}
    write(
        "two-rows.csv",
        "step times orientation source_positions reading fixed_n axis axis_letters endpoints_only full_reverse interior_only",
        rows,
    )
    return dict(
        total=len(powers),
        signatures={k: len(v) for k, v in seen.items()},
        orders={str(k): order_info(step(k)) for k in (2, 4, 7, 14)},
    )


def take_ends(s, first=False):
    seq = []
    for k in range(len(s) // 2):
        z = [k, len(s) - 1 - k]
        seq.extend(z if first else z[::-1])
    if len(s) % 2:
        seq.append(len(s) // 2)
    return "".join(s[i] for i in seq)


def earlier(p):
    # Numbers stated in SK012 16. Recalculate each on the author's displayed spellings.
    rec = tuple(int(a) for a in re.findall(r"[0-9]+", p[16]))
    assert rec == (112, 22, 13, 4, 24)
    spoken = norm(p[21].split("وعدد")[0])
    names = norm(part(p[21], ": ا ث", "واستنطاقه"))
    nwords = "اث" + names
    dotted = norm(part(p[25], ":", "والمراتب"))
    qtd = {c: v for v, g in [(1, "بجخذزضظغفن"), (2, "تقية"), (3, "ثش")] for c in g}
    counts = [qtd.get(t, 0) for t in dotted]
    ranks = [len(str(value(s))) for s in ("ولي", "الله")]
    assert ranks == [2, 2]
    recomputed = (
        value("وليالله"),
        len(spoken),
        len(nwords),
        value("وليالله") % 12,
        sum(v > 0 for v in counts) + max(ranks),
    )
    assert rec == recomputed
    heads = ["بيق", "بك", "جي", "د", "دك"]
    assert [value(s) for s in heads] == list(rec)
    names = dict(zip("بيقكجمدالوه", "با يا قاف كاف جيم ميم دال الف لام واو ها".split(), strict=True))
    prep = "".join(names[t] for t in "".join(heads[:-1])) + heads[-1]
    written = norm(part(p[61], ":", "ولم يأت"))
    assert prep == written
    own = "".join(names[c] for c in "وليالله")
    with_alif = "".join(names[c] for c in "ولياللاه")
    as_reported = norm(part(p[46], ": ب ا", "ونظاير"))
    earlier_prep = "با" + as_reported
    earlier_opposite = norm(p[46].split(":")[-1])
    return prep, dict(
        amounts=rec,
        forms=heads,
        phrase="وليالله",
        expanded=spoken,
        standard_expansion=own,
        with_extra_alif=with_alif,
        expansion_diff=changes(with_alif, spoken),
        number_words=nwords,
        all_number_words=dotted,
        individual_marks=sum(counts),
        marked_letters=sum(m > 0 for m in counts),
        places=ranks,
        in_question=earlier_prep,
        corrected=prep,
        question_partners=earlier_opposite,
    )


def eleven(folder, systems):
    p = texts(folder, "SK012")
    prep, enter = earlier(p)
    opp = counterpart(ABC)
    given = "".join(opp[c] for c in prep)
    raw = [norm(part(line, ":")) for line in p[65:76]]
    assert all(len(g) == 4 for g in raw) and len(raw) == 11
    assert given == "".join(line[0::2] for line in raw)
    reported = norm(p[112])
    printed = "".join(line[1::2] for line in raw)
    assert len(reported) == len(printed) == 22
    assert changes(printed, reported) == [(5, "ح", "خ"), (11, "ح", "خ"), (17, "ف", "و")]
    commentary = (
        # each paragraph explains one of the two contacts within a group.
        # ¶90 reads only the second at the head. ¶96 gives both retrospectively.
        (87, "ع", "ع"),
        (88, "س", "ح"),
        (90, "خ", "س"),
        (91, "س", "س"),
        (92, "ه", "خ"),
        (93, "س", "س"),
        (94, "ج", "ظ"),
        (95, "ع", "ظ"),
        (96, "س", "خ"),
        (97, "ذ", "ب"),
        (98, "س", "خ"),
        (99, "ج", "ض"),
        (100, "ف", "غ"),
        (101, "خ", "غ"),
        (102, "ظ", "ر"),
        (103, "خ", "ض"),
        (104, "س", "و"),
        (105, "ص", "ظ"),
        (106, "س", "ع"),
        (107, "ض", "و"),
        (108, "ص", "ر"),
        (109, "ذ", "س"),
    )
    names = dict(
        zip(
            "عسحخهجظذبضفغر",
            "العين السين الحاء الخاء الهاء الجيم الظاء الذال الباء الضاد الفاء الغين الراء".split(),
            strict=True,
        )
    )
    names.update({"و": "الواو", "ص": "الصاد"})
    trace = []
    coords = {}
    for n in range(1, 5):
        # In the sequence part / page / line / house. The prose gives them in reverse.
        address = {1: (16, 16, 15, 8), 2: (24, 15, 15, 15), 3: (5, 8, 15, 15), 4: (3, 27, 16, 27)}[n]
        coords[n] = dict(
            paragraph=113 + n, address=address, letters="".join(ABC[j - 1] for j in address)
        )
        assert coords[n]["letters"] == raw[n - 1]
    values = defaultdict(set)
    for j, (pr, lead, r) in enumerate(commentary):
        assert given[j] == lead and reported[j] == r
        source = p[pr]
        assert names[lead] in source and (names[r] in source or ("ل" + names[r][1:]) in source)
        if pr == 90:
            assert "طلب الخاء السين" in p[96]
        i = j // 2
        values[lead].add(r)
        trace.append(
            (
                i + 1,
                (j % 2) * 2 + 2,
                65 + i,
                raw[i],
                prep[j],
                lead,
                printed[j],
                r,
                pr,
                int(r == printed[j]),
                int(pr in (92, 98, 104)),
                opp[r],
                2 * (j + 1) if j < 11 else 2 * (21 - j) + 1,
            )
        )
    write(
        "eleven.csv",
        "house position paragraph written input partner printed_selected prose_selected discussion agrees forecast result_partner final_position",
        trace,
    )
    answer = norm(part(p[120], "العبارة"))
    unmarked = answer.replace("ؤ", "و")
    opp_row = "".join(opp[c] for c in reported)
    inq = norm(part(p[120], "هذه :", "ولما"))
    cited = norm(part(p[121], "المستحصلة :", "كانت"))
    correction = norm(part(p[121], "نظايرها :", "فاذا"))
    printed_out = norm(part(p[121], "هكذا :", "فظهر"))
    out = take_ends(opp_row)
    assert changes(inq, opp_row) == [(9, "ب", "ي")]
    assert correction == opp_row and out == unmarked
    quoted_six = norm(p[122].split(":")[-1])
    assert Counter(quoted_six.replace("ؤ", "و")) == Counter(out)
    six = norm(part(p[123], "هكذا :", "وهو تمام"))
    tests = []
    for basis, s in (("112", reported), ("65-75", printed), ("121", cited)):
        for key, tags in systems.items():
            mate = dict(zip(ABC, key))
            stage = "".join(mate[c] for c in s)
            for label, op in (
                ("in_order", lambda z: z),
                ("reverse", lambda z: z[::-1]),
                ("last_first", take_ends),
                ("first_last", lambda z: take_ends(z, True)),
            ):
                output = op(stage)
                tests.append(
                    (
                        basis,
                        " ".join(tags),
                        label,
                        stage,
                        output,
                        len(changes(unmarked, output)),
                        int(output == answer),
                        int(output == unmarked),
                    )
                )
    write(
        "title.csv",
        "source basis reading partners output differences_under_waw exact exact_with_waw",
        tests,
    )
    assert sum(row[-1] for row in tests) == 1
    assert sum(row[-2] for row in tests) == 0
    return dict(
        enter=enter,
        displayed=raw,
        question_versus_explained=changes(printed, reported),
        chosen=reported,
        house_coordinates=coords,
        paired=given,
        companions={k: sorted(v) for k, v in values.items()},
        derived_partners=opp_row,
        earlier_partners=inq,
        corrected_partners=correction,
        restated_input=cited,
        result=out,
        printed_sequence=printed_out,
        stated=answer,
        restoration=changes(out, answer),
        quoted_six=quoted_six,
        six=six,
        same_letters=set(six) == set(out),
        same_multiplicities=Counter(six) == Counter(out),
        options=len(tests),
        with_waw=sum(t[-1] for t in tests),
        literal=sum(t[-2] for t in tests),
    )


def zayd(folder):
    p = texts(folder, "SA064")
    raw = p[118]
    initial = norm(part(raw, "فخلاصة الجميع", "فترفعها"))
    # Count dotted and unmarked letters, units and tens, total length, abjad in ascending places
    label = "زيد"
    words = norm(part(raw, "فاذا اسقطت المكرر كان", "فكسرها"))
    written = "".join(
        ABC[j - 1]
        for j in (
            sum(c in "بجخذزضظغفنثشتقي" for c in label),
            sum(c not in "بجخذزضظغفنثشتقي" for c in label),
            sum(abjad(ABC.index(c)) < 10 for c in label),
            sum(10 <= abjad(ABC.index(c)) < 100 for c in label),
            len(label),
            value(label) % 10,
            9 + value(label) // 10,
        )
    )
    assert initial == written == "باباجاك"
    raised = norm(part(raw, "اك «" if "اك «" in raw else "ك «", "»"))
    planned = "".join(ABC[ABC.index(c) + 9] for c in initial)
    assert planned == raised
    gathered = norm(part(raw, "حروف عدد البينات هكذا", "فاذا اسقطت المكرر"))
    raw_unique = "".join(dict.fromkeys(gathered))
    return dict(
        name=label,
        value=value(label),
        initial=initial,
        higher=raised,
        joined=gathered,
        first_occurrences=raw_unique,
        printed_after_removing_repeats=words,
        same_first_occurrences=raw_unique == words,
        alternating_on_printed=take_ends(words),
    )


def main(folder):
    results = layouts(folder)
    results["turns"] = turns()
    results["control"] = eleven(folder, results["counterpart_systems"])
    results["zayd"] = zayd(folder)
    dump("tables.json", results)


if __name__ == "__main__":
    main(sys.argv[1])
