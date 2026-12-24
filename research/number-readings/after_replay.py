"""Offline verification of the study after word 97. No agent or network calls."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import argparse
import gzip
import subprocess
import sys
from after import HERE, load, readzip, h, listnums, P, land, FOCUS
from after_review import get


def verify_rows():
    occ=readzip(HERE/"after/sites.csv.gz")
    nums=[r for r in occ if r["source"]!=FOCUS]
    assert len(nums)==3571 and len(occ)==3573
    assert sum(r["from_allah"]=="1" for r in nums)==3205
    assert sum(r["separated"]=="1" for r in nums)==1
    assert len({listnums(r["steps"])[0]for r in nums if r["source"].startswith("BB")})==28
    for n in [12,15,18]:
        paths,key,packs=get(n)
        assert len(paths)=={12:1285,15:233,18:2420}[n]
        for r in paths:
            dx=listnums(r["steps"])
            pos=listnums(r["actual"])
            rival=listnums(r["rival"])
            mix=listnums(r["mix"])
            assert len(pos)==n-6 and land(dx)==pos
            change=tuple(a-b for a,b in zip(rival,(97,)+rival))
            assert sorted(dx)==sorted(change)
            assert tuple(x==1 for x in dx)==tuple(y==1 for y in change)
            assert rival[5]==pos[5] and rival[6:]==pos[6:]==mix[6:]
            assert sorted(pos)==sorted(mix)
            orig=listnums(r["sites" if n==15 else "source_ids"])
            for k in orig:
                assert occ[k-1]["source"]!=FOCUS
                assert listnums(occ[k-1]["steps"])[:n-6]==dx
        assert len({r["digest"]for r in key})==sum(int(r["items"])for r in packs)


def check(source,target):
    if source.suffix==".gz":
        assert gzip.decompress(source.read_bytes())==gzip.decompress(target.read_bytes()),source
    else:assert source.read_bytes()==target.read_bytes(),source


def replay(raw,volume,collection,panels):
    with TemporaryDirectory(prefix="directions-")as td:
        tmp=Path(td)
        count=0
        def run(script,*args,dest=None):
            cmd=[sys.executable,"-B",str(HERE/(script+".py")),*map(str,args)]
            p=subprocess.run(cmd,cwd=HERE,check=True,stdout=subprocess.PIPE)
            if dest:dest.write_bytes(p.stdout)
        def compare(folder):
            nonlocal count
            prev=HERE/folder
            files=sorted(p.name for p in prev.iterdir() if p.is_file())
            assert files==sorted(q.name for q in (tmp/folder).iterdir() if q.is_file()),folder
            for name in files:check(prev/name,tmp/folder/name)
            count+=len(files)
            print(folder,len(files),"files verified",flush=True)
        run("after",raw,tmp/"after")
        run("audit_after",HERE.parents[1],"--collection",collection,dest=tmp/"after/archived.json")
        run("after_words",raw,dest=tmp/"after/words.csv")
        compare("after")
        run("after_cards",raw,volume,tmp/"after",tmp/"after-cards",tmp/"unmarked")
        compare("after-cards")
        run("after_forms",raw,volume,tmp/"after-forms",tmp/"form_cards")
        compare("after-forms")
        run("after_overlap",raw,volume,tmp/"after-overlap")
        compare("after-overlap")
        run("after_sample",raw,volume,tmp/"after-sample",tmp/"sample_cards")
        compare("after-sample")
        for n in panels:
            folder=f"after-review{n}"
            run("after_review",n,tmp/folder)
            compare(folder)
        print("Matched",count,"files.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw",type=Path)
    p.add_argument("volume",type=Path)
    p.add_argument("collection",type=Path)
    p.add_argument("--panels",nargs="*",type=int,choices=(12,15,18),default=[12,15,18])
    args=p.parse_args()
    verify_rows()
    replay(args.raw.resolve(),args.volume.resolve(),args.collection.resolve(),args.panels)
