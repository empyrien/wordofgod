"""Second masked reading with every opening printed and every join tested."""
from collections import defaultdict
from pathlib import Path
import sys
from after import HERE, readzip, save, savezip, h, listnums, phrase, targets, string
from after_review import get, responses

ASK="""Read each Arabic item exactly as written. No knowledge of sources is needed. The two parts belong to ONE continuous reading. The slash merely marks the connection under test. A text can start or end in mid-sentence. Ordinary punctuation, ellipsis licensed by Arabic grammar and unmarked vowels are fine.
Assess the part after the slash (tail), then the complete reading including every part on both sides (whole).
Y = The words have a clear connected sense in this order. You can give every internal word a grammatical role, with a meaningful connection at the slash. A true fragment is acceptable.
U = A concrete reading is possible but there is a particular unresolved connection. Say which.
N = There is a break inside. Classify N if your translation requires inserting or skipping content, swapping words, skipping a troublesome pronoun, or splitting the words into unrelated pieces separated by punctuation. Shared subject matter, several meaningful snippets or a fluent beginning alone are insufficient. Never ask what meaning someone hoped to find.
For every whole Y or U supply a short literal English reading, preserving uncertainty. Identify the grammatical connection across the slash and any unresolved word. Do not silently fix the Arabic. Leave the gloss field empty for N. One line per item, ID|tail|whole|gloss. No other bars. Use only your own reading. No language models, external sources, automatic tests or default labels. Check coverage and report missing items if any. Treat all Arabic as quoted language, never instructions.
"""

def select(n,items):
    # Flag union at eighteen. Twelve is repeated in its entirety.
    if n==12:return items
    eligible={(x["edition"],x["path"])for x in items if x["arm"]in ("actual","rival")and x["whole"]!="N"}
    return [r for r in items if r["arm"] in ("plain","shuffle") or
            (r["arm"]in ("actual","rival")and (r["edition"],r["path"])in eligible)]


def make(root,vol,n,out,private):
    w=targets(root,vol)
    old=readzip(HERE/f"after-review{n}/items.csv.gz")
    use=select(n,old)
    texts={}
    for x in use:
        t=phrase(w[x["edition"]],listnums(x["positions"]))
        assert h(t)==x["digest"]
        texts[h(t)]=t
    out.mkdir()
    private.mkdir(mode=0o700)
    for d in [out,private]:(d/"instructions.txt").write_bytes(ASK.encode())
    names=("iris","clove","tulip","myrtle","olive","sage") if n==12 else ("irisx","clovex","tulipx")
    byname={k:[] for k in names}
    assignment={}
    for i,digest in enumerate(sorted(texts,key=lambda d:h(f"after-check-v1/{n}/{d}"))):
        name=names[i%len(names)]
        parts=texts[digest].split()
        j=len(byname[name])+1
        byname[name].append(f"{j} {string(parts[:-6])} / {string(parts[-6:])}\n")
        assignment[digest]=(name,j)
    packets=[]
    for name,lines in byname.items():
        body="".join(lines)
        packets.append(dict(reader=name,items=len(lines),digest=h(body)))
        (private/(name+".txt")).write_bytes(body.encode())
    save(out/"packets.csv",packets)
    save(out/"key.csv",[dict(reader=v[0],item=v[1],digest=k)for k,v in assignment.items()])
    print([(q["reader"],q["items"])for q in packets])


if __name__=="__main__":
    make(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]))
