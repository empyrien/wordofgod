"""Verify the matched-grammar packet. Reader statements are observations."""

from pathlib import Path
from hashlib import sha256
import sys, json
from read_ratings import vote, write


def run(path):
    root = Path(path)
    recipe = json.loads(Path(__file__).with_name("read-joins.json").read_text())["controls"]
    packet = root / "page.tsv"
    assert sha256(packet.read_bytes()).hexdigest() == recipe["sha256"]
    r1, r2 = [vote(root / (name + ".tsv")) for name in ("one", "two")]
    cases = json.loads((root / "key.json").read_text())
    assert len(cases) == recipe["n"] and {r["uid"] for r in cases} == set(r1) == set(r2)
    for c in cases:
        pair = [r[c["uid"]] for r in (r1, r2)]
        for q in pair:
            q["beyond_praise"] = q.pop("recognized")
        c["readings"] = pair
    return dict(
        note="Separate, blinded gpt-6.2-sol readings. Category hidden, nine sequences shown together. An English gloss from a machine is provisional. Each item must be checked for supplied words. The same two readers saw all four uniform combinations and two permutations of the rows.",
        rows=cases,
    )


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
