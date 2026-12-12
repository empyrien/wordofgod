"""Rebuild the salutation rows and compare the saved guesses. No network."""
from pathlib import Path
import sys
import re
import json

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "partial-inventory"))
from inventory import normalize, paragraphs, records

def score(guess, actual):
    assert len(guess) == len(actual) == 14
    counts = [sum(a == guess[(i + shift) % 14] for i, a in enumerate(actual))
              for shift in range(14)]
    return dict(exact=counts[0], last_ten=sum(a == g for a, g in zip(actual[-10:], guess[-10:])),
                left_rotations=counts)

def main(folder):
    texts = {k: [normalize(t) for t in paragraphs(raw)]
             for k, _, raw in records(folder, "BB") if k in {"BB00057", "BB00678"}}
    plan = (here / "matrix-plan.md").read_text().splitlines()
    guesses = {label: plan[plan.index(label)+1].split() for label in ["List", "Months", "Liturgical"]}
    p = texts["BB00678"]
    rows = []
    for i in range(1, 20):
        invocation = p[2*i-1].split()
        body = p[2*i].split("بما")[0]
        nouns = re.findall(r"(\S+) عليك", body)
        rows.append(dict(section=i, paragraph=2*i, opening=" ".join(invocation),
                         word=invocation[2], doubled=invocation[2]==invocation[3],
                         address=body.split("هيكل ")[1].split(" ثم")[0],
                         nouns=nouns, diagonal=nouns[i-1],
                         guess=None if i<=5 else guesses["List"][i-6]))
    obs = [r["word"] for r in rows[5:]]
    assert obs[8]=="الاوسط"
    variant = obs.copy()
    variant[8]="الاسلط"  # Manual reading, MKI 4515 PDF image 33, left, line 9
    comparisons = {k: {name: score(seq, values) for name, seq in guesses.items()}
                   for k, values in [("transcription", obs), ("one_substitution", variant)]}
    p = texts["BB00057"]
    named = re.findall(r"يا حرف (\S+)", " ".join(p[3:10]))
    # An initial Point replaces the first ba. Allow the irregular اسين solely for alignment.
    initials = "".join("س" if x=="اسين" else x.removeprefix("ال")[0] for x in named)
    first = p[0].replace(" ","")
    omissions = [i+1 for i in range(1,len(first)) if first[1:i]+first[i+1:]==initials]
    result = dict(rows=rows, comparisons=comparisons,
                  prayer=dict(opening=first, named=named, after_point=initials,
                              deletion_positions=omissions, paragraph10=p[9]))
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main(Path(sys.argv[1]))
