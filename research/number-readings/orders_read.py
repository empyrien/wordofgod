"""Collect the prior independent grades. Select a separate grammar review by digest."""
from collections import Counter
from pathlib import Path
import sys
from after import save, h, listnums, phrase, load
from first_grade import graded
from lists import texts
from land_finish import ASK


def score(folder, out):
    out.mkdir()
    coverage, results, summaries = [], [], []
    for n in (7, 9):
        c, rows = graded("open", "orders", folder/str(n))
        coverage += c
        for r in rows:
            assert int(r["votes"]) == 2 and r["reader1"] != r["reader2"]
            r["decision"] = r["whole1"] + r["whole2"]
            results.append(r)
        for kind in ("order", "mix", "plain", "shuffle"):
            panel = [r for r in rows if r["arm"] == kind]
            assert len(panel) == len({r["digest"] for r in panel})
            z = Counter("".join(sorted(r["decision"])) for r in panel)
            summaries.append(dict(n=n, arm=kind, total=len(panel), clear=z["YY"],
                possible=z["YY"]+z["UY"]+z["UU"], disagreements=z["NY"]+z["NU"]+z["UY"],
                **{k:z[k] for k in ("YY","UY","UU","NY","NU","NN")}))
    save(out/"coverage.csv", coverage)
    save(out/"grades.csv", results)
    save(out/"summary.csv", summaries)


def grammar(raw, folder, out, private):
    rows = [r for r in load(folder/"grades.csv") if r["n"] == "7"]
    def get(kind, count):
        by_digest = {r["digest"]:r for r in rows if r["arm"]==kind and
                     (kind != "order" or "N" not in r["decision"] or r["reference"]=="1")}
        return sorted(by_digest.values(), key=lambda r:
            (not (kind=="order" and r["reference"]=="1"), h("orders-grammar/"+r["digest"])))[:count]
    sample = get("order", 12) + get("mix", 3) + get("plain", 3) + get("shuffle", 3)
    book = texts(raw)["fa1"]
    pkt = ASK
    key = []
    for i, r in enumerate(sorted(sample, key=lambda r:h("orders-card/"+r["digest"])), 1):
        z = phrase(book, listnums(r["positions"]))
        assert h(z) == r["digest"]
        pkt += f"\n{i}. {z}\n"
        key.append(dict(item=i, **{k:r[k] for k in ("arm","positions","reference","digest")}))
    assert len({k["digest"] for k in key}) == len(sample)
    out.mkdir()
    private.mkdir(mode=0o700)
    (private/"reed.txt").write_text(pkt, encoding="utf8")
    (out/"instructions.txt").write_text(ASK, encoding="utf8")
    save(out/"key.csv",key)
    save(out/"packets.csv",[dict(reader="reed",items=len(sample),digest=h(pkt))])


if __name__ == "__main__":
    raw, folder, out, scope, private = map(Path, sys.argv[1:])
    score(folder, out)
    grammar(raw, out, scope, private)
