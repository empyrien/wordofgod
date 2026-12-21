"""Read only the preselected, widest book walks and matching controls."""

from volumes import documents, official, load, save
from language import packet, nearby
import sys


def main(src, folder, xhtml, work):
    D = documents(src, folder)
    D.update(official(xhtml))
    tables = load("volumes-records.json.gz")
    study = load("volume-neighbors.json")
    out = {}
    rows = []
    for name, books in tables.items():
        loc = {r["pin"]: r for b, c in books.items() for page, r in c if r}
        if not study[name]["walks"]:
            continue
        seq = study[name]["walks"][0]
        for side in (1, -1):
            key = name + "/" + str(side)
            w = []
            alt = []
            for k in seq:
                d = D[k]
                p, i = loc[k]["first"]
                word = d.word(p, i + side)
                if not word:
                    break
                w.append(word)
                alt.append(d.word(p, i + 2 * side) or d.word(p, i - side))
            out[key] = dict(path=seq, length=len(w), positions=[q[:-1] for q in w])
            if len(w) < 6:
                continue
            base = w[:6]
            control = alt[:6]
            if not all(control):
                tag = "reversed"
                control = base[::-1]
            else:
                tag = "neighbor"
            for role, trial in [
                ("ordered", base),
                ("shuffled", [base[i - 1] for i in (3, 1, 5, 2, 6, 4)]),
                (tag, control),
                ("prose", nearby(D, base, 6)),
            ]:
                rows.append((key, role, trial))
    print({k: v["length"] for k, v in out.items()}, len(rows))
    save(
        "volume-read.json", dict(series=out, blind=packet(work, "vread", rows, 471082))
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
