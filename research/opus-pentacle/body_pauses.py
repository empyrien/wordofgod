"""Continuous prose assignments for body-breaks-plan.md. Local packets only."""
from pathlib import Path
import json,sys,itertools,string
from body_prayer import words,versions,sha

GROUPS=["accents","cadences"]
ROLES="bay sea inlet grove coast dock gulf cove".split()
# Word number after which a strong break is required. Other listed cuts cannot be pauses.
SAMPLES=[
 ("ما فتح امين الدار الا الباب الذي صنعه نجار القرية دخل طفل صغير يحمل سلة من التفاح",
    10,[1,3,4,5,7,9,11,14,16]),
 ("وقف الصياد عند باب البيت الذي يسكنه اخوه غابت الشمس ولم يبق في الطريق الا رجل واحد",
    8,[1,3,4,6,9,11,13,14,15])]


def labelset(n,salt):
    items=itertools.product(string.ascii_lowercase,repeat=3)
    seq=sorted(("".join(x) for x in items),key=lambda s:sha((salt+s).encode()))
    assert len(set(seq))>=n
    return seq[:n]


def bundle(record,pair,passages):
    typ,q=pair
    texts=[words(passages[typ]),SAMPLES[q][0].split()]
    order=(0,1) if record%4 in (0,3) else (1,0)
    lead="""Work as an independent reader of Arabic prose, with no tools or consultation. Each short lowercase tag immediately precedes ONE written token. Within each text, mark the tags of words immediately BEFORE a natural break, never mark the final word. Read in the given order. All spaces in the copy have been retained, so a detached و or ف must stay with what it introduces. Do not rewrite anything. Supply every strong break between complete statements or between complete invocations, and separately every weaker but natural pause inside such a unit. Do not split a preposition from its object, a genitive construction, a relative from its clause, or a negation from its exception. Do not put the same tag on both lists. Judge by the Arabic, without assuming any target quantity. If you recognize the source, say so only at the end. Return exactly five plain lines. No punctuation or code fences. Use one space between tags, or a dash if there is none.
I strong TAGS
I weak TAGS
II strong TAGS
II weak TAGS
recognized yes or no, followed by any brief reason or uncertainty
"""
    packet=lead
    key={}
    for tag,k in zip(("I","II"),order):
        seq=texts[k]
        ids=labelset(len(seq),f"pauses-2/{record}/{tag}")
        packet+="\n"+tag+"\n"+" ".join(a+"="+w for a,w in zip(ids,seq))+"\n"
        key['control' if k else 'prayer']={"mark":tag,"labels":ids,"kind":q if k else typ}
    return packet,key


def make(root,dest,manifest):
    docs=versions(root)
    dest.mkdir(exist_ok=False,parents=True)
    index={}
    for i in range(16):
        g=GROUPS[i//8]
        role="reader-"+ROLES[i%8]
        pair=(("pi","brl")[i//8],i%2)
        p,k=bundle(i,pair,docs)
        path=dest/(g+"-"+role+".txt")
        path.write_bytes(p.encode())
        k["prompt"]=sha(path.read_bytes())
        index.setdefault(g,{})[role]=k
    with manifest.open("x",encoding="utf8") as f:
        json.dump(index,f,ensure_ascii=False,sort_keys=True,indent=1)
        f.write("\n")


if __name__=="__main__":
    if len(sys.argv)>1:
        make(*(Path(x) for x in sys.argv[1:]))
