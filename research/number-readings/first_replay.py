"""Regenerate preselected phrases, ordered lookups, every masked packet and assessments."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
import subprocess
import argparse
import sys
from after import HERE, load, h
from after_replay import check


def replay(raw,vol,collection,panels,editions=None):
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
            run("whole_grade","whole",tmp/"whole-counts")
            run("whole_editions",raw,vol.parent/"volumes",tmp/"whole-editions")
            run("whole_ends","make",raw,tmp/"whole-ends",tmp/"end-hidden")
            run("whole_ends","count",tmp/"whole-ends-review")
            compare("whole-counts","whole-editions","whole-ends","whole-ends-review")
        if "opus" in panels:
            d=tmp/"opus-sample"
            run("opus_draw",raw,d,tmp/"opus-writer")
            for f in ("checks.csv","east.psv","west.psv"):
                copyfile(HERE/"opus-sample"/f,d/f)
            run("opus_freeze",raw,d)
            compare("opus-sample")
            run("first_scan",raw,d,tmp/"opus-lookup")
            compare("opus-lookup")
            run("audit_first",collection,d,tmp/"opus-crosscheck.csv")
            check(HERE/"opus-crosscheck.csv",tmp/"opus-crosscheck.csv")
            check(tmp/"opus-lookup/expected.csv",tmp/"opus-crosscheck.csv")
            count+=1
            run("whole_read",raw,tmp/"opus-read",tmp/"opus-cards","opus")
            run("whole_grade","opus",tmp/"opus-counts")
            compare("opus-read","opus-counts")
        if "joins" in panels:
            run("join_second",raw,tmp/"first-join",tmp/"joined")
            run("join_opus",raw,tmp/"first-join-opus",tmp/"extra")
            run("mineral_check",raw,tmp,tmp)
            compare("first-join","first-join-opus","first-mineral","first-syntax")
            for k in ("join","mineral","syntax"):
                run("join_grade",k,tmp/f"first-{k}-review")
                compare(f"first-{k}-review")
            if editions:
                run("join_editions",raw,editions,tmp/"first-witness")
                compare("first-witness")
            else:
                print("Alternate transcriptions skipped. Pass --editions DIRECTORY.")
            consult=HERE/"first-consult"
            packets={a["reader"]:a["digest"]for k in ("first-opus","first-join-opus")
                     for a in load(HERE/k/"packets.csv")}
            for row in load(consult/"checks.csv"):
                k=row["assignment"]
                if k in packets:
                    assert row["request"]==packets[k]
                else:
                    assert row["request"]==h((consult/f"{k}-prompt.txt").read_text())
                if row["answer"]:
                    assert row["status"]=="end_turn"
                    assert row["answer"]==h((consult/f"{k}.md").read_text())
                else:
                    assert row["status"]=="refusal" and not row["received"]
            print("Claude consultation records verified.")
        print(count,"files verified.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("raw","volume","collection"):p.add_argument(k,type=Path)
    panels=("first","whole","opus","joins")
    p.add_argument("--panels",nargs="+",choices=panels,default=list(panels))
    p.add_argument("--editions",type=Path)
    a=p.parse_args()
    replay(a.raw.resolve(),a.volume.resolve(),a.collection.resolve(),a.panels,
           a.editions.resolve() if a.editions else None)
