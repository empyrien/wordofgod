"""Do any passages explicitly give an opening, an ending, a count or an instruction to double?
Screens on original sources. Locators and context flags only in the published output.
"""

import sys, re
from collections import defaultdict, Counter
from pathlib import Path
from number_words import all_original, raw_digits, either, both, H, TH, FO, SIX, SEV, CO, TY
from stage import normalize
from number_lookup import write


def amounts():
    h1 = either(H, "يكصد", "صد", "يصد")
    h3 = either(TH + H, "سيصد", "سهصد")
    h4 = either(FO + H, "چهارصد")
    h6 = either(SIX + H, "ششصد", "شيشصد")
    h8 = either("ثمان[يي]?[ةاه]?" + H, "هشتصد", "هشصد")
    options = {
        187: both(h1, either(both(SEV, "ثمان[يو]ن"), "هشتاد" + CO + "هفت")),
        374: both(h3, either(both(FO, "سبع[يو]ن"), "هفتاد" + CO + "چهار")),
        450: both(h4, either("خمس[يو]ن", "پنجاه")),
        637: both(h6, either(both(SEV, TY), "سي" + CO + "هفت")),
        824: both(h8, either(both(FO, "عشر[يو]ن"), "بيست" + CO + "چهار")),
    }
    for n, expected in [
        (187, "مائة وسبعة وثمانون"),
        (187, "صد و هشتاد و هفت"),
        (374, "ثلثمائة واربعة وسبعين"),
        (374, "سیصد و هفتاد و چهار"),
        (450, "اربعمائة وخمسون"),
        (450, "چهارصد و پنجاه"),
        (637, "ستمائة وسبعة وثلاثين"),
        (637, "ششصد و سی و هفت"),
        (824, "ثمانمائه واربعه وعشرين"),
        (824, "هشتصد و بیست و چهار"),
    ]:
        assert re.fullmatch(options[n], normalize(expected).replace(" ", "")), n
    return {n: re.compile(u) for n, u in options.items()}


A = r"اوايل|اوائل|اول|بدء|ابتدا|اغاز|فاتح[هة]|فواتح|صدور|صدر|مطلع|مبدا"
B = r"اخير|اواخر|اخر|انتها|خاتم[هة]|خواتم|عجز|واپسين|پايان|منتهي"
L = r"حرف|حروف|احرف"
S = r"كلم|اسما|سطر|اي[هة]|ايات|فقر[هة]|جمل|مصراع|شطر"
N = r"عدد|عد[ةه]|اعداد|رقم|ارقام|حساب|احصي|احصا|ابجد|شماره|نوزده|تسع[هة]? ?عشر|مجموع|حاصل"
D = r"ضاعف|مضاعف|ضعف|مثلي|دو ?برابر|دو ?چندان|دوبار|مرتين|مكرر|تضعيف"
M = r"منتصف|نصف|شطر|نيم|تنصيف|مناصف|وسط"
F = r"بميزانوحساب|حسبناالله|رزقيمعين|نعمالمول[يا]|نعمالنصير|بغيرحساب|ترزقمنتشا"
C = r"حسابالجمل|بعددحروف|عددحروف|ارقامحروف|ابجد|حروفاعداد|حروفعدد|عددهامطابق|عددهايساوي|عدداينكلمات|اعداداينكلمات|عدداينايه|عدداينكلمه|عددايندو|عددالبسمل|عددهذهالاية|عددهذهالايه|عددهذهالكلمات"
TIP = r"حرف(?:ال)?(?:اول|اخر|اخير)|(?:اول|اخر|اخير)(?:ين)?(?:ال)?(?:احرف|حرف|حروف)|اوائل(?:ال)?(?:كلم|احرف|ايات|حروف|اسما|سطور)|اواخر(?:ال)?(?:كلم|احرف|ايات|حروف|اسما|سطور)"
PAT = [re.compile(p) for p in [A, B, L, S, N, D, M]]
EXACT = re.compile(F)
ASSIGN = re.compile(C)
TIP_RE = re.compile(TIP)
GREET = re.compile(r"سلام ?مي ?رسانيم")


def chosen(t):
    if len(t) < 5:
        return []
    compact = t.replace(" ", "")
    # Character positions in a normalized string, including spaces.
    a, b, l, s, n, d, m = [[r.start() for r in pat.finditer(t)] for pat in PAT]
    out = []

    def close(i, v, lim):
        return any(abs(i - j) <= lim for j in v)

    for i in a:
        if close(i, b, 120) and close(i, l, 80):
            out.append(("ends_and_letters", i))
            if close(i, n, 175):
                out.append(("ends_letters_count", i))
            break
    for i in d:
        if close(i, n, 100) and (close(i, a, 150) or close(i, l, 100) or close(i, m, 100)):
            out.append(("double", i))
            break
    for i in m:
        if close(i, n, 90) and close(i, l, 90):
            out.append(("middle", i))
            break

    def add(tag, p):
        match = p.search(compact)
        if match:
            pos = match.start()
            j = 0
            for x, ch in enumerate(t):
                if j == pos:
                    break
                j += int(ch != " ")
            out.append((tag, x))

    add("formula", EXACT)
    add("assignment", ASSIGN)
    add("boundary", TIP_RE)
    if set(tag for tag, i in out) & {"boundary", "assignment"} and n and s:
        for tag, i in out.copy():
            if tag in ("boundary", "assignment") and close(i, n, 120) and close(i, s, 120):
                out.append(("phrase_" + tag, i))
    return out


def screen(folder, proof):
    p = amounts()
    counts = defaultdict(Counter)
    details = defaultdict(list)
    greeting = []
    for k, i, r in all_original(folder):
        a = k[:2]
        t = normalize(r)
        u = t.replace(" ", "")
        tags = chosen(t)
        figures = raw_digits(r) if re.search(r"\d", r) else set()
        for num, m in p.items():
            if num in figures:
                tags.append(("digit_" + str(num), 0))
            z = m.search(u)
            if z:
                tags.append(("words_" + str(num), z.start()))
        for tag, j in tags:
            counts[a][tag] += 1
            if tag != "ends_and_letters":
                details[tag].append([k, i])
            if proof:
                ctx = r if tag.startswith("digit_") else u if tag.startswith("words_") else t
                frag = ctx[max(0, j - 130) : j + 230] if not tag.startswith("digit_") else ctx
                print(tag, k, i, frag.replace("\n", " "), file=proof)
        if a == "BH":
            for z in GREET.finditer(t):
                left = t[: z.start()]
                tag = (
                    "joined"
                    if left and not left.endswith(" ")
                    else "ra"
                    if left.rstrip().endswith("را")
                    else "other"
                )
                greeting.append([k, i, tag])
                if proof:
                    print("greeting", k, i, t[max(0, z.start() - 48) : z.end() + 18], file=proof)
    return dict(counts=counts, locations=details, greetings=greeting)


if __name__ == "__main__":
    stream = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    out = screen(Path(sys.argv[1]), stream)
    if stream:
        stream.close()
    write(out, sys.argv[2])
