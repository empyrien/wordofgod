"""Check frozen input rows, then reveal the words, all comparisons and abstentions."""

from collections import Counter, defaultdict
from readings import (
    arguments,
    checks,
    collect,
    collect_stat,
    train,
    decide,
    corpora,
    A,
    T,
    number,
    total,
    write,
    save,
    SCOPE,
)
from hearing import verify
from score import association, sign_tail


def read_at(ps, sites):
    result = []
    for pos in sites.split():
        n, index = map(int, pos.split("."))
        result.append(ps[n][index - 1])
    return result


def spelling(x, y):
    if x == y:
        return "same"
    for a, b, sign in [(x, y, "+"), (y, x, "-")]:
        if a.startswith("ال") and b == "الت" + a[2:]:
            return sign + "after_article"
        if b == a + "ت":
            return sign + "last"
    return ""


def outcomes(opt, rows, selected):
    bh = Counter()
    for group, k, ps, lang in corpora(opt.collection, opt.updated):
        if group != "BB":
            bh.update(collect_stat(ps))
    work = {r["id"] for r in rows if r["kind"] == "order"}
    exclude = {k: collect_stat(selected[k]) for k in work}
    answers = []
    for r in rows:
        k = r["id"]
        y = read_at(selected[k], r["at"])
        exp = r["guess"].split()
        out = dict(
            id=k,
            at=r["at"],
            kind=r["kind"],
            family=r["family"],
            actual=" ".join(y),
            first=total(y[0]),
            last="",
            value="",
            predicted="",
            form="",
        )
        if len(y) == 2:
            out.update(
                last=total(y[1]),
                value=number(*y),
                predicted=number(*exp) if exp else "",
                form=spelling(*y),
            )
        for fmt in ("skip", "plain"):
            terms = [r[fmt + "_" + x] for x in ("left", "right")]
            guess = decide(bh, terms, fmt, exclude.get(k, set()))
            for mode in ("both", "one"):
                out["bh_" + fmt + "_" + mode] = guess[mode]
        answers.append(out)
    return answers


def first(rows):
    done = set()
    for r in rows:
        if r["id"] in done:
            continue
        done.add(r["id"])
        yield r


def panels(rows):
    for name, groups in SCOPE.items():
        yield name, [r for r in rows if r["group"] in groups]
    yield "prior_free", [r for r in rows if r["group"] != "BB" and not r["earlier"]]
    yield (
        "base_free",
        [r for r in rows if r["group"] in SCOPE["base"] and not r["earlier"]],
    )
    yield "strict", [r for r in rows if r["strict"]]
    yield "BB", [r for r in rows if r["group"] == "BB"]


def actual_sign(answer):
    return "+" if answer == A + " " + T else "-" if answer == T + " " + A else ""


def compare(rows, rule, controls):
    def success(r):
        return r[rule] == r["actual"]

    out = dict(
        n=len(rows),
        unique=len({r["masked"] for r in rows}),
        plus=sum(actual_sign(r[rule]) == "+" for r in rows),
        minus=sum(actual_sign(r[rule]) == "-" for r in rows),
        exact=sum(success(r) for r in rows),
    )
    for label, comp in controls.items():

        def speaks(r):
            return r[comp] if comp.startswith("bh_") else comp

        wins = sum(success(r) and speaks(r) != r["actual"] for r in rows)
        losses = sum(not success(r) and speaks(r) == r["actual"] for r in rows)
        out[label] = {
            "right": sum(speaks(r) == r["actual"] for r in rows),
            "abstain": sum(not speaks(r) for r in rows),
            "wins": wins,
            "losses": losses,
            "tail": sign_tail(wins, losses),
        }
    return out


