"""Generate the two equal-excerpt packets for BH01789 from the frozen study."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import study  # noqa: E402


def pieces(collection):
    texts, names = study.load(collection)
    target = next(t for t in texts if t.pin == "BH01789")
    debug = {t.family for t in texts if t.pin in study.DEBUG}
    opposite = [t for t in texts if t.half != target.half and t.family not in debug]
    lean = study.Counts(opposite, names).lean
    raw = study.paragraphs_of(collection, {target.pin})[target.pin]
    runs = [
        (i, j) for i, j in study.arabic_runs(target.words, lean) if j - i >= study.PIECE
    ]
    held = next(
        row
        for row in study.inclusion.read(HERE.parent / "key/withheld.csv")
        if row["set"] == "I"
    )
    data = {}
    for k in range(2, 8):
        i, j = runs[k - 1]
        first, last = target.at(i), target.at(j - 1)
        if k == 5:
            assert (first, last) == (held["from_at"], held["to_at"])
            assert (
                study.digest(" ".join(names[w] for w in target.words[i:j]))
                == held["digest"]
            )
        if k in (2, 3, 4):
            assert last == {2: "2.89", 3: "4.11", 4: "5.2"}[k]
        p, q = target.paragraph[i], target.paragraph[j - 1]
        forms = []
        for n in range(p, q + 1):
            words = study.written(raw[n - 1])
            forms.extend(
                words[
                    target.place[i] - 1 if n == p else 0 : target.place[j - 1]
                    if n == q
                    else None
                ]
            )
        text = " ".join(forms)
        assert list(filter(None, map(study.bare, study.spell(text)))) == [
            names[w] for w in target.words[i:j]
        ]
        data[k] = (first, last, text)
    return data


def main(collection, out):
    data = pieces(collection)
    out.mkdir(exist_ok=True, parents=True)
    keys = []
    for label in ("north", "south"):
        for phase, indices, letters in (
            ("order", [2, 3, 4], "ABC"),
            ("next", [5, 6, 7], "XYZ"),
        ):
            order = study.dice(f"I/{label}/{phase}").sample(indices, 3)
            lines = []
            for index, key in zip(order, letters):
                first, last, text = data[index]
                lines.append(f"{key}    {text}")
                keys.append((label, phase, key, index, first, last))
            (out / f"{label}-{phase}.txt").write_text(
                "\n\n".join(lines) + "\n", encoding="utf-8"
            )
    study.write_rows(out / "labels.csv", "reader phase label piece first last", keys)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
