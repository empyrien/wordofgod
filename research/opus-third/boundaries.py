"""Small examples of transcription and support-count edge cases, no archive input."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
if not (here/"study.py").exists(): here=here/"wordofgod"/"research"/"opus-third"
sys.path.insert(0,str(here))
import study


def display_cases():
    for paragraphs in [
        ["و…سبق…ء حروف و","كتاب ء"],
        ["قبل و","بعد","ء نور"],
        ["و انتهى آية انتهى ء"],
        ["و…","آية","…ء"],
        ["شي","ء","و","كتاب"],
        ["و","…","كتاب","…","ء"],
        ["نور و","كتاب ء…و آخر"],
    ]:
        x=study.Corpus([("BB01234","BB01234",list(enumerate(paragraphs,1)))])
        print("input", paragraphs)
        for i,token in enumerate(x.ids):
            if token:
                print("resolved",x.key(i), "=>", [(p,j,w.written) for p,j,w in x.written(i,i)])


def support_cases():
    a="زهر نهر بحر سفر"
    center="بيت يسار يمين شمال خروج ذهب جمال"
    b="حجر بحر شجر عين"
    lead=f"{a} {center}"
    tail=f"{center} {b}"
    data = [lead,lead,tail,tail,lead+" … "+tail]
    docs=[("BB0000"+str(n),"BB0000"+str(n),[(1,s)]) for n,s in enumerate(data,1)]
    corpus=study.Corpus(docs)
    build=study.Build(corpus)
    report=study.Report(build)
    for row in report.records():
        print(row['kind'],row['sides'],row['support'],row['exact'])
    print("With three texts on each side, there should be three text supports for the left, three for the right, none across.")


def exact_case():
    seq = "زهر نهر بحر سفر بيت يسار يمين شمال خروج ذهب جمال حجر بحر شجر عين".split()
    data=[("BH00019","BH00019",[(1," ".join(seq[1:-1])),(2,"… "+" ".join(seq))])]
    corpus=study.Corpus(data)
    res=study.look(corpus,[dict(words=seq,overlap=7,id="case")])
    rows=res[0]["texts"]
    assert len(rows)==1 and not rows[0]["unbroken"]
    assert rows[0]["exact"]==[[[2,1],[2,len(seq)]]]
    print("Earlier partial, later complete:",rows[0]["exact"])


if __name__=="__main__":
    display_cases()
    support_cases()
    exact_case()
