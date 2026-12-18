"""How often would three called letters spell a name if they were drawn at random? Made after the search had been scored.

python3 across_after.py COLLECTION
"""
import collections, importlib.util, json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
import contextlib, io
spec = importlib.util.spec_from_file_location("across", HERE / "across.py")
A = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(A)
pool = collections.Counter()
for pin, row, raw in A.X.K.inventory.records(Path(sys.argv[1])):
    if pin.startswith("BH") and pin not in {r["pin"] for r in A.rows}:
        for b in A.called(A.X.K.normalize(raw.decode("utf-8-sig")).split()):
            pool.update(b)
rng = random.Random(19)
letters, weights = zip(*sorted(pool.items()))
trials = 100000
n = sum(bool(A.names("".join(rng.choices(letters, weights, k=3)))) for _ in range(trials))
out = dict(letters_called_in_all_other_texts=sum(pool.values()), share_of_random_triples_that_spell_a_name=n / trials, three_letter_names_in_table=sum(len(b) == 3 for b in A.BARE))
(HERE / "across-after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out, pool)
