"""Recheck six page excerpts against ten-rows-plan.md and written-pages.md.
python3 -B written_score.py EMPTY_DIR

All normalized comparisons include letters only (ignore page wraps and spaces).
Keep doubts in place, do not join through an unread word or through a margin.
"""
from pathlib import Path
from collections import Counter
import csv,sys,re
from reader_check import load,words,normalize,closed,save
import written_pages
from next_blessings import MONTH,line

SUBJECTS=MONTH[:7]+["العزة","السلطنة","الملك"]
CLAUSES=[" ".join(line(z)) for z in SUBJECTS]
STUFF=["شيء","شيئ","شئ","شييء","شي"]
IB="بسم الله الدين ذي الديانين"
I2="بسم الله الدين ذي الديناء"
NEED={0:[("signs","عدد القاف و النون"),("tablets","عدد القاف و النون من الواح"),("seven","عدد السبع ان يكتبون"),
         ("travel, inventory","من الحق الي الحق"),("travel, other","من الحق الي الخلق")],
      1:[("second","انما الجلال من الله علي"),("second short","انما الجلال من علي"),
         ("all ten"," و ".join(CLAUSES)),("recite","فلتتلون حين ما تقنت")]+[("title %02d"%i,"انما "+s+" من")for i,s in enumerate(SUBJECTS,1)]+
        [("clause %02d"%i,x) for i,x in enumerate(CLAUSES,1)],
      2:[("basmalas","فلتكتبن البسملات كلهن"),("send","ولتبلغن الي عباد الله"),("first","من عند اول من")]}
for i,base in [(0,"واكتب"),(2,"فلتكتبن البسملات كلهن")]:
    NEED[i]+=[(label+" "+s,v+" "+s)for label,v in (("number","عدد كل"),("order",base+" عدد كل")) for s in STUFF]
for i in (3,4,5):
    NEED[i]=[("double",IB+" "+I2),("one",IB),("two",I2),("late","الديناء"),
             ("late seated","الدينائ"),("late no hamza","الدينا"),("early","الديانين"),
             ("look","قد نظرت الي الواح"),("name","ميرزا اسد الله"),("dayyan","الديان"),("heading","الله ادين")]


def stream(i,z):
    # Each bracket or question weakens that span. A standalone unknown
    # must separate its neighbours for the inclusive check too.
    data=[]
    for j,row in enumerate(z.split("/"),1):
        q=0
        for x in row.split():
            if "MARGIN" in x:
                data.append(("|",False,j))
                break
            uncertain=q>0 or bool(re.search(r"[\[\]?؟…]",x))
            q+=x.count("[")-x.count("]")
            value=closed(x)
            if not value and uncertain and any(c in x for c in "?؟…"):value="|"
            data.extend((letter,not uncertain,j)for letter in value)
        assert q==0
    return data


def find(name,obj,data):
    z="".join(c for c,_,_ in data)
    key=closed(obj)
    hits=[m.start() for m in re.finditer(re.escape(key),z)]
    # Disambiguate substring tests and written endings.
    if name=="dayyan":hits=[k for k in hits if not z.startswith("ين",k+len(key))]
    if name=="late no hamza":hits=[k for k in hits if z[k+len(key):].startswith("قدنظرت")]
    if name in ("order شي","number شي"):
        hits=[k for k in hits if z[k+len(key):].startswith("وبلغ") or z[k+len(key):].startswith("ولتبلغ")]
    marks=[(data[a][2],data[a+len(key)-1][2],int(all(v for _,v,_ in data[a:a+len(key)])))for a in hits]
    return marks


def score(d):
    d.mkdir()
    pages=load(d,"written",written_pages)
    checks=[];summary=[];counts=[]
    for i in range(6):
        streams=[(tag,stream(i,raw))for tag,raw,ok,clear in pages[i]]
        for tag,e in streams:
            text="".join(u for u,_,_ in e)
            counts.append(dict(index=i,tag=tag,breaks=text.count("|"),markers=text.count("انما"),
                               closing=text.count("موقنون"),with_god=text.count("مناللهعلي"),
                               bism=text.count("بسمالله"),formula=text.count("بسماللهالدينذي")))
        for name,p in NEED[i]:
            signs=[find(name,p,e)for tag,e in streams]
            for (tag,e),hits in zip(streams,signs):
                checks.append(dict(index=i,target=name,tag=tag,n=len(hits),clear=sum(t for a,b,t in hits),
                              lines=" ".join("%d-%d%s"%(a,b,"" if t else "?")for a,b,t in hits)))
            v=sum(bool(s)for s in signs)
            c=sum(any(t for a,b,t in s)for s in signs)
            summary.append(dict(index=i,target=name,letters=p,proposed=v,clear=c,accepted=int(c>=3)))
    save(d,"markers",counts)
    save(d,"locations",checks)
    save(d,"checks",summary)
    print("controls",Counter((s["literal"],s["clear"]) for s in csv.DictReader((d/"readers.csv").open())))
    for r in summary:
        if r["proposed"]>0 or r["target"]in ("double","second","all ten","order شيء","number شيء"):
            print(r["index"],r["target"],r["proposed"],r["clear"])


if __name__=="__main__":score(Path(sys.argv[1]))
