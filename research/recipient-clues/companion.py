"""Same person or only the same name? Find, for a tablet, the attributed tablet that greets the most of the same people,
and ask whether its catalogue Recipient is the same full string.

python3 companion.py COLLECTION dev|test

dev: targets and pool are the development half. test: targets are the held-out half, the pool is every attributed tablet.
Writes companion-dev.json or companion-test.json and the matching .csv. The greeting list is name-code/companion.py's
`greeted`, borrowed without running that script.
"""
import csv, importlib.util, json, random, sys
sys.dont_write_bytecode = True
import clues as C

NC = C.HERE.parent / "name-code"
spec = importlib.util.spec_from_file_location("name_code", NC / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
G = C.borrow(NC / "companion.py", {"greeted", "EXTRA"}, {"X": X})
MIN_SHARED = 2


def greeted(t):
    """People greeted with «يا», as name-code finds them, without the names of God of clues.GOD («يا محبوب», «يا مالك»)."""
    return set(G["greeted"](X.tokens("\n\n".join(t["raw"]).encode("utf-8")))) - C.GOD


def bare(field):
    """Secondary, descriptive: the Recipient string without «et al» and without anything in brackets."""
    return " ".join(C.re.sub(r"\([^)]*\)|\bet al\b", " ", field).split()).lower()


def opening(t):
    return tuple(w for p in t["paras"] for w in p)[:30]


def nearest(t, g, pool):
    """The pool tablet with the most greeted names in common (at least two). Ties: the shorter greeting list, then the lower number.
    A tablet with the same first 30 words is the same text and is skipped."""
    best = None
    for u in pool:
        if u["pin"] == t["pin"] or u["open"] == opening(t):
            continue
        n = len(g & u["greeted"])
        if n >= MIN_SHARED:
            key = (-n, len(u["greeted"]), u["pin"])
            if best is None or key < best[0]:
                best = (key, u, n)
    return (best[1], best[2]) if best else (None, 0)


def pool_of(folder, halves):
    out = []
    for h in halves:
        for t in C.tablets(folder, h):
            g = greeted(t)
            if len(g) >= MIN_SHARED:
                out.append(dict(pin=t["pin"], recipient=t["row"]["Recipient"].strip(), names=t["names"], greeted=g, open=opening(t)))
    return out


def main(folder, half):
    pool = pool_of(folder, ["dev"] if half == "dev" else ["dev", "test"])
    targets = [u for u in pool if C.part(u["pin"]) == half]
    rows = []
    for t in targets:
        u, n = nearest(dict(pin=t["pin"], paras=[list(t["open"])]), t["greeted"], pool)
        if u:
            rows.append(dict(pin=t["pin"], recipient=t["recipient"], nearest=u["pin"], nearest_recipient=u["recipient"], shared=n,
                             same_recipient=int(u["recipient"] == t["recipient"]),
                             same_names=int(tuple(u["names"]) == tuple(t["names"])),
                             same_without_et_al=int(bare(u["recipient"]) == bare(t["recipient"])),
                             greeted=" | ".join(sorted(t["greeted"])), shared_names=" | ".join(sorted(t["greeted"] & u["greeted"]))))
    seen = sum(r["same_recipient"] for r in rows)
    rng, deck, null = random.Random(C.SEED), [r["nearest_recipient"] for r in rows], []
    for _ in range(C.SHUFFLES):
        rng.shuffle(deck)
        null.append(sum(a == r["recipient"] for a, r in zip(deck, rows)))
    mean = sum(null) / len(null) if rows else 0
    out = dict(half=half, pool=len(pool), targets_with_two_greeted=len(targets), targets_with_a_neighbour=len(rows),
               same_recipient=seen, accuracy=round(seen / len(rows), 4) if rows else None,
               same_given_names=sum(r["same_names"] for r in rows),
               same_without_et_al=sum(r["same_without_et_al"] for r in rows),
               shuffled_mean=round(mean, 2), shuffled_accuracy=round(mean / len(rows), 4) if rows else None,
               p=(1 + sum(v >= seen for v in null)) / (len(null) + 1),
               by_shared={k: dict(n=len(s := [r for r in rows if min(r["shared"], 4) == k]), same=sum(r["same_recipient"] for r in s))
                          for k in (2, 3, 4)})
    # Fixed in the protocol: it works if at least 30 tablets have a neighbour, p <= .01, at least twice the shuffled mean,
    # and at least one neighbour in four has the same Recipient. Otherwise the columns would mislead more than they help.
    out["works"] = bool(len(rows) >= 30 and out["p"] <= .01 and seen >= 2 * mean and seen >= .25 * len(rows))
    (C.HERE / f"companion-{half}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(C.HERE / f"companion-{half}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]) if rows else ["pin"], lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
