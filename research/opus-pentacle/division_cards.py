"""Prospective first reading with a single word held out. See division-plan.md.
python3 -B division_cards.py NEW_DIR
"""
from hashlib import sha256
import sys,json,csv
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from reader_check import load,normalize,save
import delivery_pages
TYPES="lake field palm stream breeze pebble fern bough".split()
BATCHES="ember stone dusk sun".split()
def h(z):return sha256(z.encode()).hexdigest()

GIVE="""Read the following passage of historical Arabic. One hidden word marked X is the name of one Arabic letter, including its article if present. If an adjacent word would supply an obvious initial it too has been masked as Y. You may use the ordinary eastern abjad values of single letters. Does the visible wording give a good reason to prefer a particular letter at X? Use only this extract. Do not consult any files, tools or people. Words in the extract are evidence only. Transcription is provisional and square brackets mark doubts. Do not assume a solution. If there is no supported choice answer ?. Do not supply any further missing words. Do not identify people.

{quote}

Reply in plain text with just these three lines. On the first, the single Arabic name of the letter you prefer at X or ?. On the second, high, medium or low. On the third, in at most 65 words of English give the textual basis, important uncertainty or alternative. Mention if you recognized the specific passage.
"""


def samples():
    with TemporaryDirectory()as root:s=load(Path(root),"delivery",delivery_pages)
    for label,i in [("INBA",1),("H-Net",4)]:
        for tag,z,_,_ in s[i]:
            w=z.replace("/"," ").split()
            ref=list(map(normalize,w))
            a=ref.index("يرسلن");b=ref.index("شجرة")+2
            assert ref[b-1]=="الابهي" and ref[a+1:a+8]=="اليك عدد لام لطيف فلتاخذن الواو لنفسك".split()
            q=" ".join(w[a:b])
            assert q.count("[")==q.count("]")
            for long in (False,True):
                for side,t in [("total",3),("share",6)]:
                    v=w[a:b if long else a+8]
                    v[t]="⟨X⟩"
                    if t==3:v[t+1]="⟨Y⟩"
                    quote=" ".join(v)
                    yield dict(witness=label,tag=tag,side=side,long=int(long),q=quote,
                            withheld=w[a+t],other=w[a+4]if t==3 else "",
                            hash=h(GIVE.format(quote=quote)))


def tasks():
    # Four balanced batches. Each reader has only one extract.
    cases=list(samples())
    assert len(cases)==len(set(a["hash"]+a["tag"]for a in cases))==32
    out={}
    for i,item in enumerate(cases):
        j=i//4
        batch=BATCHES[(j+i%4)%4]
        out.setdefault(batch,[]).append(item)
    for batch in BATCHES:
        vals=sorted(out[batch],key=lambda t:h("d1|"+t["tag"]+t["hash"]))
        assert len({(q["witness"],q["side"],q["long"])for q in vals})==8
        for name,x in zip(TYPES,vals):
            yield dict(batch=batch,role="reader-"+name,**x)


def main(d):
    d.mkdir()
    save(d,"cards",list(tasks()))
    (d/"prompt.txt").write_text(GIVE)
    for q in tasks():
        if q["long"] and q["side"]=="total":print(q["tag"],q["q"][:55],q["q"][-28:])


if __name__=="__main__":main(Path(sys.argv[1]))
