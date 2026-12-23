"""Contextual alternatives for the *already known* example, not a predictive trial."""
from pathlib import Path
import json,sys
from hashlib import sha256
from ending import normalize,inclusion


def sha(b):
    return sha256(b).hexdigest()


def question(source):
    for pin,_,rows in inclusion.readings(source):
        if pin=="BB00005":
            d=dict(rows)
            break
    opts=[]
    for n in range(1205,1301):
        v=d[n].split()
        i=next(j for j,w in enumerate(v)if normalize(w)=="ذلك")
        opts.append(v[i+1])
    assert len(opts)==96 and normalize(opts[59])=="القلم"
    text=d[1301]+" "+d[1302].split("انتم")[0].strip()
    assert text.count(opts[59])==1
    text=text.replace(opts[59],"___")
    assert "القلم" not in normalize(text)
    return text,opts


ROLES="jade fern chalk lime ash elm iris ore".split()
GROUPS=("windowone","windowtwo")


def make(source,folder):
    q,opts=question(source)
    folder.mkdir()
    records={}
    for z in range(16):
        k=z%4
        group=GROUPS[z//8]
        role="reader-"+ROLES[z%8]
        numbers=list(range(96))
        if k==0:
            numbers=[]
        elif k>=2:
            numbers.sort(key=lambda i:sha(f"item,{z},{i}".encode()))
            if k==3:
                numbers.remove(59)
        choices="Choose one noun that best fills the blank in this extract. Write one Arabic word with any necessary article." if k==0 else "Choose one word as written from the supplied possibilities, or write NONE if the word you think belongs here is missing. The possibilities may include repeated words."
        body="""Work on a textual gap in an Arabic extract. Only use the text supplied. No other tools, delegation, contextual files, or searches. """+choices+"""
Give one line with four fields separated by literal tabs, without header or code fence. Field 1 is your single best answer, 2 is confidence (high, medium, low), 3 is whether you recognize the source (yes or no), 4 is one short plain English explanation of the linguistic evidence and any recognition. An uncertain guess is allowed. Do not report private deliberations.

"""+q
        if numbers:
            body+="\n\nPossibilities\n"+" · ".join(opts[i] for i in numbers)
        body+="\n"
        (folder/(group+"-"+role+".txt")).write_text(body,encoding="utf8")
        records.setdefault(group,{})[role]=dict(condition=("no-list","ordered","mixed","missing")[k],sha256=sha(body.encode()),
                                                positions=[i+1 for i in numbers])
    (folder/"prompts.json").write_text(json.dumps(records,sort_keys=True,indent=1)+"\n")


if __name__=="__main__":
    make(Path(sys.argv[1]),Path(sys.argv[2]))
