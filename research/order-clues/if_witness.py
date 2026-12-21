"""Locate all thirteen additions again in a complete separate transcription."""

from hashlib import sha256
from html import unescape
from difflib import SequenceMatcher
from bisect import bisect_right
from pathlib import Path
import re, sys
from after_if import TAG, HERE, material, half, ranks
from shared_frames import extract
from read_screen import load
from official_openings import joined
from number_lookup import write
from distance_model import training
from intact_spans import payload


def ocean(path):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == load(HERE / "after-if-sources.json")[0]["sha256"]
    part = (
        raw.decode().split('<div class="tablet-content nuxt-content">', 1)[1].split("<ol>", 1)[0]
    )
    w = []
    starts = [0]
    for block in part.split("</p>"):
        tokens = joined(unescape(re.sub("<[^>]*>", "", block)))
        if tokens:
            w.extend(tokens)
            starts.append(len(w))
    assert w[:3] == ["هو", "الله", "المستعان"]
    return tuple(w), starts


def letters(doc):
    return ["".join(x) for x in doc]


def summaries(model, bits, start):
    all_scores = []
    for j in range(len(bits) - 5):
        for k in range(6 if j + 6 < len(bits) else 1):
            ids = [i + j for i in range(6 if not k else 7) if not k or i != k]
            row = half(model, [bits[i] for i in ids])
            all_scores.append(
                dict(
                    start=j + 1,
                    omitted_position=k + 1 if k else None,
                    score=row["score"],
                    eligible=row["eligible"],
                )
            )
    z = next(q for q in all_scores if q["start"] == start and q["omitted_position"] == 5)
    eligible = [q for q in all_scores if q["eligible"]]
    target = bits[start - 1 : start + 3] + bits[start + 4 : start + 12]
    return dict(
        windows=len(all_scores),
        eligible=len(eligible),
        local=z,
        higher=sum(t["score"] > z["score"] for t in eligible),
        tied=sum(t["score"] == z["score"] for t in eligible),
        best=max(eligible, key=lambda t: t["score"]),
        ranks=ranks(model, target),
        values=all_scores,
    )


def run(paths, path):
    pi, at = material(paths)
    w, ps = ocean(path)
    spans = extract(w, ps, 1)[TAG]
    other = [w[a:b] for a, b in spans]
    y = []
    for a, b in spans:
        i = bisect_right(ps, a) - 1
        y.append([a + 1, b, i + 1, a - ps[i] + 1])

    def starts(bits, t):
        return [i + 1 for i in range(len(bits) - len(t) + 1) if bits[i : i + len(t)] == t]

    def match(flat):
        p, q = (letters(pi), letters(other)) if flat else (pi, other)
        blocks = [
            dict(pi=a + 1, ocean=b + 1, n=n)
            for a, b, n in SequenceMatcher(None, p, q, autojunk=False).get_matching_blocks()
            if n
        ]
        return dict(
            aligned=sum(r["n"] for r in blocks), blocks=blocks, target_starts=starts(q, p[32:45])
        )

    exact = match(False)
    relaxed = match(True)
    (s,) = relaxed["target_starts"]
    assert all("".join(a) == "".join(b) for a, b in zip(pi[32:45], other[s - 1 : s + 12]))
    assert len(pi[32:45]) == len(other[s - 1 : s + 12]) == 13
    model, meta = training(paths[:2])
    prior = load(HERE / "distance-model.json")
    assert all(prior[k] == v for k, v in meta.items())
    census = summaries(model, pi, 33)
    assert census["higher"] == 0
    return dict(
        pi=len(pi),
        ocean=len(other),
        tokens=len(w),
        paragraphs=len(ps) - 1,
        exact=exact,
        without_spaces=relaxed,
        positions=y,
        sequence_hash=sha256(payload(other)).hexdigest(),
        items=[
            dict(
                pi_number=j + 33,
                ocean_number=j + s,
                pi=at[32 + j],
                ocean=y[s - 1 + j],
                same_words=u == v,
                pi_lengths=list(map(len, u)),
                ocean_lengths=list(map(len, v)),
            )
            for j, (u, v) in enumerate(zip(pi[32:45], other[s - 1 : s + 12]))
        ],
        original=census,
        digital=summaries(model, other, s),
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
