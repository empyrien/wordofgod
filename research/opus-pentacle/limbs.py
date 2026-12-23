"""Enumerate balanced side totals. The goal and all counts are retrospective.

Printed lengths are a rough control for the space taken by different phrases.
They count displayed Arabic letters after expanding ligatures, never spaces
or marks. An ellipsis has no measurable length. Not a diplomatic edition.
"""
import argparse
from collections import Counter
import csv
import json
from math import comb, isclose
from pathlib import Path

from balance import IDS, ORDER, abjad, area, polygons, totals

HERE = Path(__file__).resolve().parent

# Rows I.1-7, II.1-2 etc. Compare slides 5-14 in the vertical display order.
# The PDF text layer has punctuation instead of لله (three missing letters)
# in the seven openings ولله. On slide 11 its last two lines are swapped.
# I.4 includes the second, visibly printed علمه, not the unfilled ellipsis.
LENGTHS = ((95,54,52,76,74,136,93), (67,52), (76,102,74,72,74,86,76,47),
           (74,74), (74,77), (74,))


def space():
    areas = [area(polygons()[s]) for s in ORDER]
    printed = Counter()
    with (HERE/"verses.csv").open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            i, j = IDS.index(row["sector"]), int(row["number"]) - 1
            printed[i] += LENGTHS[i][j] * int(row["multiplicity"])
    data = []
    six, _, _ = totals()
    for i, n in enumerate(six):
        k = printed[i]
        data.append(dict(region=IDS[i], printed_letters=k, mean_letters=round(k/n,5),
                         area=round(areas[i],4), letters_per_1000_pixels=round(1000*k/areas[i],5)))
    density = sum(printed.values())/sum(areas)
    # Hold each area's actual ratio of short and long descriptions fixed.
    # Circular for testing n, useful only as a scale comparison.
    for i, n in enumerate(six):
        data[i]["at_overall_density"] = round(areas[i]*density*n/printed[i],5)
    return data, areas


def mass(n,k,p):
    return comb(n,k)*p**k*(1-p)**(n-k)


def allocations(a,f,left,right,uniform=False):
    # Equal sides, positive counts for each of the four regions.
    half = (a+f)//2
    assert 2*half == a+f and a%2 == 0 and f%2 == 0
    weights = {}
    for x in range(1,a):
        y = half-x
        if 1 <= y < f:
            weights[x-a//2] = 1 if uniform else mass(a,x,left)*mass(f,y,right)
    den = sum(weights.values())
    shares = {k:v/den for k,v in weights.items()}
    assert isclose(sum(shares.values()),1)
    return dict(cases=len(shares), centered=round(shares[0],9),
                observed_direction=round(shares[-1],9),
                reversed=round(shares[1],9),
                one_either_way=round(shares[-1]+shares[1],9),
                one_or_closer=round(shares[-1]+shares[0]+shares[1],9),
                by_left_arm_offset=[dict(offset=k,arm_left=k+a//2,foot_left=f//2-k,
                                          conditional_share=round(v,9))
                                    for k,v in sorted(shares.items())])


def report():
    sizes, areas = space()
    (_, _, ar, al, fr, fl), _, _ = totals()
    a, f = ar+al, fr+fl
    assert al+fl == ar+fr
    assert (a,f)==(24,80) and (al-a//2,fl-f//2)==(-1,1)
    assert abjad("محمد")-abjad("احمد") == abjad("م")-abjad("ا") == fr
    assert abjad("حد")*2==a and abjad("مم")==f
    u = allocations(a,f,.5,.5,True)
    s = allocations(a,f,.5,.5)
    aa = areas[3]/(areas[2]+areas[3])
    ff = areas[5]/(areas[4]+areas[5])
    by_area = allocations(a,f,aa,ff)
    assert u["one_either_way"] == round(2/23,9)
    # Independent integer check of the equal-share conditional calculation.
    total = comb(a+f,(a+f)//2)-2*comb(f,(a+f)//2)
    assert s["observed_direction"] == round(comb(a,al)*comb(f,fl)/total,9)
    assert s["observed_direction"] == s["reversed"]
    n = sum(totals()[0])
    aa2 = (areas[4]+areas[5])/sum(areas)
    return dict(arm_total=a,foot_total=f,uniform=u,equal_share=s,area_share=by_area,
                arm_left_area_share=round(aa,9),foot_left_area_share=round(ff,9),
                feet=dict(actual_verses=f,actual_share=round(f/n,7),
                          area_share=round(aa2,7),uniform_length_reference=round(n*aa2,5),
                          allowing_for_each_sectors_mean_length=round(sum(
                              r["at_overall_density"] for r in sizes[4:]),5)),
                lengths=LENGTHS, space=sizes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    data = json.dumps(report(),indent=2,ensure_ascii=False)+"\n"
    if args.check:
        if data != (HERE/"limbs.json").read_text(encoding="utf8"):
            raise SystemExit("Different reference table")
        print("Verified all conditional splits and space references.")
    else:
        print(data,end="")
