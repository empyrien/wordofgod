"""Score the second batch and list every silent tablet with a naming heading, from both batches.

python3 score2.py

Reads pilot-2.csv, places-2.csv, readings-2.json, key-2.json, compared-2.json (the comparison by reading, made with the key open), rest.csv
and results.csv of the first batch. Writes results-2.csv, results-2.json and named.csv. Follows plan-2.md. Pilot tablets are counted apart,
because the volumes were chosen by them.
"""
import csv, json, math, random, sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from score import C, HERE, NAMING, ROUNDS, SEED, check

READ = ["inba_v019", "inba_v018", "inba_v036"]                       # read in step 2, the last one not to its end
SOMEONE = {"person", "letters", "group"}
VIEWER, PI = "https://afnanlibrary.org/d/{}/?page={}", "https://portlandiator.github.io/PI_browser/?id={}&lang=original"


def rows_of(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)


def wilson(k, n, z=1.959964):
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return [round(max(0, m - h), 3), round(min(1, m + h), 3)]


def exact(k, n):
    """Clopper-Pearson 95% interval, by bisection."""
    tail = lambda p, lo, hi: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(lo, hi + 1))
    def solve(f):
        a, b = 0.0, 1.0
        for _ in range(60):
            m = (a + b) / 2
            a, b = (m, b) if f(m) else (a, m)
        return a
    return [0.0 if k == 0 else round(solve(lambda p: tail(p, k, n) < .025), 3), 1.0 if k == n else round(solve(lambda p: tail(p, 0, k) > .025), 3)]


def share(rows):
    seen = [r for r in rows if r["found"] == "yes"]
    k = sum(r["naming"] for r in seen)
    return dict(tablets=len(rows), found=len(seen), naming=k, names_someone=sum(r["class"] in SOMEONE for r in seen),
                share=round(k / len(seen), 3) if seen else None, wilson_95=wilson(k, len(seen)), classes=dict(sorted(Counter(r["class"] for r in seen).items())))


def program(rows):
    comparable = [r for r in rows if r["heading_names"] and r["catalogue_names"]]
    count = lambda names: sum(bool(set(r["heading_names"].split()) & set(n.split())) for r, n in zip(comparable, names))
    names, rng = [r["catalogue_names"] for r in comparable], random.Random(SEED)
    sims = [count(rng.sample(names, len(names))) for _ in range(ROUNDS)]
    return dict(comparable=len(names), sharing=count(names), not_sharing=[r["place"] for r in comparable if not set(r["heading_names"].split()) & set(r["catalogue_names"].split())],
                dealt_out_mean=round(sum(sims) / ROUNDS, 2), p=round((1 + sum(s >= count(names) for s in sims)) / (ROUNDS + 1), 5))


