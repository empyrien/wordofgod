"""Read both copies without moving uncertain letters across words or margins.
python3 -B delivery_score.py EMPTY_DIR
See two-notes-check.md and delivery.md. No access to the source images needed.
"""
from pathlib import Path
from collections import Counter
import csv,sys,re
from reader_check import load,save,closed
from written_score import find,stream,SUBJECTS,CLAUSES
from next_blessings import line,MONTH
from ending import attach
import delivery_pages,written_pages

FIRST="ليبلغنك ذلك الاسم عدد القاف والنون من اسماء"
KEEP="ما امرناك من قبل الا بان تحفظن"
ONE="وان فات عنك من حرف"
SIGNS="عدد القاف والنون"
SECOND="اتيناك عدد القاف والنون من الواح"
EYES="لتحفظنها كعينيك"
NOTE="ثم تبلغنها الي من يكتب ايات ربك"
V=["من الحق الي الحق","من الحق الي الخلق"]
TARGETS={0:[FIRST,"ليبلغنك","لنبلغنك","ذلك الاسم",SIGNS,SIGNS+" من اسماء","من اشياء","قد فسرناها","قد قدرناها",KEEP,ONE,"ان اكتب ما نزل"],
         1:["عدل لام","الواو","مثل ذلك","الوهاب","الديان","العظام","شجرة الابهي","عدل الياء","اصولها"],
         2:["الباب الرابع","معرفة اسم المظلل","بسم الله الاظلل الاظلل"],
         4:[KEEP,ONE,"عدل لام","الواو","مثل ذلك","الوهاب","الديان","العظام","شجرة الابهي","عدل الياء","اصولها"],
         5:["الباب السادس","الباب الثامن","معرفة اسم التواب","بسم الله الاتوب الاتوب"],
         6:[SECOND,SIGNS+" من الواح",SIGNS,EYES,NOTE,"يكتب ايات ربك",*V,"واكتب عدد كل","عدد السبع ان يكتبون"],
         7:["انما الجلال من الله علي","انما الجلال من علي","انما السلطنة من","انما الملك من","انما الاسماء من",
            "فلتتلون حين ما تقنت","سبحانك اللهم انك انت سلطان السموات","لتؤتين السلطنة من تشاء",
            "لتولجن الليل في النهار","لتخرجن الحي من الميت","لترزقن من تشاء"]}
TARGETS[3]=[t for t in TARGETS[0]if t not in (KEEP,ONE)]

def assess(data,items,d):
    support=[];audit=[]
    for i,phrases in sorted(items.items()):
        pages=[(tag,stream(i,raw))for tag,raw,ok,c in data[i]]
        for phrase in phrases:
            proposed=clear=0
            for tag,q in pages:
                hits=find("text",phrase,q)
                sure=any(x[2]for x in hits)
                audit.append(dict(index=i,phrase=phrase,tag=tag,n=len(hits),clear=int(sure),
                               lines=" ".join("%d-%d%s"%(a,b,""if k else "?")for a,b,k in hits)))
                proposed+=int(bool(hits));clear+=int(sure)
            support.append(dict(index=i,phrase=phrase,read=proposed,clear=clear))
    save(d,"locations",audit);save(d,"words",support)


def css(s):
    return "".join(k for k,_,_ in s)


def allsure(s):
    return int(all(v for _,v,_ in s))


def series(i,data):
    for tag,raw,ok,c in data:
        chars=stream(i,raw)
        s=css(chars)
        at=[m.start()for m in re.finditer("انما",s)]
        # Fixed positions only. Never top up a list from its other witness.
        stop=s.find("فلتتلون",at[-1])
        assert stop>0
        group=[]
        for j,(a,b)in enumerate(zip(at,at[1:]+[stop]),1):
            if s[b-1]=="و":b-=1
            letters=s[a:b]
            z=letters.index("من",4)
            subj=letters[4:z]
            u=chars[a:b]
            short=line(subj)
            clear=allsure(u)
            expected=closed(CLAUSES[j-1]) if j<=10 else None
            # Extra endings noticed in the comparison at H-Net 407.
            cases={"standard":short,"no verb":short[:6]+short[7:],
                   "trust":short[:-3]+"علي الله ربهم يتوكلون".split()}
            forms=[(kind,x)for kind,x in cases.items()if letters=="".join(x)]
            assert len(forms)==1,(tag,j,letters)
            k,w=forms[0]
            group.append(dict(tag=tag,item=j,line=chars[a][2],subject=subj,subjectclear=allsure(u[4:z]),
                    version=k,body=len(w),joined=len(attach(w)),clear=clear,title=int(j<=10 and SUBJECTS[j-1]==subj),
                    exact=int(letters==expected),strict=int(letters==expected and clear),letters=len(letters)))
        yield tag,group


def main(d):
    d.mkdir()
    r=load(d,"delivery",delivery_pages)
    assess(r,TARGETS,d)
    prior=d/"earlier";prior.mkdir()
    first=load(prior,"written",written_pages)
    # Objective checks against the other source. The chapter number comes
    # from the gate map and the names, not a forced reading of a numeral.
    assess(first,{0:TARGETS[6],1:TARGETS[7][:6]},prior)
    rows=[];totals=[]
    for ms,i,data in [("INBA 29",1,first[1]),("H-Net",7,r[7])]:
        for t,g in series(i,data):
            rows.extend(dict(source=ms,**c)for c in g)
            q={r:sum(z[r]for z in g) for r in ("body","joined","letters","title","exact","clear","strict")}
            totals.append(dict(source=ms,tag=t,length=len(g),span=q["body"]+len(g)-1,**q))
    save(d,"rows",rows)
    save(d,"totals",totals)
    for f in [d,prior]:
        print(f,Counter((q["literal"],q["clear"])for q in csv.DictReader((f/"readers.csv").open())))
    for q in totals:print(q["tag"],q["body"],q["span"],q["joined"],q["title"],q["exact"],q["clear"])


if __name__=="__main__":main(Path(sys.argv[1]))
