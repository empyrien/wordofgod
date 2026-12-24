"""Generate reproducible trial orders and holdout choices. No outcomes."""
from pathlib import Path
from whole import make,h,load
import sys


def setup(root,dst):
    make(root,dst)
    with (dst/"which.tsv").open("w")as f:
        for row in load(root/"records.csv"):
            k=row["pin"]
            if k.startswith("BH") and k==row["family"]and k!="BH00001":
                print(k,int(h("transfer-insert-v1/"+k),16)%2160,file=f)


if __name__=="__main__":setup(*map(Path,sys.argv[1:]))
