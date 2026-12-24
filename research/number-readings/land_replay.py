"""Replay both letter-address studies offline from fixed data and unmodified votes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
import subprocess
import argparse
import sys

from after import HERE, load, h
from after_replay import check
from land_trace import trace


def copy_replies(folder, tmp, editor=False):
    a=HERE/folder
    b=tmp/folder
    copyfile(a/"checks.csv",b/"checks.csv")
    if editor:
        name="writers.csv" if folder.startswith("return") else "targets.csv"
        asks={r["writer"]:r["request"] for r in load(b/name) if r["writer"]}
    else:
        asks={r["reader"]:r["digest"] for r in load(b/"packets.csv")}
        if (a/"meaning-prompt.txt").exists():
            copyfile(a/"meaning-prompt.txt",b/"meaning-prompt.txt")
            asks["meaning"]=h((b/"meaning-prompt.txt").read_text())
    for r in load(b/"checks.csv"):
        k=r["writer"]
        assert r["request"]==asks.pop(k)
        if r["answer"]:
            name=k+(".psv" if editor else ".md")
            assert r["answer"]==h((a/name).read_text())
            assert r["status"]=="end_turn"
            copyfile(a/name,b/name)
        else:assert r["status"]=="refusal"
    assert not asks


def replay(raw,volume,collection,editions=None):
    with TemporaryDirectory(prefix="landings-")as td:
        tmp=Path(td)
        total=0
        def run(script,*args):
            subprocess.run([sys.executable,"-B",str(HERE/(script+".py")),*map(str,args)],
                           check=True,cwd=HERE,stdout=subprocess.PIPE)
        def compare(*folders):
            nonlocal total
            for f in folders:
                a,b=HERE/f,tmp/f
                if a.is_file():
                    check(a,b)
                    total+=1
                    continue
                names={t.relative_to(a) for t in a.rglob("*")if t.is_file()}
                assert names and names=={t.relative_to(b) for t in b.rglob("*")if t.is_file()},f
                for name in sorted(names):check(a/name,b/name)
                total+=len(names)
                print(f,len(names),"files verified",flush=True)
        args=(raw,volume)
        s=tmp/"land-sample"
        run("land_select","draw",*args,s,tmp/"writers")
        copy_replies(s.name,tmp,True)
        run("land_select","freeze",*args,s)
        compare(s.name)
        l=tmp/"land-lookup"
        run("land_scan",*args,s,l)
        compare(l.name)
        run("audit_land",*args,collection,s,tmp/"land-crosscheck.csv")
        compare("land-crosscheck.csv")
        check(l/"expected.csv",tmp/"land-crosscheck.csv")
        hidden=tmp/"packets"
        run("land_read",*args,s,l,tmp/"land-reading",hidden)
        compare("land-reading")
        run("land_grade",tmp/"land-review")
        compare("land-review")
        run("land_finish",*args,tmp,hidden)
        copy_replies("land-opus",tmp)
        compare("land-next","land-left","land-opus")
        def review(k):
            out=tmp/f"land-{k}-review"
            run("land_grade",out,k)
            compare(out.name)
        for k in ("next","left"):review(k)
        for k in ("second","mark"):
            run("land_"+k,*args,tmp/("land-"+k),hidden/k)
            compare("land-"+k)
            review(k)
        sample=tmp/"return-sample"
        run("return_select","draw",raw,sample,tmp/"compose")
        copy_replies(sample.name,tmp,True)
        run("return_select","freeze",raw,sample)
        compare(sample.name)
        locations=tmp/"return-lookup"
        run("return_scan",raw,sample,locations)
        compare(locations.name)
        run("audit_return",collection,sample,locations,tmp/"return-crosscheck.csv")
        compare("return-crosscheck.csv")
        run("return_read",raw,locations,tmp/"land-return",hidden/"return")
        compare("land-return")
        review("return")
        run("return_review",raw,tmp,tmp/"return-review")
        compare("return-review")
        run("return_opus",raw,tmp/"land-return",tmp/"return-opus",hidden/"consult-return")
        copy_replies("return-opus",tmp)
        compare("return-opus")
        if editions:
            run("return_editions",raw,editions,tmp,tmp/"return-variants.csv")
            compare("return-variants.csv")
        else:print("Optional variant text omitted. Pass --editions DIRECTORY.")
        for path,frame,rival,valid in [(433,False,False,18),(986,False,False,23),
                                       (486,False,True,None),(3521,True,True,21)]:
            t=trace(*args,path,frame,rival,6,base=tmp)
            if valid is not None:
                assert sum(r["state"]=="read"for r in t["steps"])==valid
        print(total,"files verified. Four traces reconstructed.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("raw","volume","collection"):p.add_argument(k,type=Path)
    p.add_argument("--editions",type=Path)
    a=p.parse_args()
    replay(a.raw.resolve(),a.volume.resolve(),a.collection.resolve(),a.editions.resolve()if a.editions else None)
