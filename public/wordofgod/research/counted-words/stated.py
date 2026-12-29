"""Figures that the Báb's texts state for a named word, chosen by reading all 66 places. Added afterwards, see addendum.md. Usage: python3 stated.py"""
import csv, json
from figures import HERE, inventory, value

# text, paragraph, figure as typed, word as typed, what else is known about the place
ROWS = [
    ("BB00005", 1436, "108", "حق", "total of a line in a table"),
    ("BB00005", 1437, "662", "المتكبر", "total of the table"),
    ("BB00012", 92, "110", "علي", ""),
    ("BB00032", 25, "102", "البسم", ""),
    ("BB00032", 45, "328", "محمد رسول الله", "does not agree; studied before"),
    ("BB00032", 77, "304", "القدر", "studied before"),
    ("BB00047", 24, "111", "الالف", "the name of the letter"),
    ("BB00047", 27, "210", "البحر", ""),
    ("BB00047", 27, "10 20", "المستغيث", "typed in two pieces; the same paragraph has 2010 in words"),
    ("BB00067", 16, "202", "الرب", ""),
    ("BB00067", 19, "921", "محمد", "does not agree; another typed text has 92, studied before"),
    ("BB00067", 19, "353", "جعفر", "seen in a photograph by an earlier study"),
    ("BB00067", 21, "135", "فاطمة", "seen in a photograph by an earlier study"),
    ("BB00242", 9, "298", "رحمن", ""),
    ("BB00361", 3, "92", "النبيل", ""),
    ("BB00436", 3, "1360", "الرفيع", "does not agree; see readings.md"),
]
NUMBER = {"10 20": 2010}


def main():
    out, tally = [], dict(statements=0, agree=0, with_article=0, fit_without_only=0, fit_with_only=0)
    for pin, k, typed, word, note in ROWS:
        n = NUMBER.get(typed) or int(typed)
        full = sum(value(w) for w in word.split())
        bare = full - 31 if word.startswith("ال") else None
        fits = "as written" if n == full else "without the article" if n == bare else "no"
        out.append([pin, k, typed, word, bare if bare is not None else "", full, fits, note, inventory.link(pin, k)])
        tally["statements"] += 1
        tally["agree"] += fits != "no"
        tally["with_article"] += bare is not None
        tally["fit_without_only"] += fits == "without the article"
        tally["fit_with_only"] += bare is not None and fits == "as written"
    with open(HERE / "stated.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("pin paragraph figure_typed word number_without_article number_as_written fits note link".split())
        w.writerows(out)
    (HERE / "stated.json").write_text(json.dumps(tally, indent=1) + "\n", encoding="utf-8")
    print(tally)


if __name__ == "__main__":
    main()
