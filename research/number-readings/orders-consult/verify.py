"""Verify the public contents of the final independent review requests and texts."""
import csv
from hashlib import sha256
from pathlib import Path


def digest(text):
    return sha256(text.encode("utf8")).hexdigest()


def verify():
    root = Path(__file__).resolve().parent
    with (root/"checks.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert sorted(row["task"] for row in rows) == ["coverage", "design", "paired", "senses"]
    for record in rows:
        key = record["task"]
        request = (root/(key+"-prompt.txt")).read_text(encoding="utf8")
        if key == "coverage":
            for name in ["restart.py", "audit_restart.py", "test_restart.py",
                         "restart-results/expected.csv", "restart-results/letters.csv"]:
                request += name + "\n" + (root.parent/name).read_text(encoding="utf8") + "\n"
        assert digest(request) == record["request"], key
        if key == "design":
            assert record["reply"] == "partial" and len(record["answer"]) == 64
        else:
            response = (root/(key+".md")).read_text(encoding="utf8")
            assert record["reply"] == "returned" and digest(response) == record["answer"], key
    print("Verified four requests and three complete review texts.")


if __name__ == "__main__":
    verify()
