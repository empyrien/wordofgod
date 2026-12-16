"""Census, named-letter transfers, and exhaustive within-paragraph swaps."""

from bisect import bisect_left
from collections import Counter, defaultdict
from functools import cache
from itertools import product
from pathlib import Path
import json
import sys

from read_streams import family
from tha_windows import NAMES, ab, values
from verbs import rows


HERE = Path(__file__).parent
NOUNS = ("حجته", "وحجته")
DIRECT = {"ث", "الثاء"}
OBSERVED = ("محمد", "في")
STREAMS = ("numbered_BB", "other_BB", "BH", "AB", "IT")


@cache
def adjusted(word):
    raw = values(word)[0]
    return raw - len(word) if raw > 0 else None


def neighbors(words, site):
    return [i for i in (site - 1, site + 1) if 0 <= i < len(words)]


def pair(words, site, neighbor):
    a = words[site]
    b = words[neighbor]
    raw = values(a)[0] + values(b)[0]
    length = len(a) + len(b)
    eligible = adjusted(b) is not None
    return dict(
        side="before" if neighbor < site else "after",
        first=min(site, neighbor) + 1,
        neighbor=b,
        raw=raw,
        length=length,
        adjusted=raw - length,
        eligible=eligible,
    )


def nearest(index, site):
    split = bisect_left(index, site)
    before = index[split - 1] if split else None
    after = index[split] if split < len(index) else None
    return [i for i in (before, after) if i is not None]


def adjusted_hits(noun, words, site, original):
    """Inspect the destinations of the adjacent tokens after a swap."""
    hits = []
    for i in neighbors(words, site):
        word = words[site] if i == original else words[i]
        value = adjusted(word)
        hits.append((word, value is not None and adjusted(noun) + value == 500))
    return hits


def verify():
    assert adjusted("حجته") == 412 and adjusted("وحجته") == 417
    assert adjusted("محمد") == adjusted("في") == 88
    assert len(NAMES) == 28 and ab[NAMES["الثاء"]] == 500
    checks = 0
    for length in range(1, 6):
        for rest in product(("محمد", "في", "ال", "قبل"), repeat=length - 1):
            for noun in NOUNS:
                for original in range(length):
                    words = rest[:original] + (noun,) + rest[original:]
                    for site in range(length):
                        swapped = list(words)
                        swapped[original], swapped[site] = swapped[site], swapped[original]
                        oracle = [
                            (word, values(noun)[0] + values(word)[0] - len(noun + word) == 500)
                            for i, word in enumerate(swapped)
                            if abs(i - site) == 1
                        ]
                        assert adjusted_hits(noun, words, site, original) == oracle
                        checks += 1
    return checks


def diagnostic(words, site, counter, swaps):
    noun = words[site]
    for j in range(len(words)):
        options = adjusted_hits(noun, words, j, site)
        source = "observed" if j == site else "swapped"
        dest = counter[source]
        if not options:
            continue
        matches = sum(hit for _, hit in options)
        dest.update({"positions": 1, "adjacent_slots": len(options), "matching_slots": matches})
        dest["any_match"] += matches > 0
        dest["both_match"] += matches == 2
        for spelling in OBSERVED:
            count = sum(word == spelling for word, _ in options)
            dest[spelling + "_slots"] += count
            dest[spelling + "_positions"] += count > 0
            if j != site:
                swaps[spelling + "_slots"] += count
                swaps[spelling + "_positions"] += count > 0
        if j != site:
            swaps["positions"] += 1
            swaps["any_match"] += matches > 0
            swaps["both_match"] += matches == 2
            swaps["matching_slots"] += matches


