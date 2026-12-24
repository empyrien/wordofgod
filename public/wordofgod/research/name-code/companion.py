"""Which texts greet the same people in the same order as BH00254? Made after the rows had been read.

python3 companion.py COLLECTION
"""
import importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("name_code", HERE / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
EXTRA = {"محمود", "حسين", "حسن", "ابا", "اباالقاسم", "هاشم"}


def greeted(w):
    out, i = [], 1
    while i < len(w):
        if w[i - 1] == "يا" and (w[i] in X.NAMES or w[i] in EXTRA):
            name = w[i]
            if i + 2 < len(w) and w[i + 1] == "قبل" and w[i + 2] in X.NAMES:
                name += " " + w[i + 2]; i += 2
            elif i + 1 < len(w) and w[i + 1] in X.NAMES and w[i] != w[i + 1]:
                name += " " + w[i + 1]; i += 1
            if not out or out[-1] != name:
                out.append(name)
        i += 1
    return out


def common(a, b):
    """Longest common subsequence."""
    d = [[[]] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            d[i + 1][j + 1] = d[i][j] + [x] if x == y else max(d[i][j + 1], d[i + 1][j], key=len)
    return d[-1][-1]


lists = {pin: greeted(X.tokens(raw)) for pin, _, raw in X.K.inventory.records(Path(sys.argv[1])) if pin.startswith("BH")}
target = lists["BH00254"]
rank = sorted(((len(c := common(target, v)), pin, len(v), c) for pin, v in lists.items() if pin != "BH00254" and len(v) >= 3), key=lambda x: (-x[0], x[1]))
run = ["محمود", "محمد رضا", "محمد صادق"]
out = dict(greeted_in_BH00254=target, greeted_in_BH00365=lists["BH00365"], texts_compared=len(rank),
           closest=[dict(pin=p, shared=n, greeted=m, names=c) for n, p, m, c in rank[:6]],
           texts_with_the_run_of_three=[p for p, v in lists.items() if any(v[i:i + 3] == run for i in range(len(v)))],
           texts_greeting_all_three_in_any_order=[p for p, v in lists.items() if set(run) <= set(v)])
(HERE / "companion.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
