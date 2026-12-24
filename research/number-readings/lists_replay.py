"""Rebuild the source-context check, isolated fragments and complete-list trials offline."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from after import HERE
from after_replay import check
from land_replay import copy_replies
import tail, land_double, lists, audit_lists, lists_read, lists_known, lists_follow, lists_editions
import lists_show


def replay(raw,vols,collection):
    with TemporaryDirectory(prefix="word-sequences-")as td:
        tmp=Path(td)
        total=0
        def compare(folder):
            nonlocal total
            a,b=HERE/folder,tmp/folder
            if a.is_file():
                check(a,b)
                total+=1
                return
            names={p.relative_to(a)for p in a.rglob("*")if p.is_file()}
            assert names and names=={p.relative_to(b)for p in b.rglob("*")if p.is_file()}
            for f in names:check(a/f,b/f)
            total+=len(names)
            print(folder,len(names),"files verified",flush=True)
        land_double.make(raw,tmp/"land-pronoun",tmp/"persian")
        copy_replies("land-pronoun",tmp)
        compare("land-pronoun")
        tail.prepare(raw,tmp/"tail-cards",tmp/"tails")
        compare("tail-cards")
        tail.assess(tmp/"tail-cards",HERE/"tail-answers",tmp/"tail-review")
        compare("tail-review")
        folder=tmp/"lists-lookup"
        lists.save_all(raw,vols,folder)
        compare("lists-lookup")
        inputs = [r for r in lists_show.readzip(folder / "sites.csv.gz")
                  if r["status"] in ("complete", "known")]
        records = lists_show.books(raw, {r[k] for r in inputs for k in ("source", "destination")})
        for r in inputs:
            for reverse in (False, True):
                lists_show.trace(r, records, reverse)
        print(2*len(inputs), "list traces checked", flush=True)
        audit=tmp/"lists-crosscheck.csv"
        audit_lists.run(collection,audit)
        compare("lists-crosscheck.csv")
        lists_read.make(raw,folder,audit,tmp/"lists-open",tmp/"cards")
        compare("lists-open")
        lists_read.score(tmp/"lists-open",tmp/"lists-review")
        compare("lists-review")
        lists_known.make(raw,folder,tmp/"lists-opus",tmp/"asks")
        copy_replies("lists-opus",tmp)
        compare("lists-opus")
        lists_follow.make(raw,vols,tmp,tmp/"lists-follow",tmp/"masked",tmp/"lists-grammar")
        compare("lists-follow")
        copy_replies("lists-grammar",tmp)
        compare("lists-grammar")
        lists_follow.score(tmp/"lists-follow",tmp/"lists-follow-review")
        compare("lists-follow-review")
        lists_editions.compare(raw,vols,tmp,tmp/"lists-editions")
        compare("lists-editions")
        print(total,"files verified.")


if __name__=="__main__":
    replay(*map(Path,sys.argv[1:]))
