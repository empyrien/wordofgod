"""Verify both unmodified study.py book outputs. Also report the individual votes.
python3 -B books.py PROCESSED BOOKS NEW_OUTPUT
"""
from pathlib import Path
import json,sys
from shorter import put

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import study as U
import fifth_stats as Stats


def main(processed,books,dest):
    out=[]
    for i,ed in enumerate(("rawdaZ","rawdaS"),1):
        files=[processed/(p+".txt")for p in ("lumah",ed)]
        expected=json.loads((books/(str(i)+".json")).read_bytes())
        assert {f.name:U.Z.file_digest(f)for f in files}==expected["files"]
        texts=U.X.Texts([("OT "+f.name,f.name,"Ara",list(enumerate(f.read_text(encoding="utf-8-sig").splitlines(),1)))for f in files])
        study=U.X.Study(texts)
        places,counts=U.T.Order(study).run()
        votes=U.T.votes(study,places)
        result=U.T.order_result(votes,name=("book",))
        assert len(texts.form)==expected["words"] and U.named(counts)==expected["places"]
        assert result==expected["test 1"] and U.shown_result(result)==expected["test 1 in decimals"]
        for j,work in enumerate(texts.works):
            v=next((r for r in votes if r["work"]==j),{})
            e=v.get("explained");p=v.get("plain")
            out.append(dict(pair=i,work=work,explained_sites=v.get("explained_places",0),plain_sites=v.get("plain_places",0),
                            explained=e/Stats.ONE if e is not None else "",plain=p/Stats.ONE if p is not None else "",
                            difference=(e-p)/Stats.ONE if None not in (e,p) else ""))
        print("Two-file result verified",ed)
    dest.mkdir()
    put(dest,"voters",out)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
