"""Two masked mark packets and a separately shuffled line-beginning packet."""
from hashlib import sha256
from pathlib import Path
import csv
import sys

MARKS = [
    [29,109,876,167,933],
    [31,103,890,169,948],
    [33,122,880,192,944],
    [35,125,874,183,929],
    [37,138,891,198,953],
    [39,115,867,177,931],
    [41,122,856,175,892],
    [43,124,881,188,943],
    [45,143,884,201,926],
    [47,151,883,214,944],
    [49,143,886,206,945],
    [51,150,904,199,951],
    [53,157,865,212,918],
    [55,105,811,161,858],
    [57,131,872,194,937],
]
TOP = [161,166,182,182,163,173,186,181,185,185,160,165,175,193,169]
PAGES = {p:(x,y,w,h) for p,x,y,w,h in MARKS}
SHEETS = dict(ember="mark",flint="mark",slate="line")
assert len(PAGES)==len(TOP)==15
SOURCE = "b883e2ff14e67391bbf7ced9e5e3a6c8e5723fd2a1a5ea1fb1c533c050102aa6"


def digest(data):
    return sha256(data).hexdigest()


def prompt(kind,labels):
    ask={"mark":"Read the short handwritten mark, including every legible letter, even if not a complete word. A few are slanted.",
         "line":"Read the first two written words at the right-hand beginning of the first full line, disregarding rules or any separate marginal annotation."}[kind]
    return f"""Independent paleography exercise. You have {len(labels)} small details from a public Arabic-script manuscript. Work from the strokes as given. {ask} Avoid silently completing a word, correcting spelling or guessing a source. If only part of a word shows, mark the missing portion with …. If completely illegible use —. Give your single best reading in the text column, even if uncertain. Keep other plausible readings separately. Omit discretionary vocalization. Use Arabic script in the reading columns.
Use only Read on the following PNG files in this directory. Inspect every file. No other files, tools or references. The files are unrelated for the purpose of this task. Do not infer a sequence.
{chr(10).join(label+".png" for label in labels)}
Return only a tab-separated table, one row per file, no code fences or surrounding words. Actual tabs, never a tab within a cell. The id is the filename without .png. Confidence is high, medium or low. For no alternative or note use —. In notes describe any ambiguity briefly in English. Exact header:
id\ttext\tconfidence\talternatives\tnotes
"""


def run(source,root,dest):
    import pypdfium2 as pdf
    assert digest(source.read_bytes())==SOURCE
    book=pdf.PdfDocument(source)
    root.mkdir(exist_ok=False)
    records=[]
    for sheet,kind in SHEETS.items():
        target=root/sheet
        target.mkdir()
        pairs=[]
        for n,p in enumerate(PAGES):
            label=digest(f"turn-3-{sheet}-{p}".encode())[:10]
            page=p+(kind=="line")
            box=PAGES[p] if kind=="mark" else (290,TOP[n]-8,634,TOP[n]+54)
            scale=5 if kind=="mark" else 3
            im=book[page+1].render(scale=scale).to_pil().crop([x*scale for x in box])
            path=target/(label+".png")
            im.save(path)
            pairs.append((label,page,*box,scale,digest(path.read_bytes())))
        pairs.sort()
        assert len({x[0] for x in pairs})==15
        questions=root/(sheet+".txt")
        questions.write_text(prompt(kind,[x[0] for x in pairs]),encoding='utf-8')
        records.extend((sheet,kind,digest(questions.read_bytes()),*item) for item in pairs)
    with dest.open('x',encoding='utf-8') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow('session kind prompt_sha256 id page x0 y0 x1 y1 scale sha256'.split())
        table.writerows(records)


if __name__=='__main__':
    run(*(Path(a) for a in sys.argv[1:]))