def run(paths):
    letters = set(json.loads((HERE / "parallel.json").read_text())["letters"])
    assert len(letters) == 20
    coverage = {stream: Counter() for stream in STREAMS}
    summary = {stream: {noun: Counter() for noun in NOUNS} for stream in STREAMS}
    diagnostics = {
        stream: {noun: {s: Counter() for s in ("observed", "swapped")} for noun in NOUNS}
        for stream in STREAMS
    }
    vocab = {stream: Counter() for stream in STREAMS}
    word_docs = defaultdict(set)
    frame = defaultdict(list)
    direct_in_record = defaultdict(list)
    noun_rows = []
    transfers = []
    triples = []
    for _, pin, para, words in rows(*paths):
        stream = (
            "numbered_BB" if pin in letters else "other_BB" if pin.startswith("BB") else pin[:2]
        )
        fam = family(pin)
        base = dict(stream=stream, pin=pin, family=fam, paragraph=para)
        coverage[stream].update({"paragraphs": 1, "tokens": len(words)})
        vocab[stream].update(words)
        for w in set(words):
            word_docs[w].add(pin)
        direct = []
        names = []
        sites = []
        for i, word in enumerate(words):
            if word in DIRECT:
                direct.append(i)
                direct_in_record[pin].append(dict(paragraph=para, word=i + 1, spelling=word))
            if word in NAMES:
                names.append(i)
            if word in NOUNS:
                sites.append(i)
            if i >= 2 and words[i - 2 : i] == ("عليا", "قبل"):
                frame[word].append(dict(**base, word=i + 1))
            if i >= 2 and words[i - 2 : i + 1] == ("محمد", "حجته", "في"):
                triples.append(dict(**base, first=i - 1, cue=words[max(0, i - 4) : i - 2]))
        for site in sites:
            noun = words[site]
            place = dict(**base, word=site + 1, noun=noun)
            index = neighbors(words, site)
            pairs = [pair(words, site, i) for i in index]
            swaps = Counter()
            diagnostic(words, site, diagnostics[stream][noun], swaps)
            row = dict(
                **place,
                pairs=pairs,
                cues=[dict(spelling=words[i], word=i + 1, noun_offset=i - site) for i in direct],
                swaps=swaps,
            )
            noun_rows.append(row)
            for p, neighbor in zip(pairs, index):
                cues = [
                    dict(
                        word=i + 1,
                        spelling=words[i],
                        offset=(i - min(site, neighbor) if i < site else i - max(site, neighbor)),
                    )
                    for i in direct
                    if i != neighbor
                ]
                p["pair_cues_within_19"] = [cue for cue in cues if abs(cue["offset"]) <= 19]
                p["pair_cues_in_paragraph"] = cues
            for i in nearest(names, site):
                if abs(i - site) > 19:
                    continue
                target = ab[NAMES[words[i]]] - adjusted(noun)
                options = [
                    dict(
                        **p,
                        neighbor_word=j + 1,
                        excluded_cue=j == i,
                        match=j != i and target > 0 and adjusted(words[j]) == target,
                    )
                    for p, j in zip(pairs, index)
                ]
                transfers.append(
                    dict(
                        **place,
                        cue=words[i],
                        cue_word=i + 1,
                        cue_offset=i - site,
                        bare=NAMES[words[i]],
                        letter_value=ab[NAMES[words[i]]],
                        target=target,
                        options=options,
                    )
                )

    targets = {88} | {row["target"] for row in transfers if row["target"] > 0}
    by_value = defaultdict(list)
    for word in sorted(word_docs):
        value = adjusted(word)
        if value in targets:
            by_value[value].append(word)
    doc_family = {pin: family(pin) for pins in word_docs.values() for pin in pins}
    for row in transfers:
        candidate_data = [
            dict(spelling=w, absent_from_work=row["pin"] not in word_docs[w])
            for w in by_value[row["target"]]
            if any(doc_family[pin] != row["family"] for pin in word_docs[w])
        ]
        for option in row["options"]:
            candidates = [
                candidate
                for candidate in candidate_data
                if candidate["spelling"] != option["neighbor"] and not option["excluded_cue"]
            ]
            option["alternative_count"] = len(candidates)
            option["alternative_four_letters"] = sum(len(t["spelling"]) == 4 for t in candidates)
            option["alternative_absent"] = sum(t["absent_from_work"] for t in candidates)
            option["alternative_four_letters_absent"] = sum(
                t["absent_from_work"] and len(t["spelling"]) == 4 for t in candidates
            )
            option["fi_available_for_muhammad"] = option["neighbor"] == "محمد" and any(
                t["spelling"] == "في" for t in candidates
            )
        row["cross_family_candidates"] = candidate_data
        if row["target"] == 88:
            row["frame_candidates_other_families"] = [
                word
                for word in by_value[88]
                if any(item["family"] != row["family"] for item in frame.get(word, ()))
            ]

    transfer_counts = {stream: {noun: Counter() for noun in NOUNS} for stream in STREAMS}
    for row in transfers:
        counter = transfer_counts[row["stream"]][row["noun"]]
        counter["cues"] += 1
        counter["nonpositive_targets"] += row["target"] <= 0
        counter["positive_targets_absent_in_corpus"] += (
            row["target"] > 0 and not by_value[row["target"]]
        )
        allowed = [p for p in row["options"] if not p["excluded_cue"]]
        counter["no_eligible_side"] += not allowed
        counter["excluded_cue_sides"] += len(row["options"]) - len(allowed)
        counter["eligible_side_tests"] += len(allowed)
        counter["matches"] += sum(p["match"] for p in allowed)
        counter["any_match"] += any(p["match"] for p in allowed)
        counter["both_match"] += sum(p["match"] for p in allowed) == 2
        counter["muhammad_sides"] += sum(p["neighbor"] == "محمد" for p in allowed)
        counter["fi_available_for_muhammad"] += sum(
            p["fi_available_for_muhammad"] for p in allowed
        )

    exact_or_unit = []
    for row in noun_rows:
        count = summary[row["stream"]][row["noun"]]
        count["occurrences"] += 1
        record = direct_in_record.get(row["pin"], [])
        row["record_has_cue"] = bool(record)
        row["noun_scope"] = (
            "within_19"
            if any(abs(c["noun_offset"]) <= 19 for c in row["cues"])
            else "paragraph"
            if row["cues"]
            else "record"
            if record
            else "absent"
        )
        count["noun_scope_" + row["noun_scope"]] += 1
        match_count = 0
        for p in row["pairs"]:
            if not p["eligible"]:
                continue
            count["pairs"] += 1
            match_count += p["adjusted"] == 500
            pair_scope = (
                "within_19"
                if p["pair_cues_within_19"]
                else "paragraph"
                if p["pair_cues_in_paragraph"]
                else "record"
                if len(record) > (p["neighbor"] in DIRECT)
                else "absent"
            )
            p["pair_scope"] = pair_scope
            for metric in ("raw", "adjusted"):
                value = p[metric]
                if abs(value - 500) <= 1:
                    count[f"{metric}_{value}"] += 1
                    count[f"{metric}_{value}_{pair_scope}"] += 1
            if abs(p["raw"] - 500) <= 1 or abs(p["adjusted"] - 500) <= 1:
                exact_or_unit.append(
                    dict(
                        **{
                            k: row[k]
                            for k in ("stream", "pin", "family", "paragraph", "word", "noun")
                        },
                        **p,
                    )
                )
        row["adjusted_500_sides"] = match_count
        count[f"adjusted_500_{match_count}_sides"] += 1

    return dict(
        checks=verify(),
        numbered_ids=sorted(letters),
        coverage=coverage,
        census=summary,
        occurrences=noun_rows,
        exact_or_one_unit=exact_or_unit,
        direct_cues_by_record={
            pin: direct_in_record[pin]
            for pin in sorted({row["pin"] for row in noun_rows})
            if pin in direct_in_record
        },
        triples=triples,
        transfer_counts=transfer_counts,
        transfers=transfers,
        swaps=diagnostics,
        value_88={
            stream: dict(
                types=sum(w in words for w in by_value[88]),
                tokens=sum(words[w] for w in by_value[88]),
                four_letter_types=sum(w in words and len(w) == 4 for w in by_value[88]),
                four_letter_tokens=sum(words[w] for w in by_value[88] if len(w) == 4),
                spellings={w: words[w] for w in by_value[88] if w in words},
            )
            for stream, words in vocab.items()
        },
        frame_successors={
            w: dict(adjusted=adjusted(w), length=len(w), occurrences=found)
            for w, found in sorted(frame.items())
        },
    )


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
