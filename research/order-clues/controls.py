"""Wider spellings of fruit, numerical alternatives, and explicit glosses.
Output only locations, short counts and token positions, never the context.
"""

from collections import Counter, defaultdict
from pathlib import Path
import json, re, sys
from stage import read, normalize, paragraphs
from inventory import catalog, records
from signals import forms, LITERAL_FRUIT, TRI, SQR, BEGIN, END
from gloss import THREE
from promote import HUNDS, TENS, MATH, PROMOTION, NAME

FAMILY = re.compile("ثمر")
THA = re.compile(r"(?<!\w)(?:[وف]?[لبك]?(?:ال)?ث(?:اء|اي|ا)|ث)(?!\w)")
TITLE = re.compile(r"(?<!\w)(?:من|عن) (?:عند |لدي )?(?:ال)?ث(?:اء|اي|ا)(?!\w)")
POSITION = re.compile(
    r"(?<!\w)(?:[وفبل]?(?:ال)?(?:احرف|حرف|حروف|حروفات)ا? (?:ال)?(?:سبع[هة]?|هفت)|[وفبل]?(?:ال)?(?:سبع[هة]?|هفت) (?:ال)?(?:حروف|حرف|احرف)ا?)(?!\w)"
)
EXPLICIT = re.compile(r"(?<!\w)[وفبل]?(?:ال)?(?:اوسط|وسط|ميان|مركز|ميانه|وسطاني)\w*")
PERSON = re.compile(
    r"حسين ?علي|علي ?محمد|علي محمد|علي قبل|حسين قبل|قبل علي|بهاء ?الله|بهاءالله|اسم (?:ال)?اعظم|الاسم الاعظم|الحسين|مقام الولاي|النبوه|النبوة"
)
HIN = re.compile(r"(?<!\w)[وفبل]?(?:ال)?حين\b")
HIN_NAME = re.compile(
    r"حسين ?علي|حسين قبل علي|علي بعد حسين|حروف (?:ال)?حين|اسم (?:ال)?حين|لفظ (?:ال)?حين|حرف (?:ال)?حين|اسم حين|كلم[ةه] حين"
)
GLOSS = re.compile(r"[حا]رف|حروف|كلم[ةهت]|اسم|مراد|مدلول|اشار|عبارة|لفظ|رمز|معني|مقصود|عبارت")
SECRETS = re.compile(
    r"(?:كلم|اسم|حروف|ظهور|الفات|ثلاث|ثلث|سه|ايقغ|محتجب|مستور|محجوب|اعداد|مراتب|جمع|طرح|قسم)"
)
NUM3 = r"(?:ال)?(?:ثلا?ث[ةها]?|ثلا?ثي[هة]?|ثلا?ث[اي]|سه)"
NUM4 = r"(?:ال)?(?:اربعه?|اربع[ةا]|رباع|رباع[يی]ه?|چهار)"
PAIR = re.compile(
    r"(?<!\w)[وفبل]?(?:"
    + NUM3
    + r" (?:قبل|بعد|پيش از|پس از) "
    + NUM4
    + r"|"
    + NUM4
    + r" (?:قبل|بعد|پيش از|پس از) "
    + NUM3
    + r")\b"
)


