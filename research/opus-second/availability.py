"""Keep the original packets frozen. Withhold all overlaps from the second invitation."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path

from corpus import read_json, write, write_json
from inventory import normalize


def inventories(card):
    orders = [q["text"] for q in card["orders"]]
    target = card["normalized"] + " " + card["next"].get("normalized", "")
    displayed = orders[0] + " " + card["next"].get("text", "")
    versions = orders + [card["typed"], card["normalized"], target, displayed]
    if "next_best" in card:
        versions.extend(card["next_best"][field] for field in ("normalized", "text"))
    bags, spans = set(), set()
    for text in versions:
        for words in (tuple(text.split()), tuple(normalize(text).replace("ة", "ه").split())):
            if words:
                bags.add(tuple(sorted(words)))
                spans.update(words[i:i + 8] for i in range(len(words) - 7))
    return bags, spans


def signature(path):
    return sha256(path.read_bytes()).hexdigest()


def missing(root, status):
    return [dict(id=card["name"], state=status) for card in read_json(root / "packet/key/sets.json")]


def separate(run, followup, out):
    if out.exists():
        raise SystemExit("Use an unused destination")
    pin = {r[0]: r[1] for r in read_json(run / "panels/searched/records.json")}
    families, bags, spans = set(), set(), set()
    frames = {}
    for tag, base in (("primary", run), ("followup", followup)):
        frames[tag] = {f: signature(base / "packet" / f) for f in
                       ("reader-1.tsv", "reader-2.tsv", "key/items.json", "key/sets.json", "instructions.md")}
    for card in read_json(run / "packet/key/sets.json"):
        families.add(pin[card["from"]["pin"]])
        have, seq = inventories(card)
        bags.update(have)
        spans.update(seq)
    keep, omitted = {}, {}
    for card in read_json(followup / "packet/key/sets.json"):
        reasons = []
        if pin[card["from"]["pin"]] in families:
            reasons.append("family")
        have, seq = inventories(card)
        if bags & have:
            reasons.append("bag")
        if spans & seq:
            reasons.append("eight words")
        if reasons:
            omitted[card["name"]] = reasons
        else:
            keep[card["name"]] = card
    key = read_json(followup / "packet/key/items.json")
    ids = {}
    for reader, entries in key.items():
        ids[reader] = {label: pair for label, pair in entries.items() if pair[0] in keep}
        text = (followup / "packet" / f"reader-{reader}.tsv").read_text(encoding="utf-8")
        lines = text.splitlines(keepends=True)
        assert len(lines) == len(entries) + 1
        offered = lines[:1] + [line for line in lines[1:] if line.split("\t")[0] in ids[reader]]
        assert len(offered) == len(ids[reader]) + 1
        for label, excerpt, *_ in list(csv.reader(io.StringIO("".join(offered)), delimiter="\t"))[1:]:
            name, order = ids[reader][label]
            assert excerpt == keep[name]["orders"][order]["text"]
        write(out / f"packet/reader-{reader}.tsv", "".join(offered))
    write(out / "packet/instructions.md", (followup / "packet/instructions.md").read_bytes())
    write_json(out / "packet/key/items.json", ids)
    write_json(out / "packet/key/sets.json", list(keep.values()))
    write_json(out / "frozen.json", read_json(followup / "frozen.json"))
    write_json(out / "availability.json",
               dict(input=frames, primary=missing(run, "no usable ratings received"),
                    withheld=omitted, offered=list(keep)))
    print("Withheld", len(omitted), "sets. Offered", len(keep), "sets", dict(Counter(s["kind"] for s in keep.values())))


def closed(run, extra, invitations):
    """Only inspect items after the descriptive readings have concluded."""
    if not __debug__:
        raise SystemExit("Enable assertions for the packet checks")
    news = read_json(invitations / "availability.json")
    for tag, base in (("primary", run), ("followup", extra)):
        for name, value in news["input"][tag].items():
            assert signature(base / "packet" / name) == value
    primary = {q["name"] for q in read_json(run / "packet/key/sets.json")}
    assert primary == {q["id"] for q in news["primary"] if q["state"] == "no usable ratings received"}
    assert set(news["offered"]).isdisjoint(news["withheld"])
    assert set(news["offered"]) | set(news["withheld"]) == {
        q["name"] for q in read_json(extra / "packet/key/sets.json")}
    completed = invitations / "packet/verdict.json"
    if completed.exists():
        judged = read_json(completed)["sets"]
        assert set(judged) == set(news["offered"])
        return judged, news["withheld"]
    local = Path(__file__).resolve().parent / "readings/followup/missing.json"
    if not local.exists():
        raise SystemExit("Follow-up still open")
    receipt = read_json(local)
    assert receipt["state"] == "incomplete assessment"
    for r in ("1", "2"):
        assert receipt["sheets"][r] == signature(invitations / f"packet/reader-{r}.tsv")
    return {}, news["withheld"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("followup", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    separate(args.run, args.followup, args.out)
