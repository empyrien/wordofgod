"""Where a diagonal yields three six-word clauses, read them together."""

from hashlib import sha256
from pathlib import Path
from collections import Counter
import sys
from diagonal_packet import START, PIN, offsets
from read_screen import load
from distance_model import HERE
from distance_cases import cases, digest
from number_lookup import write
from stride_controls import key
from read_streams import family
from nine_frame import books


def frames():
    results = load(HERE / "slots-frames.json")
    chosen = []
    seen = {family(PIN)}
    items = [q for q in results["maximal_frames"] if q["width"] == 6 and len(q["fixed"]) == 3]
    for rec in sorted(
        items, key=lambda u: (-u["length"], -max(u["distinct"]), u["pin"], u["first"])
    ):
        if rec["family"] in seen:
            continue
        if len(chosen) < 2 or rec["pin"].startswith("BB"):
            chosen.append(rec)
            seen.add(rec["family"])
        if len(chosen) == 3:
            break
    assert [r["pin"] for r in chosen] == ["IT07", "IT06", "BB00005"]
    return chosen


def prepare(paths, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    chosen = frames()
    heads = {r["pin"]: r for r in chosen}
    table = []
    layouts = []

    def add(label, kind, pin, pos, words):
        assert len(pos) == len(words) == 18 and min(pos) > 0
        name = key("diag18", pin, label, kind)[:10].upper()
        table.append(
            dict(
                uid=name,
                label=str(label),
                kind=kind,
                pin=pin,
                positions=pos,
                sha256=digest(words),
                calls=[i + 1 for i, x in enumerate(words) if x == "يا"],
                text=" ".join(words),
            )
        )

    for k, w, at in books(paths):
        if k in heads:
            r = heads[k]
            for phase in range(6):
                j = r["first"] + phase
                starts = list(range(j, r["last"] - 17 * 7 + 1, 6))
                layouts.append(dict(pin=k, phase=phase + 1, starts=starts))
                if not starts:
                    continue
                for d, kind in [(7, "diagonal"), (1, "source")]:
                    p = [j + d * i for i in range(18)]
                    add(phase + 1, kind, k, p, [w[i - 1] for i in p])
        if k == PIN:
            for a in (0, 1):
                begin = START + a * 6

                def add_pos(name, v):
                    add(a + 1, name, k, v, [w[i - 1] for i in v])

                pos = [begin + 7 * i for i in range(18)]
                assert pos == sum((offsets(r, 1) for r in [2 + a, 9 + a, 16 + a]), [])
                add_pos("diagonal", pos)
                add_pos("source", list(range(begin, begin + 18)))
                same = sum((offsets(r, 0) for r in [2 + a, 9 + a, 16 + a]), [])
                add_pos("subject", same)
                half = [x if j % 6 != 5 else pos[j] for j, x in enumerate(same)]
                add_pos("changed_action", half)
    for q, _, u in cases(paths[0], HERE / "distance-prose.tsv"):
        if (q["length"], q["change"], q["language"]) != (45, "intact", "ar"):
            continue
        src = q["source"]
        a = src[1] if src else 1
        add(
            q["id"],
            "historical" if src else "composed",
            src[0] if src else q["id"],
            list(range(a + 13, a + 31)),
            u[13:31],
        )
    assert len({v["uid"] for v in table}) == len(table) == 68
    reps = {}
    for v in table:
        v["scored_as"] = reps.setdefault(v["sha256"], v["uid"])
    labels = {}
    for reader in "ab":
        order = sorted(
            [v for v in table if v["scored_as"] == v["uid"]],
            key=lambda v: key("diag18-sheet", reader, v["uid"]),
        )
        sheet = "".join(v["uid"] + "\t" + v["text"] + "\n" for v in order).encode("utf8")
        (folder / (reader + ".tsv")).write_bytes(sheet)
        labels[reader] = sha256(sheet).hexdigest()
    records = [{k: v for k, v in r.items() if k != "text"} for r in table]
    return dict(
        n=len(table),
        distinct=len(reps),
        summary=Counter(v["kind"] for v in table),
        page_hash=labels,
        starts=layouts,
        rows=records,
        note="All admissible step-seven starts in each phase are recorded, earliest per phase shown. BH00181 has two target starts and two additional comparisons per start. Calls counts the exact form يا only. For the 24 positive samples count within the previously selected 45, or the source work where the historical position is known.",
    )


def assess(folder, report, prior=None):
    folder = Path(folder)
    data = load(report)
    ids = {r["scored_as"] for r in data["rows"]}
    all_ratings = {}
    for reader in "ab":
        test = (folder / (reader + ".tsv")).read_bytes()
        assert sha256(test).hexdigest() == data["page_hash"][reader]
        sheet = dict(s.split("\t") for s in test.decode("utf-8").splitlines())
        assert set(sheet) == ids
        for r in data["rows"]:
            assert digest(sheet[r["scored_as"]].split()) == r["sha256"]
        if prior is None:
            votes = {}
            for s in (folder / (reader + "-votes.tsv")).read_text(encoding="utf8").splitlines():
                uid, quality, joins, why, issue = s.split("\t")
                assert uid not in votes
                votes[uid] = dict(quality=int(quality), joins=joins, gloss=why, unresolved=issue)
        else:
            votes = prior["votes"][reader]
        assert set(votes) == ids
        assert all(
            v["quality"] in range(4) and v["joins"] in ("00", "01", "10", "11") and v["gloss"]
            for v in votes.values()
        )
        all_ratings[reader] = votes
    groups = {}
    for r in data["rows"]:
        group = (
            r["kind"] if r["kind"] in ("historical", "composed") else r["pin"] + "/" + r["kind"]
        )
        c = groups.setdefault(group, Counter())
        votes = [all_ratings[a][r["scored_as"]] for a in "ab"]
        c.update(
            n=1,
            both_ge2=int(all(m["quality"] >= 2 for m in votes)),
            both_11=int(all(m["quality"] >= 2 and m["joins"] == "11" for m in votes)),
            either_11=int(any(m["quality"] >= 2 and m["joins"] == "11" for m in votes)),
        )
    out = dict(
        model="gpt-6.2-sol",
        sessions=2,
        summary=groups,
        votes=all_ratings,
        note="Two independently masked orders, shared model. Ratings and glosses kept as received, including uncertainties. A connective at a boundary counts only if it is part of a developing thought. A low continuity score is compatible with several good local readings.",
    )
    if prior is not None:
        assert out == prior
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--rate":
        write(assess(*sys.argv[2:4]), sys.argv[4])
    elif sys.argv[1] == "--check":
        assess(*sys.argv[2:4], load(sys.argv[4]))
    else:
        write(prepare(sys.argv[1:4], sys.argv[4]), sys.argv[5])
