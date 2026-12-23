"""Fixed civil tabular calendar. See date-audit-plan and copy-weekdays-plan.

No sundown or civil-zone correction. Weekday is for the daylight portion.
Compare an arithmetic expression with enumeration of ordinary and leap years.
"""
from datetime import date
from pathlib import Path
from collections import Counter
import argparse
import json

LEAPS={2,5,7,10,13,16,18,21,24,26,29}
ANCHOR=1948440
NAMES="Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()


def jdn(y,m,d):
    offset=354*(y-1)+(11*y+3)//30+29*(m-1)+m//2+d-1
    return ANCHOR+offset


def sequence(y,m,d):
    i=ANCHOR
    cycles,remainder=divmod(y-1,30)
    i+=10631*cycles+sum(354+(k in LEAPS) for k in range(1,remainder+1))
    i+=sum(30 if k%2 else 29 for k in range(1,m))
    return i+d-1


def one(y,m,d):
    j=jdn(y,m,d)
    assert j==sequence(y,m,d)
    g=date.fromordinal(j-1721425)
    assert g.weekday()==j%7
    return {"hijri":[y,m,d],"jdn":j,"gregorian":str(g),"weekday":NAMES[j%7]}


def compare():
    for y in range(1,1520):
        for m in range(1,13):
            assert jdn(y,m,1)==sequence(y,m,1)
    assert one(1,1,1)["weekday"]=="Friday"
    assert jdn(31,1,1)-jdn(1,1,1)==10631
    assert one(1445,9,1)["gregorian"]=="2024-03-11"
    control=[one(y,7,19) for y in range(1260,1321)]
    freq=Counter(x["weekday"] for x in control)
    return {
        "colophons":[one(1303,m,d) for m,d in [(7,19),(7,25),(8,20),(8,22)]],
        "other_test_dates":[one(y,7,19) for y in [1003,1203,1263,1260,1261]],
        "correspondence":one(1308,7,9),
        "years_1260_1320":{"n":len(control),"weekday_counts":dict(freq),
                           "Saturday":freq["Saturday"],
                           "within_one":sum(freq[k] for k in ("Friday","Saturday","Sunday")),
                           "strict":[r["hijri"][0] for r in control if r["weekday"]=="Saturday"]}
    }


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path,nargs="?")
    result=json.dumps(compare(),indent=2)+"\n"
    if (f:=p.parse_args().file):
        f.write_text(result)
    else:
        print(result,end="")
