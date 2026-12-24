"""Give the search program only numerical data from the verified local cache."""
from pathlib import Path
import csv, json, sys
from hashlib import sha256
from prepare import val, rows

HERE=Path(__file__).resolve().parent
TOTAL=200
WINDOW=12
SEED="ordinary-instructions-24-v1"


def h(s):
    return sha256(s.encode()).hexdigest()


def orders():
    for trial in range(TOTAL):
        order=list(range(WINDOW))
        if trial:
            order.sort(key=lambda j:h(f"{SEED}/{trial}/{j}"))
        yield order


def main(root):
    files=json.loads((HERE/"prepared.json").read_text())["sha256"]
    for k,sha in files.items():
        assert sha256((root/k).read_bytes()).hexdigest()==sha,k
    p,s={},{}
    with (root/"forms-index.tsv").open(encoding="utf8") as f,(root/"codes.tsv").open("w") as out:
        for j,line in enumerate(f,1):
            i,b,w=line.rstrip().split("\t")
            assert j==int(i) and int(b)==val(w)
            print(j,b,p.setdefault(w[:2],len(p)+1),s.setdefault(w[-2:],len(s)+1),file=out)
    variants=list(orders())
    assert len(set(map(tuple,variants)))==TOTAL
    with (root/"trials.tsv").open("w") as f:
        for i,a in enumerate(variants):
            print(i,*a,file=f)
    (root/"names.tsv").write_text(" ".join(str(val(x[4])) for x in rows)+"\n")
    print("forms",j,"prefixes",len(p),"suffixes",len(s),"orders",len(variants))


if __name__=="__main__":
    main(Path(sys.argv[1]))
