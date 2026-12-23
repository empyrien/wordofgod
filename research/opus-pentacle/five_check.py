"""Exercise both stages of the five-number census on synthetic records only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import five_numbers as fn
import five_compare as fc


def invented(base):
    names=["واحد","ثاني","ثالث","رابع","خامس","سادس","سابع","ثامن","تاسع","عاشر","عظيم","عزيز","معين"]
    for g in fc.PANELS:
        for i in range(27):
            code = g + str(1200+i)
            count = {24:4,25:6}.get(i,5)
            cue = names[0] if g=="BH" else names[i%len(names)]
            lines = ["قل "+cue+" يا رب "+name for name in names[:count]]
            yield g,code,code,list(enumerate(lines,1))
    # Duplicate family and alias. A family named as exposed through an entirely
    # different record must not enter the formal comparisons.
    yield "BB","BB00312","BB1226",[(1,"قل يا رب")]*1
    yield "BB","BT00003","BB1200",[(i,"قل حق قول") for i in range(1,6)]
    yield "BB","BC00003","BB1201",[(i,"قل حق قول") for i in range(1,6)]
    yield "AB","AB00001","AB00001",[(1,"يا رب اني " * 19)]
    yield "Q","Q001","Q:1",[]


def check():
    old = fn.stream
    with TemporaryDirectory() as out:
        path = Path(out)
        try:
            fn.stream = invented
            fn.conduct(None,path)
        finally:
            fn.stream = old
        works,sizes,activity,hist,words,starts=fc.census(path)
        fc.primary(path,sizes,activity,hist,starts)
        fc.matching(path,works,words)
        assert len(hist["BB","both","short","A",5]) == 25
        records = list(fc.read(path/"five-decisions.csv"))
        cases = {(r["panel"],r["dim"],int(r["target"])):r for r in records}
        assert len(records) == len(cases) == 40
        for p in fc.PANELS:
            c = cases[p,"A",5]
            assert int(c["at"]) == (24 if p=="BB" else 25)
            assert float(c["adjusted"])<0.05
            assert int(c["survives"]) == int(p=="BB")
        for p in path.glob("*.csv"):
            with p.open() as f:
                rows=csv.reader(f)
                n=len(next(rows))
                for line in rows:
                    assert len(line)==n,(p.name,n,line)
    print("Census, holdout, reused opening, matching and multiplicity passed")


if __name__=="__main__":
    fn.test()
    fc.test()
    check()
