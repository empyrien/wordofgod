"""Does adjusted 500 survive the other published wording of two epistles?
Takes the inventory positions from proof_pairs. Labib was collated by eye.
No automatic transcription or correction to the corpus.
"""

from pathlib import Path
import json
import sys

from letter_parts import formula
from number_lookup import write
from partners import ab


def calculate():
    dataset = json.loads(Path(__file__).with_name("proof-pairs.json").read_text(encoding="utf-8"))
    pairs = []
    for row in dataset["occurrences"]:
        if row["pin"] not in dataset["numbered_ids"]:
            continue
        assert row["noun"] == "حجته"
        for pair in row["pairs"]:
            if pair.get("adjusted") != 500:
                continue
            key = row["pin"], row["paragraph"], row["word"]
            plate, page, neighbour, expected = {
                ("BB00339", 7, 83): (16, 40, "محمد", "before"),
                ("BB00392", 6, 30): (12, 34, "في", "after"),
            }[key]
            assert pair["neighbor"] == neighbour and pair["side"] == expected
            readings = []
            for label, noun, ta, geminate in [
                ("PI", "حجته", 5, False),
                ("Labib, project rule", "حجة", 5, False),
                ("Labib, final ta valued as ta", "حجة", 400, False),
                ("PI, expand shadda on jim of noun only", "حجته", 5, True),
                ("Labib, expand shadda on jim of noun only", "حجة", 5, True),
                ("Labib, final ta valued as ta and noun gemination", "حجة", 400, True),
            ]:
                expression = [neighbour, noun] if expected == "before" else [noun, neighbour]
                if geminate:
                    expression = [w.replace("حج", "حجج") for w in expression]
                f = formula(" ".join(expression))
                diff = (ta - ab["ة"]) * noun.count("ة")
                v = f["value"] + diff
                l = f["length"]
                assert v == sum(ta if ch == "ة" else ab[ch] for ch in "".join(expression))
                readings.append(
                    dict(
                        label=label,
                        words=expression,
                        raw=v,
                        length=l,
                        adjusted=v - l,
                        error=v - l - ab["ث"],
                    )
                )
            assert [r["adjusted"] for r in readings] == [500, 101, 496, 502, 103, 498]
            pairs.append(
                dict(
                    pin=key[0],
                    paragraph=key[1],
                    first=pair["first"],
                    plate=plate,
                    labib_pdf_page=page,
                    values=readings,
                )
            )
    assert len(pairs) == 2 and len({p["plate"] for p in pairs}) == 2
    return dict(
        comparisons=sorted(pairs, key=lambda p: p["plate"]),
        note="Manual collation of Labib. The pronunciation controls change only the noun. Other tokens stay fixed. The photographs do not resolve the final group for us. All positions use joined conjunctions.",
    )


if __name__ == "__main__":
    write(calculate(), sys.argv[1])
