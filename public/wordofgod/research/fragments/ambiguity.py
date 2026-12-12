"""Post hoc, count every maximum-score path through the BB00272 opening."""
import sys
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode = True

from learn import HERE, train, encode, cases, matrix, best, extract


def inspect(folder):
    model = train(folder)["ar"]
    row = next(w for k,i,c,w in cases(folder) if k=="BB00272")
    edges = matrix(row, model)
    assert best(edges)[0] == 24000000

    def full(path):
        if len(path) == 5:
            if path[-1] <= path[0]+9:
                yield path
            return
        for b, val in enumerate(edges[len(path)-1][path[-1]]):
            if val == 6000000:
                yield from full(path+(b,))

    paths = [p for start in range(19) for p in full((start,))]
    readings = Counter(tuple(extract(row,p)[0]) for p in paths)
    first = min(paths)
    opening = tuple(extract(row,first)[0][:4])
    variants = {}
    for p in sorted(paths):
        words = extract(row,p)[0]
        if tuple(words[:4])==opening:
            variants.setdefault(words[-1], [1+a+19*j for j,a in enumerate(p)])
    return dict(maxima=len(paths), distinct_strings=len(readings), first_four=list(opening),
                endings_with_first_path=variants,
                next_five=extract(row,first)[1])


if __name__=="__main__":
    result = encode(inspect(Path(sys.argv[1])))
    path = HERE/"ambiguity.json"
    if sys.argv[2:]==["--create"]:
        with path.open("xb") as f:
            f.write(result)
    else:
        assert result==path.read_bytes()
    print(result.decode())
