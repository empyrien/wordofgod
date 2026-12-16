"""Keep the joins hidden when asking which words sustain a thought."""

from collections import Counter
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

from distance_cases import cases, digest
from intact_spans import fetch, load_pieces, load as unpack
from read_screen import load
from stride_controls import key
from number_lookup import write

HERE = Path(__file__).resolve().parent


def prepare(paths, folder, middle=False):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    scored = load(HERE / ("intact-middle.json" if middle else "intact.json"))
    if middle:
        from intact_middle import PERMS

        group = scored["positive"]
        wrong = {
            r["id"]: r["alternative"]
            for r in group["results"]["three"]["cases"]
            if r["id"] in group["review"]
        }
    spans = unpack("intact-spans.json.gz")["panels"]
    rows = []
    reps = {}
    texts = {}

    def add(tag, origin, kind, bits, repeated=None):
        if not bits:
            return
        seq = [word for bit in bits for word in bit]
        h = digest(seq)
        name = key("intact-label-middle" if middle else "intact-label", tag, origin, kind)[
            :9
        ].upper()
        identifier = reps.setdefault(h, name)
        texts[identifier] = " ".join(seq)
        rows.append(
            dict(
                uid=name,
                group=tag,
                case=origin,
                kind=kind,
                scored_as=identifier,
                count=len(seq),
                joins=list(accumulate(map(len, bits)))[:-1],
                sha256=h,
            )
        )

        if repeated is not None:
            assert len(repeated) == len(bits) - 1
            rows[-1]["inherited"] = repeated

    search = {}
    for label, summary in scored["panels"].items():
        if label[1:] in ("BH", "BB"):
            search[label] = dict(
                chosen=[
                    r
                    for r in spans[label]["chosen"]
                    if r["pin"] in {a["pin"] for a in summary["leading"]}
                ]
            )
    word_map = fetch(paths, search)
    for label, summary in scored["panels"].items():
        if label[1:] not in ("BH", "BB"):
            continue
        ts = spans[label]["chosen"]
        chosen = {r["pin"]: r for r in ts if r["pin"] in {a["pin"] for a in summary["leading"]}}

        for b in summary["leading"]:
            k = b["pin"]
            i = b["first_piece"] - 1
            bits = load_pieces(chosen[k], word_map[k])
            v = bits[i : i + 6]
            assert len(v) == 6 and sum(map(len, v)) == b["words"]
            name = f"{k}.{i + 1}"
            if middle:
                add(label, name, "reading", v, b["inherited"])
                if b["alternative"] is not None:
                    add(
                        label,
                        name,
                        "alternative",
                        [v[j] for j in PERMS[b["alternative"]]],
                        b["alternative_inherited"],
                    )
            else:
                add(label, name, "reading", v)
                add(label, name, "reverse", v[::-1])
                add(label, name, "swap", v[:2] + v[2:4][::-1] + v[4:])
            add(label, name, "next", bits[i + 6 : i + 12])
    seen = Counter()
    for m, _, t in cases(paths[0], HERE / "distance-prose.tsv"):
        if m["length"] != 45 or m["change"] != "intact":
            continue
        kind = m["language"] + "-" + ("source" if m["kind"] == "source" else "composed")
        if (middle and m["id"] not in wrong) or seen[kind] >= 3:
            continue
        seen[kind] += 1
        v = [t[j : j + 3] for j in range(13, 31, 3)]
        add(kind, m["id"], "positive", v)
        if middle:
            add(kind, m["id"], "permuted", [v[j] for j in PERMS[wrong[m["id"]]]])
        else:
            add(kind, m["id"], "permuted", v[::-1])
    assert (
        len(seen) == 4
        and set(seen.values()) == {3}
        and len({r["uid"] for r in rows}) == len(rows)
    )
    hashes = {}
    for a in "ab":
        ordered = sorted(
            texts, key=lambda t: key("intact-rows-middle" if middle else "intact-rows", a, t)
        )
        sheet = "".join(u + "\t" + texts[u] + "\n" for u in ordered).encode("utf8")
        (folder / (a + ".tsv")).write_bytes(sheet)
        hashes[a] = sha256(sheet).hexdigest()
    return dict(
        total=len(rows),
        distinct=len(texts),
        sheet=hashes,
        note="Joins give 1-based word positions before an inserted boundary. Reader ranges and original word positions start at 1. Identical items are presented once.",
        rows=rows,
    )


def analyze(folder, manifest, prior=None):
    folder = Path(folder)
    packet = load(manifest)
    ids = {r["scored_as"] for r in packet["rows"]}
    votes = {}
    for a in "ab":
        data = (folder / (a + ".tsv")).read_bytes()
        assert sha256(data).hexdigest() == packet["sheet"][a]
        words = dict(r.split("\t") for r in data.decode("utf8").splitlines())
        assert set(words) == ids
        if prior is None:
            ratings = {}
            for line in (folder / (a + "-votes.tsv")).read_text(encoding="utf8").splitlines():
                uid, q, s, t, gloss, issue = line.split("\t")
                assert uid not in ratings
                ratings[uid] = dict(q=int(q), first=int(s), last=int(t), gloss=gloss, issue=issue)
        else:
            ratings = prior["votes"][a]
        assert set(ratings) == ids
        for r in packet["rows"]:
            u = r["scored_as"]
            v = ratings[u]
            assert digest(words[u].split()) == r["sha256"]
            assert v["q"] in range(4) and v["gloss"]
            if v["q"] < 2:
                assert v["first"] == v["last"] == 0
            else:
                assert 1 <= v["first"] < v["last"] <= r["count"], (
                    u,
                    v["first"],
                    v["last"],
                    r["count"],
                )
        votes[a] = ratings
    combined = {}
    details = []
    for r in packet["rows"]:
        u = r["scored_as"]
        kind = r["kind"]
        vs = [votes[a][u] for a in "ab"]
        first = max(t["first"] for t in vs)
        last = min(t["last"] for t in vs)
        crossing = [x for x in r["joins"] if first <= x < last]
        each = [sum(t["first"] <= x < t["last"] for x in r["joins"]) for t in vs]
        details.append(dict(uid=r["uid"], raw=each, overlap=crossing))
        c = combined.setdefault(kind, Counter())
        c.update(
            n=1,
            complete_six=int(len(r["joins"]) == 5),
            ge2=int(all(t["q"] >= 2 for t in vs)),
            any3=int(max(each) >= 3),
            shared1=int(len(crossing) >= 1),
            shared3=int(len(crossing) >= 3),
        )
        if "inherited" in r:
            run = best = 0
            for x, is_old in zip(r["joins"], r["inherited"]):
                run = run + 1 if x in crossing and not is_old else 0
                best = max(best, run)
            details[-1]["longest_new"] = best
            c.update(shared3_new=int(best >= 3))
    output = dict(
        readers="Two separate gpt-6.2-sol sessions with different row orders, without joins or score labels.",
        counts=combined,
        details=details,
        votes=votes,
        note="Overlapping spans only. A shared interpretation also needs agreement on semantic relations. Repeated pieces count in every comparison in which they occur.",
    )
    if prior is not None:
        assert prior == output
    return output


if __name__ == "__main__":
    if sys.argv[1] == "--middle":
        write(prepare(sys.argv[2:5], sys.argv[5], True), sys.argv[6])
    elif sys.argv[1] == "--rate":
        write(analyze(*sys.argv[2:4]), sys.argv[4])
    elif sys.argv[1] == "--check":
        analyze(*sys.argv[2:4], load(sys.argv[4]))
    else:
        write(prepare(sys.argv[1:4], sys.argv[4]), sys.argv[5])
