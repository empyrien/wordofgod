"""Collate the short Arabic pieces that Bahá'u'lláh gives in fixed wording and that were not found in the Báb's texts. Written after the result was known.

Usage: python3 fragments.py COLLECTION [OTHER_TYPED_TEXT ...]
Writes fragments.csv, one row for each place in his texts, and fragments.json with the best place in the Báb's texts.
"""
import csv
import json
import re
import sys
from pathlib import Path

import after  # repairs the Persian letters
import extract
import match

# name: the wording in one of his texts, and a few words that every copy must have
PIECES = {
    "until nine": ("من اوّل ذلک الأمر الی قبل ان یکمل تسعة کینونات الخلق لم تظهر و انّ کلّ ما قد رأیت من النّطفة الی ما کسوناه لحماً ثمّ اصبر حتّی تشهد خلق الآخر قل فتبارک اللّه احسن الخالقین", "كينونات الخلق لم"),
    "none higher": ("حلّ لمن یظهره اللّه ان یردّ من لم یکن فوق الأرض اعلی منه اذ ذلک خلق فی قبضته و کلّ له قانتون", "يرد من لم يكن فوق"),
    "a tiding": ("قل هو نبأ لم یحط بعلمه احد الّا اللّه ولکن انتم یومئذ لا تعلمون", "هو نبا لم يح"),
    "suns of the mirrors": ("قل ان یا شموس المرایا انتم الی شمس الحقیقة تنظرون و انّ قیامکم بها لو انتم تتبصّرون کلّکم کحیتان بالمآء فی البحر تتحرّکون و تحتجبون عن المآء و تسألون عمّا انتم به قائمون", "كلكم كحيتان"),
    "mirror of generosity": ("لأشکونّ الیک ان یا مرآت جودی عن کلّ المرایا کلّ بألوانهم الیّ لینظرون", "مرات جودي|مراه جودي"),
    "the year nine": ("فی سنة التّسع انتم بلقآء اللّه ترزقون", "بلقاء الله ترزقون"),
    "one verse": ("انّه لو یأتی بآیة لا تنکروه", "ياتي بايه لا تنكروه"),
    "affirmation and nine": ("و اشهد انّ فرق القائم و القيّوم عدد تسعة ذلك ما تكملن الكينونيات فى مقاعدهنّ ذلك فرق بين كلّ اعظم و عظيم", "تكملن الكينوني"),
    "control: the promise": ("هذا ما قد وعدناک قبل حین الّذى اجبناک اصبر حتّی یقضی عن البیان تسعة فاذاً قل فتبارک اللّه احسن المبدعین", "وعدناك (?:من )?قبل"),
    "control: the jewel": ("و قد کتبت جوهرة فی ذکره و هو انّه لا یستشار باشارتی و لا بما ذکر فی البیان", "كتبت جوهره في ذكره"),
}


def main():
    folder = Path(sys.argv[1])
    streams = extract.bab_streams(folder)
    bab = match.Source((p, s[1]) for p, s in streams.items())
    typed = match.Source((Path(p).stem, extract.keyed(extract.stream(Path(p).read_bytes())[1])) for p in sys.argv[2:])
    texts = {pin: extract.stream(raw) for pin, _, raw in extract.inventory.records(folder, "BH")}
    rows, best = [], {}
    for name, (wording, sure) in PIECES.items():
        q = extract.keyed(extract.stream(wording.encode())[1])
        score, pos = bab.best(q)
        pin, i = next(w for w in bab.where[pos:pos + 120] if w)
        other = typed.best(q) if sys.argv[2:] else (0, 0)
        places = []
        for p, (pieces, words, at, par) in texts.items():
            body = " ".join(words)
            for m in re.finditer(rf"(?<![ء-ي]){sure}" if sure[0] != "ي" else sure, body):
                k = body.count(" ", 0, m.start())
                lo = max(0, k - len(q))
                keys = extract.keyed(words[lo:k + len(q) + 4])
                near = [j for j, w in enumerate(keys) if w in q and (w not in ("ان", "كل", "من"))]
                # the stretch of this copy that belongs to the piece: grow from the sure words while three of the next four words are in the piece
                a = b = k - lo
                while a > 0 and sum(x in q for x in keys[max(0, a - 3):a]) >= min(2, a):
                    a -= 1
                while b < len(keys) and sum(x in q for x in keys[b:b + 3]) >= 2:
                    b += 1
                a, b = lo + a, min(lo + b + 1, len(at) - 1)
                rows.append(dict(piece=name, pin=p, paragraph=par[k], text=" ".join(pieces[at[a]:at[b] + 1]).replace("¶", "").strip()))
                places.append(p)
        best[name] = dict(words=len(q), texts=len(set(places)), bab_score=round(score, 2), bab_nearest=f"{pin} ¶{streams[pin][3][i]}", other_typed_score=round(other[0], 2))
    with open(match.HERE / "fragments.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (match.HERE / "fragments.json").write_text(json.dumps(best, indent=1, ensure_ascii=False) + "\n")
    for k, v in best.items():
        print(k, v)
        for r in rows:
            if r["piece"] == k:
                print("   ", r["pin"], r["paragraph"], r["text"][:260])


if __name__ == "__main__":
    main()
