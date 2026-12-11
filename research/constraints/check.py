"""Small cross-checks for the tables in the three reports. Run after the analyses."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from context import abjad, SNAPSHOT
from counts import arithmetic

HERE = Path(__file__).resolve().parent


def load(name):
    data = json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))
    assert data["commit"] == SNAPSHOT["commit"]
    return data


def verify():
    expected = (HERE / "prediction.sha256").read_text().strip()
    assert sha256((HERE / "predictions.json").read_bytes()).hexdigest() == expected
    assert load("score")["digest"] == expected
    predictions = load("predictions")["predictions"]
    scored = load("score")["rows"]
    compare = load("alternatives")
    assert predictions.keys() == scored.keys() == compare["rows"].keys()
    assert len(scored) == 1401 and len({k.split(".")[0] for k in scored}) == 505
    assert sum(not t["exposed"] for t in predictions.values()) == 42
    pairs = Counter()
    right = Counter()
    for k, t in scored.items():
        key = (tuple(predictions[k]["parts"]), t["reading"])
        pairs[key] += 1
        if t["near"]["outcome"] == "correct":
            right[key] += 1
    assert (len(pairs), len(right), sum(right.values())) == (36, 8, 1064)
    assert sum(n for (code, text), n in right.items() if text in {"بهاءالله","الله","بهاء"}) == 1049
    assert sum(t["original"] == "correct" and t["neighbors"] == "multiple"
               for t in compare["rows"].values()) == 927
    assert compare["frames"]["سيد | عليه"]["size"] == 50
    partial = load("partials")
    assert len({t["value"] for t in partial["frame"]}) == len(partial["frame"]) == 34
    assert abjad("محمد") == abjad("نبيل") == 92
    for k, n, text in [("BH00059.19.1",52,"جواد"), ("BH00275.23.1",125,"محمد"),
                       ("BH02136.5.1",4,"علي اكبر")]:
        t = predictions[k]
        assert (t["left"], t["right"]) == ("سيد", "عليه")
        assert len(t["options"]["number"]) == n
        assert t["options"]["near"] == [text] and scored[k]["near"]["outcome"] == "correct"
    assert Counter(len(x["fits"]) for x in partial["search"]) == {0:91, 3:3, 1:1}
    targets = load("transfer")["targets"]
    assert len(targets) == 1909 and sum(t["original_n"] == 1 for t in targets) == 81
    assert not any("proposal" in t for t in targets)
    cases = load("return")["cases"]
    assert len(cases) == 12 and sum(len(t["successful_readings"]) == 1 for t in cases) == 3
    runs = load("initials")["rows"]
    assert len(runs) == 79 and not any(t["near"] for t in runs)
    assert sum(t["pin"] == "BH00870" and t["n"] == 3 for t in runs) == 37
    check = load("illness")
    assert "".join(w[0] for w in check["triple"]) == "سقم" and not check["closing"]
    assert len(check["middle"]) == 25 and check["triple_count"] == 0
    # BH00132, normalized forms transcribed for this comparison.
    values = {s:abjad(s) for s in "وحيد محبوب بيدوي حق متكبر طرز شيدود المستغيث هو".split()}
    assert list(values.values()) == [28,58,32,108,662,216,324,2041,11]
    table = arithmetic()["table"]["المستغيث"]
    assert table["limit"] == values["المستغيث"] and table["total"] == values["متكبر"]
    assert 19 * values["حق"] - values["المستغيث"] == values["هو"]
    print("Verified prediction digest, counts, examples and arithmetic at", SNAPSHOT["commit"])


if __name__ == "__main__":
    verify()