def score_order(pool):
    d = {}
    for promise in (True, False):
        site = [r for r in pool if (not promise or r["first"] != r["last"])]
        order = {}
        for rule in ("skip_both", "skip_one", "plain_both", "plain_one"):
            controls = {
                "fixed_plus": A + " " + T,
                "fixed_minus": T + " " + A,
                "twice_short": A + " " + A,
                "twice_long": T + " " + T,
                "bh": "bh_" + rule,
            }
            active = [r for r in site if r[rule]]
            unit = list(first(active))
            one = compare(unit, rule, controls)
            if promise:
                one["base2"] = association(
                    [
                        dict(
                            sign=actual_sign(r[rule]), observed=actual_sign(r["actual"])
                        )
                        for r in unit
                    ]
                )
            order[rule] = {
                "calls": len(active),
                "first": one,
                "all": compare(active, rule, controls),
            }
            if unit:
                r = unit[0]
                order[rule]["earliest"] = [r[x] for x in ("id", "at", rule, "actual")]
        d["unlike" if promise else "either"] = {
            "positions": len(site),
            "works": len(set(r["id"] for r in site)),
            "rules": order,
        }
    return d


def measure(rows, kind):
    out = {
        "n": len(rows),
        "works": len(set(r["id"] for r in rows)),
        "unique": len({r["masked"] for r in rows}),
        "exact": sum(r["guess"] == r["actual"] for r in rows),
    }
    if rows:
        out["earliest"] = [rows[0][k] for k in ["id", "at", "guess", "actual", "value"]]
    if kind == "one":
        out["short"] = sum(r["actual"] == A for r in rows)
        out["long"] = sum(r["actual"] == T for r in rows)
        out["pred_short"] = sum(r["guess"] == A for r in rows)
        out["hit_value"] = sum(r["first"] == total(r["guess"]) for r in rows)
        return out
    good = [r for r in rows if r["value"] != ""]
    out.update(
        priced=len(good),
        same=sum(r["value"] == 0 for r in good),
        plus=sum(r["value"] == 400 for r in good),
        minus=sum(r["value"] == -400 for r in good),
        signed=sum(r["value"] == r["predicted"] for r in good),
        asked_plus=sum(r["predicted"] == 400 for r in rows),
        orientation=sum(r["predicted"] * r["value"] > 0 for r in good),
        positive=sum(r["value"] > 0 for r in good),
        negative=sum(r["value"] < 0 for r in good),
        same_words=sum(r["form"] == "same" for r in rows),
        switches=Counter(r["form"] for r in rows if r["form"] not in ("", "same")),
    )
    return out


def result(rows):
    allout = {}
    for name, panel in panels(rows):
        d = {}
        sub = defaultdict(list)
        for r in panel:
            if r["kind"] == "order":
                continue
            key = (r["family"], r["kind"])
            sub[key].append(r)
            if r["fi"]:
                sub[(key[0], key[1] + "_fi")].append(r)
        for (fam, kind), pool in sub.items():
            k = kind.replace("_fi", "")
            d.setdefault(fam, {})[kind] = dict(
                all=measure(pool, k), first=measure(list(first(pool)), k)
            )
        allout[name] = {"direct": d}
        if name != "BB":
            allout[name]["order"] = score_order(
                [r for r in panel if r["kind"] == "order"]
            )
    return allout


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    opt = arguments()
    rows, selected, bb, counts = collect(opt)
    verify(rows, opt.out / "guesses.csv")
    verify(train(bb), opt.out / "bb-ranks.csv")
    outcomes_list = outcomes(opt, rows, selected)
    write(opt.out / "answers.csv", outcomes_list)
    study = result([a | b for a, b in zip(rows, outcomes_list, strict=True)])
    save(opt.out / "scores.json", study)
    print("Verified", len(rows), "rows and", counts)
    for key in ("record", "divine", "dominion"):
        for tag in ("both+2", "both+2_fi"):
            print(key, tag, study["all"]["direct"][key].get(tag, {}).get("first", {}))
    print("Base register order", study["base"]["order"]["unlike"]["rules"]["skip_both"])


if __name__ == "__main__":
    main()
