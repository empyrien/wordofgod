"""Recheck the saved transcriptions against their blind assignments. No images needed."""
import csv,json,sys
from pathlib import Path
import strokes,second_copy,princeton_pages
from star_ink import CONTROL,QUAL,parse,normalize,confident,closed,sha
from plate_pages import request

SOURCES=[
    ("stroke",strokes,8,["AHDA-"+str(i) for i in range(1,6)]+["J151","J152","J153"]),
    ("book",second_copy,2,["M65","M66"]),
    ("princeton",princeton_pages,4,["P09-80L","P09-81R","P40-162L","P40-163R"]),
]


def evidence():
    for label,mod,limit,names in SOURCES:
        root=Path(label+"-readings")
        manifest=json.loads((root/"sheet.json").read_text())
        assert manifest["inputs"]==dict(zip(mod.CHECKS,mod.DIGESTS))
        jobs=list(mod.assignment())
        assert len(jobs)==sum(len(v)for v in manifest["batches"].values())==4*limit
        for group,role,primary,secondary in jobs:
            entry=manifest["batches"][group][role]
            receipt=json.loads((root/(group+".json")).read_text())[role]
            items=entry["items"]
            assert sorted(x["pin"] for x in items.values())==[primary,secondary]
            assert receipt["model"]=="claude-opus-5-6" and receipt["status"]=="sealed"
            assert receipt["images"]>=2 and receipt["reads"]>=2
            assert receipt["prompt"]==entry["prompt"]==sha(request(items).encode())
            tag=group+"-"+role
            src=root/(tag+".tsv")
            assert receipt["response"]==sha(src.read_bytes())
            readings=parse(src)
            assert [r["id"] for r in readings]==sorted(items)
            mapping={items[r["id"]]["pin"]:r for r in readings}
            row,cal=mapping[primary],mapping[secondary]
            assert row["confidence"].lower() in QUAL
            ctrl=secondary-limit+6
            check=closed(CONTROL[ctrl])
            words=normalize(row["text"]).split()
            raw=confident(row["text"])
            part=words[:words.index("حفيظا")+1] if "حفيظا" in words else []
            last=part[max(i for i,w in enumerate(part) if w=="ولله"):] if part else []
            lex=last[-3:-1] if last else []
            prefix=[words[j+1] for j,w in enumerate(words[:-1]) if w=="ولله"]
            yield dict(source=names[primary],reader=tag,control=ctrl,
                       literal=int(check in closed(cal["text"])),
                       clear=int(check in "".join(confident(cal["text"]))),
                       confidence=row["confidence"].lower(),doubt=raw.count("#"),
                       starts=words.count("ولله"),subjects=" ".join(prefix),
                       tail_words=len(last) if last else "",universal=" ".join(lex) if "كل" in lex else (lex[-1] if lex else ""),
                       clear_separate=int(any(raw[k]=="كل" and raw[k+1] in ("شئ","شيء") and raw[k+2]=="حفيظا" for k in range(len(raw)-2))) if last else "",
                       clear_joined=int(any(raw[k] in ("كلشئ","كلشيء") and raw[k+1]=="حفيظا" for k in range(len(raw)-1))) if last else "",
                       tail=" ".join(last))


def main(path):
    rows=sorted(evidence(),key=lambda rec:(rec["source"],rec["reader"]))
    assert len(rows)==len(set(r["reader"] for r in rows))==56
    with path.open("x",encoding="utf8",newline="")as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


if __name__=="__main__":
    main(Path(sys.argv[1]))