def main():
    load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
    read, key, judged = {r["place"]: r for r in load("readings-2.json")["readings"]}, {k["place"]: k for k in load("key-2.json")}, load("compared-2.json")
    verdict, rows = {v["place"]: v for v in judged["verdicts"]}, []
    for p in rows_of("pilot-2.csv") + rows_of("places-2.csv"):
        if p["place"] not in read:
            continue
        r, k = read[p["place"]], key[p["place"]]
        words, who = check.tokens(r["heading"]), C.K.recipient(k["recipient"]) if k["recipient"] else None
        rows.append(dict(place=p["place"], pin=p["pin"], kind=k["kind"], pilot=int(p["pilot"]), volume=p["volume"], linked_page=p["page"], shelfmark=p["shelfmark"],
                         found=r["found"], scan=r["scan"] or "", leaf=r["leaf"] or "", heading=r["heading"], **{"class": r["class"]}, certainty=r["certainty"],
                         naming=int(r["class"] in NAMING), catalogue_recipient=k["recipient"], catalogue_title=k["title"],
                         heading_names=" ".join(sorted(check.names(words))) if words else "",
                         catalogue_names=" ".join(sorted(C.K.norm(n) for n in who[0])) if who else "",
                         verdict=verdict.get(p["place"], {}).get("verdict", ""), note=r["note"]))
    write("results-2.csv", rows)
    step2 = [r for r in rows if r["place"][0] == "d"]
    kind = lambda rs, k: [r for r in rs if r["kind"] == k]
    silent, control = kind(rows, "silent"), kind(rows, "control")
    named_controls = [r for r in control if r["naming"]]
    assert {r["place"] for r in named_controls} == set(verdict), "every naming control needs a verdict"
    out = dict(page_views=load("readings-2.json")["page_views"], silent_all=share(silent), control_all=share(control))
    out["step_2"] = {k: share(kind(step2, k)) for k in ("silent", "control")}
    out["pilot_tablets"] = share([r for r in rows if r["pilot"]])
    out["other_tablets_on_pilot_pages"] = {k: share([r for r in kind(rows, k) if r["place"][0] == "p" and not r["pilot"]]) for k in ("silent", "control")}
    order = list(dict.fromkeys(r["volume"] for r in rows))
    out["by_volume"] = {v: {k: {x: y for x, y in share([r for r in kind(rows, k) if r["volume"] == v]).items() if x != "classes"} for k in ("silent", "control")} for v in order}
    # agreement at controls
    def reading(rs):
        c = Counter(verdict[r["place"]]["verdict"] for r in rs)
        good, n = c["same"] + c["partly"], c["same"] + c["partly"] + c["different"]
        weak = sum(verdict[r["place"]].get("reason", "").startswith("Weak") for r in rs)
        return dict(**c, different=c["different"], weak=weak, agree=[good, n], exact_95=exact(good, n), if_weak_counts_as_different=[good - weak, n], exact_95_then=exact(good - weak, n))
    out["agreement_by_reading"] = dict(all=reading(named_controls), step_2_only=reading([r for r in named_controls if r in step2]))
    out["agreement_by_program"] = dict(all=program(control), step_2_only=program(kind(step2, "control")))
    # silent against control in step 2, labels shuffled within each page
    pages = defaultdict(list)
    for r in step2:
        if r["found"] == "yes":
            pages[r["volume"], int(r["linked_page"])].append((r["kind"] == "silent", r["naming"]))
    def gap(groups):
        s = [n for g in groups for k, n in g if k]; c = [n for g in groups for k, n in g if not k]
        return sum(s) / len(s) - sum(c) / len(c)
    groups, rng, far = [pages[p] for p in sorted(pages)], random.Random(SEED), 0
    seen_gap = gap(groups)
    for _ in range(ROUNDS):
        mixed = []
        for g in groups:
            labels = [k for k, _ in g]; rng.shuffle(labels)
            mixed.append(list(zip(labels, [n for _, n in g])))
        far += abs(gap(mixed)) >= abs(seen_gap) - 1e-12
    out["silent_minus_control"] = dict(difference=round(seen_gap, 3), p_two_sided=round((1 + far) / (ROUNDS + 1), 5), rounds=ROUNDS, seed=SEED,
                                       pages=len(groups), pages_with_both_kinds=sum(len({k for k, _ in g}) == 2 for g in groups))
    # the rest of the 768
    s2, rest = out["step_2"], rows_of("rest.csv")
    ratio = s2["silent"]["share"] / s2["control"]["share"]
    pilot = {v: share([r for r in rows if r["volume"] == v and r["pilot"]]) for v in order}
    rate = {v: out["by_volume"][v]["silent"]["share"] if v in READ else pilot[v]["share"] * ratio for v in order}
    rate["inba_v092-dark"] = 0.0
    unread = [r["volumes"].split() for r in rest if not r["read_in"]]
    known, unknown = [vs for vs in unread if any(v in rate for v in vs)], [vs for vs in unread if not any(v in rate for v in vs)]
    typical = sum(p["naming"] for p in pilot.values()) / sum(p["found"] for p in pilot.values()) * ratio
    out["rest"] = dict(silent_tablets_with_a_page=len(rest), read=dict(Counter(r["read_in"] for r in rest if r["read_in"])), not_read=len(unread),
                       ratio_silent_to_control=round(ratio, 3), rate_by_volume={v: round(x, 4) for v, x in rate.items()},
                       with_a_tested_volume=len(known), expected_there=round(sum(max(rate[v] for v in vs if v in rate) for vs in known), 1),
                       with_no_tested_volume=len(unknown), typical_rate=round(typical, 4), expected_there_at_the_typical_rate=round(typical * len(unknown), 1))
    # both batches together: descriptive, because the volumes were not drawn at random
    first = [dict(r, naming=int(r["naming"])) for r in rows_of("results.csv")]
    out["both_batches"] = {k: share(kind(rows + first, k)) for k in ("silent", "control")}
    out["both_batches"]["share_of_the_768_read_here"] = round(out["both_batches"]["silent"]["tablets"] / len(rest), 3)
    out["both_batches"]["share_read_with_the_earlier_study"] = round(sum(bool(r["read_in"]) for r in rest) / len(rest), 3)
    a = out["agreement_by_program"]["step_2_only"]
    out["predictions"] = {
        "1 at least 7 of 21 volumes reach a pilot share of one in three": [sum(p["names_someone"] * 3 >= p["found"] for p in pilot.values()), len(pilot)],
        "2 in step 2 fewer than one in four silent tablets, but at least one in twenty": .05 <= s2["silent"]["share"] < .25,
        "3 at least half of the controls in step 2": s2["control"]["naming"] * 2 >= s2["control"]["found"],
        "4 by program at least four in five comparable controls share a name": a["sharing"] * 5 >= a["comparable"] * 4,
        "5 lower for silent tablets, p below 0.05": seen_gap < 0 and out["silent_minus_control"]["p_two_sided"] < .05}
    (HERE / "results-2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # the list of named silent tablets, both batches
    said, listed = {n["pin"]: n for n in judged["named"]}, []
    for r in [dict(r, leaf="20") for r in rows_of("results.csv") if r["kind"] == "silent" and r["naming"] == "1"] + [r for r in silent if r["naming"]]:
        n = said[r["pin"]]
        listed.append(dict(tablet=r["pin"], tablet_link=PI.format(r["pin"]), volume="INBA " + str(int(r["volume"][6:9])), leaf=r["leaf"], scan=r["scan"], page_link=VIEWER.format(r["volume"], r["scan"]),
                           heading=r["heading"], english=n["english"], gives=n["gives"], confidence=r["certainty"], remark=n["remark"], other_copies=n["other_copies"],
                           possible_match_suggestion=n["possible_match"], read_by="language model, not checked by a person"))
    listed.sort(key=lambda r: (r["gives"] != "person", {"clear": 0, "likely": 1, "guess": 2}[r["confidence"]], r["tablet"]))
    assert {r["tablet"] for r in listed} == set(said)
    write("named.csv", listed)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
