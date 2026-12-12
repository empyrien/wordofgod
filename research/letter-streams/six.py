"""Evidence from PI and a separate hand collation of the Princeton image."""
from read import Path,sys,json,records,normalize,paragraphs
from itertools import groupby

# Independent image readings agree on the 38 initial letters after ba.
# Record one character per visible subject, including the one with no verb.
# This is a manual transcription of the relevant letters, not OCR.
PR03_RIGHT="فف رر دد حح يي قق يي وو مم حح كك مم عع دد لل قق"
PR03_LEFT="دد وو سس"


def run(f):
    raw=next(records(f,"BB00038"))[2]
    ps=[normalize(p).split() for p in paragraphs(raw)]
    headings=[(i+1,w[1]) for i,w in enumerate(ps) if len(w)>=3 and w[0]=="يا" and w[2]=="الدعاء"]
    target="".join(t for i,t in headings)
    w=ps[26]
    selected=[w[j+1] for j,t in enumerate(w) if t=="اسالك"]
    assert all(x.startswith("ب") for x in selected)
    s="".join(t[1] for t in selected)
    blocks=[(k,len(list(g))) for k,g in groupby(s)]
    guessed=[x[0] for x in blocks]
    pr=(PR03_RIGHT+PR03_LEFT).replace(" ","")
    # Subject 25 follows اللهم directly. A small superscript verb on 195r is included.
    verbs=pr[:24]+pr[25:]
    assert len(selected)==34 and len(pr)==38 and len(verbs)==37
    assert target=="".join(guessed)==pr[::2]==pr[1::2]
    assert verbs[::2]==target and verbs[1::2]!=target
    return dict(headings=headings,pi=dict(paragraph=27,selected=selected,letters=s,blocks=blocks,
        odd=s[::2],even=s[1::2],collapsed="".join(guessed)),
        princeton=dict(subjects=pr,odd=pr[::2],even=pr[1::2],written_verbs=verbs,
                       odd_verbs=verbs[::2],even_verbs=verbs[1::2],missing_verb_at_subject=25))


if __name__=="__main__":
    data=run(Path(sys.argv[1]))
    print(data["headings"],data["princeton"])
    f=Path(__file__).with_suffix(".json")
    buf=json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n"
    if "--create" in sys.argv:
        with f.open("x",encoding="utf8") as out:out.write(buf)
    else:assert f.read_text()==buf
