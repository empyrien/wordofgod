"""Do the remaining plausible paths continue for another six words?"""
from pathlib import Path
import sys
from after import HERE, load, readzip, save, listnums, string
from first_cards import pack, destinations
from first_continue import extras


def main(raw,out,private):
    base=readzip(HERE/"first-agreement/items.csv.gz")
    good={r["path"]for r in base if r["more"]=="12" and r["votes"]=="2" and
          "N"not in r["whole1"]+r["whole2"]}
    paths={r["path"]:r for r in readzip(HERE/"first-lookup/paths.csv.gz")}
    sites={r["site"]:r for r in readzip(HERE/"first-lookup/locations.csv.gz")}
    rows=[];limits=[]
    for r in base:
        if r["path"] not in good:continue
        beg=listnums(r["positions"])
        for site in paths[r["path"]]["sites"].split():
            t=sites[site];q=listnums(t["positions"])
            assert tuple(beg[-6:])==q[6:12]
            if r["arm"]=="actual":
                limits.append(dict(path=r["path"],site=site,source=t["source"],paragraph=t["paragraph"],
                                   word=t["word"],letter=t["letter"],steps_available=len(q),limit=t["stop"]))
            for n in (12,18,24):
                if n>len(q):continue
                rows.append(dict(code=r["code"],seed=r["seed"],n=r["n"],more=n,path=r["path"],
                           method=site,arm=r["arm"],positions=string(beg+q[12:n])))
    extras(rows,destinations(raw),4,"further-rival-v1")
    pack(raw,rows,2,["jasper","slate"],out,private,"further-rival-v1",True)
    save(out/"limits.csv",limits)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
