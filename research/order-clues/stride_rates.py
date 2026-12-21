"""Link the masked reader sheets to their unchanged source positions. No reader labels inferred."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from read_ratings import vote, describe
from read_screen import load
from number_lookup import write
from read_streams import family


def digest(s):
    return sha256(s.encode("utf8")).hexdigest()


def check(archive, directory, report):
    folder = Path(directory)
    inputs = load(folder / "key.json")
    pages = load(report)["pages"]
    seen = set()
    assert len(pages) == 3
    for i, entry in enumerate(pages, 1):
        data = (folder / f"page{i}.tsv").read_text()
        assert digest(data) == entry["sha256"]
        rows = dict(row.split("\t") for row in data.splitlines())
        assert len(rows) == entry["n"] == len(data.splitlines())
        selected = [r for r in inputs if r["page"] == i]
        assert entry["types"] == Counter(r["kind"] for r in selected)
        assert len(selected) == len(rows) and {r["uid"] for r in selected} == set(rows)
        assert not seen.intersection(rows)
        seen.update(rows)
        for r in selected:
            assert rows[r["uid"]] == r["text"]
            assert r["digest"] == digest(r["text"])
            assert len(r["positions"]) == len(set(r["positions"])) == len(r["text"].split()) == 15
            assert min(r["positions"]) >= 1
    assert len(seen) == len(inputs) == len(archive["rows"])
    for r, i in zip(archive["rows"], inputs):
        assert {k: v for k, v in r.items() if k not in ("readings", "both_ge2", "family")} == {
            k: v for k, v in i.items() if k != "text"
        }
        assert len(r["readings"]) == 2
        assert all(b["rating"] in range(4) and b["gloss"] for b in r["readings"])
        assert r["both_ge2"] == all(b["rating"] >= 2 for b in r["readings"])
        assert r["family"] == (family(i["pin"]) if i["pin"].startswith("BH") else None)
    assert archive["summary"] == describe(archive["rows"])
    assert archive["distinct"] == len(set(r["digest"] for r in inputs))
    return archive


def assess(directory, report):
    folder = Path(directory)
    inputs = load(folder / "key.json")
    ratings = {}
    for page in (1, 2, 3):
        readers = [vote(folder / f"{author}{page}.tsv") for author in ("a", "b")]
        assert all(set(a) == {r["uid"] for r in inputs if r["page"] == page} for a in readers)
        for uid in readers[0]:
            ratings[uid] = [m[uid] for m in readers]
    archive = []
    for item in inputs:
        record = {k: v for k, v in item.items() if k != "text"}
        votes = ratings[record["uid"]]
        archive.append(
            dict(
                **record,
                family=family(record["pin"]) if record["pin"].startswith("BH") else None,
                readings=votes,
                both_ge2=all(r["rating"] >= 2 for r in votes),
            )
        )
    result = dict(
        model="gpt-6.2-sol",
        sessions=6,
        note="Two AI sessions per page. The same masked order was used within a page. Ratings and glosses are raw study observations, including errors, with no human review implied. Open ends allowed. A screen of two ratings of 2 or higher requires a further check of whether the same thought is understood. A shared work or overlapping positions are dependent.",
        summary=describe(archive),
        distinct=len({r["digest"] for r in archive}),
        rows=archive,
    )
    return check(result, directory, report)


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--check":
        check(load(sys.argv[4]), *sys.argv[2:4])
    else:
        write(assess(*sys.argv[1:3]), sys.argv[3])
