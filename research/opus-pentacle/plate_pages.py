"""Page reader packets. Generation requires the public scans. See other-plate-plan.md."""
import sys,json
from pathlib import Path
from body_rows import sha,frame,display,TYPES
SETS=("cedar","pine","aspen")
CHECKS=["inba58.pdf","taba93.jpg"]
DIGESTS=["223e2827f25b8a48a5494ba8ea4a2ff7e2146bcfd5ca9ffac54cd92e5ddd7b71",
         "3e38d904542de93cb8049ad3b8813218f69fde6d1ee42d9072a90bc52aa0a622"]


def cardset(plates):
    import pypdfium2 as pdf
    from PIL import Image
    for fn,h in zip(CHECKS,DIGESTS):
        assert sha((plates/fn).read_bytes())==h
    cards={}
    with pdf.PdfDocument(plates/"inba58.pdf") as d:
        for j in range(5):
            im=d[156+j].render(scale=1500./360).to_pil().convert("RGB")
            cards[j]=im.crop((104,262,1247,1718))
    im=Image.open(plates/"taba93.jpg").convert("RGB")
    cards[5]=im.resize((3*im.width,3*im.height), Image.Resampling.NEAREST)
    for k in range(6,9):
        cards[k]=display(frame(plates,k),k)
    return cards


def assignment():
    for i in range(24):
        v,k=divmod(i,6)
        yield SETS[i//8],"scribe-"+TYPES[i%8],k,6+(v+k)%3


def request(items):
    return """Transcribe two public facsimile details of Arabic or Persian text. Use Read exactly once for each listed image. You cannot use any other files, tools, internet, consulting others or dictionaries.
"""+"\n".join("./"+label+".png" for label in sorted(items))+"""
Write out the complete text in Arabic script as seen. For a small horizontal strip give only the complete middle line. For a whole page keep all words including repetitions. Use a slash to separate successive lines, including any final catchword, and distinguish peripheral additions from the main lines by the word MARGIN. If there is a drawing with writing, give its introduction and use the VIEWER'S own left and right to label each of the inscriptions in your answer. Keep page numbers separate. Do not complete from memory. Use ? for an unreadable word and enclose doubtful readings in square brackets. Preserve any changes with an account in the last two fields of doubtful letters, unusual cases and any recognition of the source. Do not add a commentary. Provide two rows of literal tab-separated values in the order assigned and one header as below, without code fences or extra text. No line breaks within a row. Use file stems without .png for id. Confidence high, medium or low. Supply - in empty notes or alternatives.
id\ttext\tconfidence\talternatives\tnotes
"""


def make(plates,dest,manifest):
    cards=cardset(plates)
    batches={}
    dest.mkdir()
    for batch,role,j,cal in assignment():
        folder=dest/batch
        if not folder.is_dir():
            folder.mkdir()
        items={}
        for i in (j,cal):
            code=sha(f"compare/{batch}/{role}/{i}".encode())[:12]
            dst=folder/(code+".png")
            cards[i].save(dst)
            items[code]=dict(pin=i,sha256=sha(dst.read_bytes()))
        task=request(items).encode("utf8")
        (dest/(batch+"-"+role+".txt")).write_bytes(task)
        batches.setdefault(batch,{})[role]=dict(items=items,prompt=sha(task))
    manifest.parent.mkdir(exist_ok=True)
    with manifest.open("x",encoding="utf8") as f:
        json.dump(dict(batches=batches,inputs=dict(zip(CHECKS,DIGESTS))),f,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    make(*(Path(x) for x in sys.argv[1:]))
