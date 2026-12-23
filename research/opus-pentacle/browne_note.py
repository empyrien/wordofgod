"""The short marginal inscription, independent of the text in the figure."""
import json,sys
from pathlib import Path
import body_rows as br
from browne_rows import upright
from body_rows import sha


def make(plates,dest,manifest):
    anno=upright(plates).crop((909,305,2507,518))
    proof=br.display(br.frame(plates,7),7)
    dest.mkdir()
    (dest/"fir").mkdir()
    reports={}
    for i,role in enumerate(br.TYPES):
        tag="scribe-"+role
        items={}
        for k,img in [(0,anno),(1,proof)]:
            label=sha(f"two-lines/{tag}/{k}".encode())[:12]
            f=dest/"fir"/(label+".png")
            img.save(f)
            items[label]={"pin":k,"sha256":sha(f.read_bytes())}
        task="""Read two fragments of Persian handwriting in an exercise on the precise wording of short texts. Read only each of the following files once using Read. No other files, tools, internet, or consultation.
"""+"\n".join("./"+code+".png" for code in sorted(items))+"""
Transcribe the complete visible text of both fragments from right to left including the short second line if seen. If a group of letters is unclear write ? or supply a doubtful reading in square brackets. Do not guess the content of any missing text or complete a familiar saying. Do not infer ownership, period, or authorship. Preserve small words. Give exactly three TSV lines, a header followed by one response per file in the given order, use only the stem of each file for id. Confidence high, medium or low. Use a dash for empty alternatives. In notes supply a close English translation and any recognition or specific uncertainties. No Markdown, no other text, the delimiter must be a literal tab.
id\ttext\tconfidence\talternatives\tnotes
"""
        data=task.encode("utf8")
        (dest/("fir-"+tag+".txt")).write_bytes(data)
        reports[tag]=dict(items=items,prompt=sha(data))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as g:
        json.dump(dict(batches=dict(fir=reports)),g,sort_keys=True,indent=1)
        g.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