def survey(cache, epistles, proof):
    sp = forms()
    th = {s for s, v in sp.items() if "ث" in v}
    places = defaultdict(lambda: defaultdict(list))
    whole = defaultdict(lambda: defaultdict(set))
    counts = defaultdict(Counter)
    messages = {
        k: dict(title=v, letter=[], sender=[], fruit=[], pair=[])
        for k, v in sorted(epistles.items(), key=lambda t: t[1])
    }
    for k, i, t in read(cache):
        a = k[:2]

        def found(label, m):
            if not m:
                return
            pos = m.start() if hasattr(m, "start") else 0
            places[a][label].append([k, i, 1 + t.count(" ", 0, pos)])
            if proof:
                print(label, k, i, t[max(0, pos - 57) : pos + 94], file=proof)

        if "ث" in t:
            words = t.split()
            narrow = bool(th.intersection(words))
            wide = THA.search(t)
            fruit = LITERAL_FRUIT.search(t)
            family = FAMILY.search(t)
            sender = TITLE.search(t)
            for l, ok in [
                ("tha", narrow),
                ("wider_tha", wide),
                ("fruit", fruit),
                ("stem", family),
                ("signature", sender),
            ]:
                if ok:
                    whole[a][l].add(k)
                    counts[a][l] += 1
            if narrow and family:
                found("tha_stem", family)
            if narrow and fruit:
                found("tha_literal", fruit)
            if wide and family:
                found("wider_tha_stem", family)
            if wide and TRI.search(t) and SQR.search(t):
                found("wider_tha_figures", wide)
            if (
                family
                and GLOSS.search(t)
                and re.search(r"(?:اسم|حرف|كلم[ةه]|لفظ|مراد|معني) (?:ال)?ثمر", t)
            ):
                found("named_fruit", family)
            found("sender", sender)
            if k in messages:
                if narrow:
                    messages[k]["letter"].append(i)
                if sender:
                    messages[k]["sender"].append(i)
                if family:
                    messages[k]["fruit"].append(i)
        if "قبل" in t or "بعد" in t or "پيش از" in t or "پس از" in t:
            m = PAIR.search(t)
            if m:
                found("numeric_pair", m)
                if k in messages:
                    messages[k]["pair"].append(i)
        if "سبع" in t or "هفت" in t:
            m = POSITION.search(t)
            if m:
                counts[a]["seven"] += 1
                if PERSON.search(t):
                    found("seven_names", m)
                if a == "AB":
                    found("seven_commentary", m)
        if "حين" in t and HIN_NAME.search(t) and HIN.search(t):
            found("time_named", HIN.search(t))
        if "د" in t or "ن" in t:
            found("three_spelled", THREE.search(t))
        if (
            ("هو" in t or "ظاهر" in t)
            and "ظهور" in t
            and (
                "ظاء" in t
                or "احد عشر" in t
                or "احدي عشر" in t
                or "يازده" in t
                or "الفات" in t
                or "ايقغ" in t
            )
            and SECRETS.search(t.replace("ظهور", ""))
        ):
            found("appearance", re.search(r"ظاء|احدي? عشر|يازده|الفات|ايقغ", t))
        if (
            ("وسط" in t or "ميان" in t or "مركز" in t)
            and GLOSS.search(t)
            and BEGIN.search(t)
            and END.search(t)
        ):
            marker = EXPLICIT.search(t)
            if marker:
                found("center", marker)
    return {
        a: dict(
            counts=counts[a],
            works={p: len(z) for p, z in d.items()},
            same_work={
                l + "_" + r: sorted(d[l] & d[r])
                for l in ["tha", "wider_tha", "signature"]
                for r in ["fruit", "stem"]
            },
            hits=places[a],
        )
        for a, d in whole.items()
    }, messages


def numerals(folder, proof):
    # Supplement the PI normalization that discards digits. This records
    # numerals as sequences, never repairs possible number-direction errors.
    found = defaultdict(list)
    for k, _, raw in records(folder):
        for i, r in enumerate(paragraphs(raw), 1):
            if not re.search(r"\d", r):
                continue
            u = normalize(r)
            ds = [int(z) for z in re.findall(r"\d+", r) if len(z) <= 8]

            def save(label):
                found[label].append([k, i, ds[:24]])
                if proof:
                    print(label, k, i, ds[:24], u[:94], file=proof)

            if 68 in ds and (HIN.search(u) or HIN_NAME.search(u) or PERSON.search(u)):
                save("68")
            if (1111 in ds or 121 in ds) and "ظهور" in u:
                save("appearance_numeral")
            if (NAME.search(u) or PROMOTION.search(u)) and (
                ({10, 11, 92, 100, 110, 118} & set(ds))
                and (
                    HUNDS.search(u)
                    or TENS.search(u)
                    or MATH.search(u)
                    or len(set(ds) & {10, 11, 92, 100, 110, 118}) > 1
                )
            ):
                save("promotion_numeral")
    return found


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    proof = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
    epistles = {
        k: v["Title"]
        for k, v in catalog(folder).items()
        if k.startswith("BB") and v["Title"].startswith("Kitab al-Vahid ")
    }
    primary, ep = survey(sys.argv[2], epistles, proof)
    comment, _ = survey(sys.argv[3], {}, proof)
    result = {**primary, **comment, "letters": ep, "digits": numerals(folder, proof)}
    for a in [*primary, *comment]:
        print(a, result[a]["counts"], {k: len(v) for k, v in result[a]["hits"].items()})
    print(len(ep), {k: len(v) for k, v in result["digits"].items()})
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf8"
    )
