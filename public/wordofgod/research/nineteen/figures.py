"""Regenerate the diagrams from the archived counts. Marks represent tokens or aligned attributes as labeled."""
from pathlib import Path
import json,sys
from xml.sax.saxutils import escape

HERE=Path(__file__).resolve().parent
navy="#153748"
muted="#436274"
teal="#006c68"
gold="#9a4b1c"
pale="#bed2d4"
paper="#faf8f2"
items=[]
def rect(x,y,w,h,color,r=0):
    items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')

def label(x,y,s,size=20,color=navy,weight=400,anchor="start",serif=False):
    font="Georgia, serif" if serif else "Arial, sans-serif"
    items.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="{font}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(s)}</text>')

def start(h,title,desc):
    items.clear()
    items.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}" role="img" aria-labelledby="title desc">')
    items.append(f'<title id="title">{title}</title><desc id="desc">{desc}</desc>')
    rect(0,0,840,h,paper,16)

def finish(path):
    raw=("\n".join(items+["</svg>"])+"\n").encode()
    if "--create" in sys.argv:
        with (HERE/path).open("xb") as f:f.write(raw)
    else:
        assert (HERE/path).read_bytes()==raw


def pair_diagram():
    d=json.loads((HERE/"square.json").read_bytes())["example"]
    assert len(d["short_pairs"])==19 and d["columns"][3]==d["columns"][12]==19
    start(760,"The Báb’s paired assurances","Seven short pairs, one expanded pair and twelve short pairs. Positions four and thirteen change in every short pair. Token positions run right to left.")
    label(36,49,"The two verbs change together",34,serif=True)
    label(36,84,"Read each row from right to left. Each square represents one token.",20,muted)
    for i in range(19):
        label(772-26*i,134,str(i+1),17,teal if i==3 else gold if i==12 else muted,700 if i in (3,12) else 400,"middle")
    for i,r in enumerate(d["short_pairs"]):
        y=147+24*i+(62 if i>=7 else 0)
        assert r["last"]-r["first"]+1==19
        for col in range(19):
            color=teal if col==3 else gold if col==12 else pale
            rect(763-26*col,y,18,17,color,3)
    label(36,202,"7 short pairs",26,serif=True)
    label(36,235,"19 tokens each",19,muted)
    rect(36,326,768,40,"#e9e2cf",6)
    label(52,353,"One expanded pair",20,navy,700)
    label(780,353,f'{d["bridge"][1]-d["bridge"][0]+1} tokens',20,navy,700,"end")
    label(36,490,"12 short pairs",26,serif=True)
    label(36,523,"19 tokens each",19,muted)
    rect(36,681,768,1,pale)
    for x,c,s in [(36,teal,"4   Past verb"),(272,gold,"13   Future verb"),(537,pale,"Remaining positions")]:
        rect(x,705,18,18,c,3)
        label(x+29,721,s,19,navy,600)
    finish("pairs.svg")


def healing_diagram():
    data=json.loads((HERE/"healing.json").read_bytes())
    widths=data["official"]["widths"]
    counts=data["official"]["parts"]
    assert widths[1:40]==[19]*28+[22]+[19]*10
    assert [counts[x]["tokens"] for x in ("intro","full_invocations","coda")]==[6,744,25]
    start(656,"Two boundaries in the Long Healing Prayer","In the official text 39 full invocations contain 744 tokens. Including the six opening and 25 closing tokens gives 775. Conjunctions are counted separately.")
    label(34,48,"Where the 775 tokens come from",34,serif=True)
    label(34,83,"One square per token in the Bahá’í Reference Library’s Arabic text.",20,muted)
    label(34,143,"Opening",24,serif=True)
    for j in range(6):rect(286+j*12,132,9,10,gold,2)
    label(804,144,"6",24,gold,700,"end")
    rect(34,166,770,1,pale)
    label(34,218,"39 invocations",24,serif=True)
    label(34,256,"38 rows of 19",19,muted)
    label(34,284,"1 row of 22",19,muted)
    for i,n in enumerate(widths[1:40]):
        col,row=divmod(i,20)
        for j in range(n):
            rect(286+col*228+j*10,193+row*12,8,9,teal if j<19 else gold,1)
    label(286,461,"1–20",17,muted,600)
    label(514,461,"21–39",17,muted,600)
    label(804,218,"744",24,teal,700,"end")
    label(34,393,"No. 29 adds",19,gold)
    label(34,417,"three tokens.",19,gold)
    rect(34,484,770,1,pale)
    label(34,532,"Closing lines",24,serif=True)
    x=286
    for width in widths[40:45]:
        for j in range(width):
            rect(x,519,9,10,gold,2)
            x+=12
        x+=12
    label(804,532,"25",24,gold,700,"end")
    rect(34,562,770,62,navy,6)
    label(53,602,"Before the concluding supplication",21,paper,600)
    label(786,602,"6 + 744 + 25 = 775",24,paper,700,"end")
    finish("healing.svg")




def friday_diagram():
    data=json.loads((HERE/"alignment.json").read_bytes())["groups"]
    d,n=data["BB00236"],data["BB00251"]
    assert len(d)==len(n)==28 and all(a["letter"]==b["letter"] for a,b in zip(d,n))
    start(604,"The two Friday prayers","The order within each petition reverses. Both sequences name the letters in the same order. Seventeen words repeat exactly and nine more keep the same initial after the prefix.")
    label(34,50,"One alphabet, two directions within each row",31,serif=True)
    label(34,87,"The named letters run from alif to ghayn in both prayers.",20,muted)
    for i,(title,a,b) in enumerate([("Day","Attribute","Named letter"),("Eve","Named letter","Attribute")]):
        y=119+77*i
        label(36,y+36,title,25,navy,400,"start",True)
        for x,t in [(168,a),(540,b)]:
            color=teal if t=="Attribute" else navy
            rect(x,y,260,54,color,6)
            label(x+130,y+35,t,21,paper,600,"middle")
        label(484,y+35,"then",18,muted,400,"middle")
    rect(34,279,770,1,pale)
    label(34,328,"Compare the 28 attributes",27,navy,400,"start",True)
    colors=[teal if a["word"]==b["word"] else "#82c7c4" if b["match"] else gold for a,b in zip(d,n)]
    for j,c in enumerate(colors):
        x=45+27.7*j
        rect(x-11,360,22,45,c,3)
        label(x,429,str(j+1),15,muted,400,"middle")
    for i,(c,s) in enumerate([(teal,"17   Same word"),("#82c7c4","9     Different word, same initial after the prefix"),(gold,"2     Different initial at positions 9 and 28")]):
        y=462+40*i
        rect(35,y,18,18,c,3)
        label(67,y+16,s,19,navy,500)
    finish("friday.svg")


if __name__=="__main__":
    pair_diagram()
    healing_diagram()
    friday_diagram()
