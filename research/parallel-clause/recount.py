import csv
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(sys.argv[1])
PANELS = ("P1", "P2")
CONDITIONS = ("local", "real", "borrowed")


def csv_rows(relative_path):
    with (ROOT / relative_path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def normalize(word):
    composed = unicodedata.normalize("NFC", word.strip()).translate(
        str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ـ": None})
    )
    return "".join(
        char for char in composed if not unicodedata.category(char).startswith("M")
    )


def panel(reader):
    return PANELS[(int(reader[1:]) - 1) // 3]


def count_summary(items):
    return ",".join(f"{key}:{value}" for key, value in sorted(Counter(items).items()))


screen = {row["id"]: row for row in csv_rows("screen.csv")}
sites = {site for site, row in screen.items() if row["status"] == "paired"}
answers = json.loads((ROOT / "answers.json").read_text(encoding="utf-8"))
pairs = defaultdict(set)
for site in sites:
    pairs[screen[site]["pair"]].add(site)

assert set(answers) == sites
assert len({site.split("/")[0] for site in sites}) == len(sites)
for members in pairs.values():
    assert len(members) == 2
    assert (
        len({(screen[site]["suffix"], screen[site]["free"]) for site in members}) == 1
    )

packets = defaultdict(dict)
for entry in csv_rows("packets.csv"):
    reader, code = entry["reader"], entry["code"]
    assert code not in packets[reader]
    packets[reader][code] = entry

mapped = {}
for reader, entries in packets.items():
    map_by_site = {}
    votes = csv_rows(f"votes/{reader}.csv")
    assert len(votes) == len(entries) == len({vote["code"] for vote in votes})
    assert {vote["code"] for vote in votes} == set(entries)
    for vote in votes:
        entry = entries[vote["code"]]
        assert entry["id"] not in map_by_site
        map_by_site[entry["id"]] = entry | vote
    assert sites <= set(map_by_site)
    assert set(map_by_site) - sites == (
        {f"check{i}" for i in range(1, 5)} if reader.startswith("R") else set()
    )
    mapped[reader] = map_by_site

ratings = defaultdict(dict)
conditions_by_reader = {}
for reader in sorted(mapped):
    if not reader.startswith("R"):
        continue
    conditions_by_reader[reader] = {}
    for pair, members in pairs.items():
        assigned = {mapped[reader][site]["condition"] for site in members}
        assert len(assigned) == 1
        conditions_by_reader[reader][pair] = next(iter(assigned))
    for site in sites:
        row = mapped[reader][site]
        key = (site, panel(reader))
        assert row["condition"] not in ratings[key]
        ratings[key][row["condition"]] = row

for by_condition in ratings.values():
    assert set(by_condition) == set(CONDITIONS)
assert len(ratings) == len(sites) * 2

references = {}
classes = {site: mapped["C"][site]["class"] for site in sites}
finite_states = Counter()
for site in sites:
    left, right = (mapped[reader][site] for reader in ("G1", "G2"))
    if left["finite"] == right["finite"] == "V":
        if left["role"] == right["role"] and left["role"] in ("S", "O"):
            references[site] = left["role"]
            finite_states["agreed"] += 1
        else:
            finite_states["unresolved"] += 1
    else:
        finite_states["nonfinite_or_disputed"] += 1


def role_hit(site, row):
    return row["role"] == references[site]


def exact_hit(site, row):
    return normalize(row["guess"]) == normalize(answers[site])


def record(subset, panels, condition):
    rows = [(site, ratings[site, p][condition]) for site in subset for p in panels]
    role = sum(role_hit(site, row) for site, row in rows)
    abstain = sum(row["role"] not in ("S", "O") for _, row in rows)
    exact = sum(exact_hit(site, row) for site, row in rows)
    word_abstain = sum(row["guess"] in ("", "?") for _, row in rows)
    return f"{role}/{len(rows) - role - abstain}/{abstain};{exact}/{len(rows) - exact - word_abstain}/{word_abstain}"


def tail(differences):
    sums = Counter({0: 1})
    for diff in differences:
        expanded = Counter()
        for total, multiplicity in sums.items():
            expanded[total + diff] += multiplicity
            expanded[total - diff] += multiplicity
        sums = expanded
    observed = sum(differences)
    numerator = sum(
        multiplicity for total, multiplicity in sums.items() if total >= observed
    )
    denominator = 2 ** len(differences)
    return f"{numerator}/{denominator}={numerator / denominator:.6f}"


def compare(subset, panels, control, hit):
    trial_differences = []
    cluster_differences = defaultdict(int)
    for site in subset:
        for p in panels:
            real = hit(site, ratings[site, p]["real"])
            other = hit(site, ratings[site, p][control])
            difference = int(real) - int(other)
            trial_differences.append(difference)
            cluster_differences[screen[site]["pair"], p] += difference
    frequency = Counter(trial_differences)
    cluster_frequency = Counter(
        (difference > 0) - (difference < 0)
        for difference in cluster_differences.values()
    )
    return (
        f"site/panel {frequency[1]}/{frequency[-1]}/{frequency[0]} "
        f"pair/panel {cluster_frequency[1]}/{cluster_frequency[-1]}/{cluster_frequency[0]} "
        f"delta {sum(trial_differences):+d} tail {tail(cluster_differences.values())}"
    )


def ta_row(subset, panels, condition=None, baseline=None):
    actual_and_calls = []
    for site in subset:
        for p in panels:
            actual = answers[site].endswith("ت")
            suffix_k = screen[site]["suffix"] == "ك"
            if baseline == "suffix":
                prediction = suffix_k
            elif baseline == "never":
                prediction = False
            elif baseline == "agreed role":
                prediction = suffix_k and references[site] == "O"
            else:
                prediction_role = ratings[site, p][condition]["role"]
                prediction = suffix_k and prediction_role == "O"
                if prediction_role not in ("S", "O"):
                    prediction = None
            actual_and_calls.append((actual, prediction))
    n = len(actual_and_calls)
    positives = sum(prediction is True for _, prediction in actual_and_calls)
    false_pos = sum(
        not actual and prediction is True for actual, prediction in actual_and_calls
    )
    false_neg = sum(
        actual and prediction is not True for actual, prediction in actual_and_calls
    )
    unknown = sum(prediction is None for _, prediction in actual_and_calls)
    correct = sum(actual == prediction for actual, prediction in actual_and_calls)
    return f"{correct}/{n} correct, {positives} calls, {false_pos} FP, {false_neg} FN, {unknown} unknown"


subsets = {"all": set(references)}
subsets["address"] = {site for site in references if screen[site]["address"] == "1"}
subsets.update(
    {kind: {site for site in references if classes[site] == kind} for kind in "FENU"}
)
subsets.update(
    {role: {site for site in references if references[site] == role} for role in "SO"}
)

print(
    "screen",
    count_summary(row["status"] for row in screen.values()),
    "pairs",
    len(pairs),
)
print(
    "paired screen",
    " ".join(
        f"{field}[{count_summary(screen[site][field] for site in sites)}]"
        for field in ("group", "suffix", "free", "address", "echo", "prep")
    ),
)
print(
    "within-pair mismatches",
    " ".join(
        f"{field}:{sum(len({screen[site][field] for site in pair}) != 1 for pair in pairs.values())}"
        for field in ("group", "suffix", "free", "address", "echo", "prep")
    ),
)
print(
    "mapped",
    " ".join(f"{reader}:{len(rows)}" for reader, rows in sorted(mapped.items())),
)
print("references", finite_states, "classes all", count_summary(classes.values()))
print(
    "reference combinations",
    count_summary(
        "/".join(
            mapped[reader][site]["finite"] + mapped[reader][site]["role"]
            for reader in ("G1", "G2")
        )
        for site in sites
    ),
)
for pair in sorted(pairs, key=int):
    reader_orders = [
        tuple(conditions_by_reader[f"R{i}"][pair] for i in nums)
        for nums in ((1, 2, 3), (4, 5, 6))
    ]
    assert all(set(order) == set(CONDITIONS) for order in reader_orders)
print(
    "aligned panel position identical across all conditions",
    sum(
        all(
            conditions_by_reader[f"R{i}"][pair]
            == conditions_by_reader[f"R{i + 3}"][pair]
            for i in (1, 2, 3)
        )
        for pair in pairs
    ),
)
for reader, assigned in conditions_by_reader.items():
    checks = [row for site, row in mapped[reader].items() if site.startswith("check")]
    recognition = count_summary(
        row["recognized"] for row in mapped[reader].values() if row["id"] in sites
    )
    print(
        reader,
        "pair counts",
        count_summary(assigned.values()),
        "recognition",
        recognition,
        "checks",
        " ".join(
            f"{row['id']}:{row['role']}/{normalize(row['guess'])}"
            for row in sorted(checks, key=lambda row: row["id"])
        ),
    )
print("role hit/wrong/unknown; word hit/wrong/unknown in order local real borrowed")
for name, subset in subsets.items():
    used_pairs = len({screen[site]["pair"] for site in subset})
    print(
        name,
        len(subset),
        "sites",
        used_pairs,
        "pairs",
        "roles",
        count_summary(references[s] for s in subset),
        "group",
        count_summary(screen[s]["group"] for s in subset),
        "suffix/role",
        count_summary(screen[s]["suffix"] + references[s] for s in subset),
        "target ت",
        sum(answers[site].endswith("ت") for site in subset),
    )
    for panels in (PANELS, ("P1",), ("P2",)):
        print(
            " ",
            "+".join(panels),
            *(record(subset, panels, condition) for condition in CONDITIONS),
        )
    if name in ("F", "all", "address"):
        for control in ("local", "borrowed"):
            print(" ", control, "role", compare(subset, PANELS, control, role_hit))
            print(" ", control, "word", compare(subset, PANELS, control, exact_hit))
        for condition in CONDITIONS:
            print(" ", "ت", condition, ta_row(subset, PANELS, condition))
        for baseline in ("suffix", "never", "agreed role"):
            print(" ", "ت", baseline, ta_row(subset, PANELS, baseline=baseline))

print("F site evidence")
for site in sorted(subsets["F"]):
    print(
        site,
        screen[site]["pair"],
        screen[site]["group"],
        answers[site],
        references[site],
    )
    for p in PANELS:
        for condition in CONDITIONS:
            vote = ratings[site, p][condition]
            print(" ", p, condition, vote["reader"], vote["role"], vote["guess"])
print(
    "exact across all 32 sites, local real borrowed",
    *(
        sum(
            exact_hit(site, ratings[site, p][condition])
            for site in sites
            for p in PANELS
        )
        for condition in CONDITIONS
    ),
)

for site in sorted(site for site in sites if answers[site].endswith("ت")):
    print("actual ت", site, answers[site], references.get(site), screen[site]["suffix"])
    for p in PANELS:
        print(
            " ",
            p,
            *(
                f"{ratings[site, p][condition]['role']}/{ratings[site, p][condition]['guess']}"
                for condition in CONDITIONS
            ),
        )
