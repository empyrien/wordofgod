"""Score calls against following words, then diagnose any actual contacts, including unsupported ones."""

import sys, json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from other_balance_calls import HALVES, LABELS, rows
from number_lookup import write
from positions import val

LOCK = "4b95cfa8a9a9a96e38f4c89397a777fc780499e200cc3ca8dce7790a274d8446"


def source(cls, folder, lock):
    assert sha256(Path(lock).read_bytes()).hexdigest() == LOCK
    expected = json.loads(Path(lock).read_bytes())["files"][cls]
    path = Path(folder)
    cases = path / (cls + ".calls")
    forms = path / (cls + ".lexicon")
    assert sha256(forms.read_bytes()).hexdigest() == expected["source_sha256"]
    assert sha256(cases.read_bytes()).hexdigest() == expected["order_sha256"]
    labels = [None]
    docs = [set()]
    for line in forms.read_text(encoding="utf8").splitlines():
        i, txt, records = line.split("\t")
        assert len(labels) == int(i)
        labels.append(tuple(txt.split()))
        docs.append(set(records.split(",")))
    return labels, docs, cases


def score(cls, paths, folder, lock, proof):
    forms, docs, file = source(cls, folder, lock)
    ids = {t: i for i, t in enumerate(forms)}
    unique = defaultdict(set)
    success = defaultdict(dict)
    counters = defaultdict(Counter)
    contacts = defaultdict(Counter)
    different = defaultdict(lambda: defaultdict(set))
    examples = defaultdict(dict)
    tests = []
    analyzed = 0

    def record(scope, tag, x, y, place):
        contacts[scope][tag] += 1
        if tag != "windows":
            different[scope][tag].add((x, y))
        if tag in ("both", "both3", "reprise_with_word") and (x, y) not in examples[tag]:
            examples[tag][x, y] = place
            if proof:
                print(cls, scope, tag, *place, " ".join(x), "|", " ".join(y), file=proof)

    with file.open(encoding="utf8") as f:
        for k, n, w in rows(cls, *paths):
            length = list(map(len, w))
            numbers = list(map(val, w))
            for j in range(len(w) - 7):
                left = sum(length[j : j + 4])
                right = sum(length[j + 4 : j + 8])
                if left == 19:
                    x = w[j : j + 4]
                    if x in ids:
                        cols = next(f).split()
                        assert [k, str(n), str(j + 1), str(ids[x])] == cols[:4]
                        analyzed += 1
                        y = w[j + 4 : j + 8]
                        got = ids.get(y)
                        for label, a in zip(LABELS, map(int, cols[4:])):
                            if a <= 0:
                                continue
                            key = ids[x], a
                            unique[label].add(key)
                            st = counters[label]
                            st["forecasts"] += 1
                            answer = got == a
                            separate = bool(docs[a] - docs[ids[x]])
                            exclusive = bool(docs[a].isdisjoint(docs[ids[x]]))
                            st["support_other_than_first"] += int(separate)
                            st["no_shared_record"] += int(exclusive)
                            st["same_shape"] += int(right == 19 and x != y and y not in HALVES)
                            st["word_opportunity"] += int(
                                right == 19 and x != y and y not in HALVES and x[2] == y[2]
                            )
                            if answer:
                                st["right"] += 1
                                st["right_separate_support"] += int(separate)
                                success[label].setdefault(key, [k, n, j + 1, *key, separate])
                                if proof:
                                    print(
                                        "correct",
                                        cls,
                                        label,
                                        k,
                                        n,
                                        j + 1,
                                        " ".join(x),
                                        "|",
                                        " ".join(y),
                                        file=proof,
                                    )
                            if label == "both_rules":
                                tests.append([k, n, j + 1, *key, answer])
                                if proof:
                                    print(
                                        "double_call",
                                        k,
                                        n,
                                        j + 1,
                                        " ".join(x),
                                        "->",
                                        " ".join(forms[a]),
                                        "saw",
                                        " ".join(y),
                                        file=proof,
                                    )
                v = numbers[j : j + 8]
                if min(v) <= 0:
                    continue
                x = w[j : j + 4]
                y = w[j + 4 : j + 8]
                if x in HALVES or y in HALVES or x == y:
                    continue
                flags = ["windows"]
                same = x[2] == y[2]
                delta = sum(v[4:]) - sum(v[:4])
                arithmetic = delta == 2 * (v[0] + v[1])
                if same:
                    flags.append("word")
                    if x[2].startswith("و") and len(x[2]) > 1 and x[2][1:] == y[0]:
                        flags.append("reprise_with_word")
                if arithmetic:
                    flags.append("arithmetic")
                    if same:
                        flags.append("both")
                if left == right == 17 and same and delta == 3 * sum(v[:3]):
                    flags.append("both3")
                scopes = ["free"]
                if 16 <= left <= 22 and 16 <= right <= 22:
                    scopes.append("range")
                    if left == right:
                        scopes.append("same_length")
                        if left in (17, 19):
                            scopes.append(str(left))
                place = [k, n, j + 1, left, right]
                for scope in scopes:
                    for tag in flags:
                        record(scope, tag, x, y, place)
        assert f.readline() == ""
    return dict(
        inputs=analyzed,
        predictions={
            k: dict(
                counters[k],
                unique=len(unique[k]),
                distinct_right=len(success[k]),
                witnesses=list(success[k].values()),
            )
            for k in LABELS
        },
        both_calls=tests,
        descriptive={
            s: dict(occurrences=contacts[s], distinct={k: len(v) for k, v in tags.items()})
            for s, tags in different.items()
        },
        locations={k: list(v.values()) for k, v in examples.items()},
    )


def run(paths, folder, lock, proof):
    return dict(
        lock=LOCK,
        scores={k: score(k, paths, folder, lock, proof) for k in ["BH", "BB", "AB", "IT"]},
    )


if __name__ == "__main__":
    proof = open(sys.argv[7], "w", encoding="utf8") if len(sys.argv) > 7 else None
    write(run(sys.argv[1:4], sys.argv[4], sys.argv[5], proof), sys.argv[6])
    if proof:
        proof.close()
