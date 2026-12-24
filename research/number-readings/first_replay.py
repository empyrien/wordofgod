"""Regenerate preselected phrases, ordered lookups, every masked packet and assessments."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
import subprocess
import argparse
import sys
from after import HERE
from after_replay import check


def replay(raw,vol,collection,panels):
    with TemporaryDirectory(prefix="words-first-")as td:
        tmp=Path(td)
        count=0
        def run(script,*args):
            subprocess.run([sys.executable,"-B",str(HERE/(script+".py")),*map(str,args)],
                           cwd=HERE,check=True,stdout=subprocess.PIPE)
        def compare(*folders):
            nonlocal count
            for folder in folders:
                a,b=HERE/folder,tmp/folder
                names={p.name for p in a.iterdir()}
                assert names=={p.name for p in b.iterdir()},folder
                for name in names:check(a/name,b/name)
                count+=len(names)
                print(folder,len(names),"files verified",flush=True)
        if "first"in panels:
            d=tmp/"first-sample"
            run("first_select","draw",raw,d,tmp/"writer")
            copyfile(HERE/"first-sample/intent.psv",d/"intent.psv")
            run("first_select","freeze",raw,d/"intent.psv",d/"frozen.csv")
            compare("first-sample")
            run("first_cards",raw,tmp/"first-open",tmp/"cards")
            compare("first-open")
            run("first_scan",raw,d,tmp/"first-lookup")
            compare("first-lookup")
            run("audit_first",collection,d,tmp/"first-crosscheck.csv")
            check(HERE/"first-crosscheck.csv",tmp/"first-crosscheck.csv")
            check(tmp/"first-lookup/expected.csv",tmp/"first-crosscheck.csv")
            count+=1
            run("first_continue",raw,tmp,tmp)
            compare("first-six","first-next","first-more")
            run("first_grade",tmp/"first-review");compare("first-review")
            for k in ("next","more"):
                run("first_repeat",raw,k,tmp/f"first-repeat-{k}",tmp/f"repeat-{k}")
                compare(f"first-repeat-{k}")
            run("first_agree",tmp/"first-agreement");compare("first-agreement")
            run("first_close",raw,tmp/"first-close",tmp/"close")
            run("first_close_grade",tmp/"first-close-review")
            compare("first-close","first-close-review")
            run("first_named",raw,tmp/"first-named")
            run("first_editions",raw,vol,tmp/"first-editions")
            run("first_opus",raw,vol,tmp/"first-opus",tmp/"supplement")
            compare("first-named","first-editions","first-opus")
        if "whole"in panels:
            d=tmp/"whole-sample"
            run("whole_select","draw",raw,d,tmp/"new-writer")
            copyfile(HERE/"whole-sample/intent.psv",d/"intent.psv")
            run("whole_select","freeze",raw,d/"intent.psv",d/"frozen.csv")
            compare("whole-sample")
            run("whole_lookup",raw,d,tmp/"whole-lookup")
            compare("whole-lookup")
            run("audit_whole",collection,d,tmp/"whole-crosscheck.csv")
            check(HERE/"whole-crosscheck.csv",tmp/"whole-crosscheck.csv")
            check(tmp/"whole-lookup/expected.csv",tmp/"whole-crosscheck.csv")
            count+=1
            run("whole_read",raw,tmp/"whole-read",tmp/"new-cards")
            compare("whole-read")
        print(count,"files verified.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("raw","volume","collection"):p.add_argument(k,type=Path)
    p.add_argument("--panels",nargs="+",choices=("first","whole"),default=["first","whole"])
    a=p.parse_args()
    replay(a.raw.resolve(),a.volume.resolve(),a.collection.resolve(),a.panels)
