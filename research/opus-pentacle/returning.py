"""Return to the nineteen figures and two copies of the passage about the human form.
Run python3 -B returning.py NEW_DIRECTORY after restoring the preserved first readings.
"""
from pathlib import Path
from collections import defaultdict,Counter
import sys,json
from star_ink import QUAL,sha,parse,confident,CONTROL,closed,normalize
from ink_manuscript import tokens
from pen_review import save
import returning_pages as src


def question(items):
    return src.request(items).replace("Do not complete from memory.", "A page cut short at the bottom counts as a whole page. For any names of letters, record in notes the points you actually see on ambiguous characters, even if you can supply the name. Never infer from a familiar sequence. Do not complete from memory.")


def load(dest):
    folder=Path("returning-readings")
    m=json.loads((folder/"sheet.json").read_text())
    assert m["inputs"]==dict(zip(src.CHECKS,src.DIGESTS))
    roles={(g,k):(i,u) for g,k,i,u in src.assignment()}
    receipts=[]
    pages=defaultdict(list)
    for group,data in m["batches"].items():
        info=json.loads((folder/(group+".json")).read_text())
        assert set(data)==set(info)
        for name,entry in data.items():
            role=group+"-"+name
            record=info[name]
            assert record["model"]=="claude-opus-5-6" and record["status"]=="sealed"
            assert record["reads"]==record["images"]==2
            assert entry["prompt"]==record["prompt"]==sha(question(entry["items"]).encode())
            f=folder/(role+".tsv")
            assert sha(f.read_bytes())==record["response"]
            raw=parse(f)
            assert [x["id"]for x in raw]==sorted(entry["items"])
            leaf,ct=roles.pop((group,name))
            p={entry["items"][x["id"]]["pin"]:x for x in raw}
            assert set(p)=={leaf,ct}
            assert all(None not in x.values()and x["confidence"].lower()in QUAL for x in raw)
            receipts.append(dict(reader=role,leaf=leaf,certainty=p[leaf]["confidence"],control=ct,
                                 literal=int(closed(CONTROL[ct]) in closed(p[ct]["text"])),
                                 clear=int(closed(CONTROL[ct]) in "".join(confident(p[ct]["text"])))))
            pages[leaf].append((role,p[leaf]["text"]))
    assert not roles and len(receipts)==16 and all(len(p)==4 for p in pages.values())
    save(dest,"receipts",receipts)
    return pages

EXPECTED="الالف الباء الجيم الدال الهاء الواو الزاء الحاء الطاء الياء".split()
EXPECTED+=EXPECTED[:9]


def letter(t):
    x=t.text
    if x.startswith("و"):x=x[1:]
    return x.rstrip("ء")


def figures(pages):
    for i in (0,1):
        for tag,text in pages[i]:
            if i==0:
                text=text.split("طرحنا")[-1].split("MARGIN")[0]
            else:
                text=text.split("/")[0]
            a=[w for j,line in enumerate(text.split("/"),1)for w in tokens(line,i,j)]
            pre=[j for j,w in enumerate(a) if w.text=="علي"]
            if i==0:
                assert len(pre)==18
                positions=list(range(1,19))
            else:
                assert pre[0]==0
                positions=[19]
            for number,j in zip(positions,pre):
                expected=EXPECTED[number-1].rstrip("ء")
                first=a[j+1]
                if number>10:
                    second=a[j+2]
                    assert second.text.startswith("و")
                else:
                    second=None
                first_match=letter(first)==expected
                second_match=not second or letter(second)=="اليا"
                yield dict(reader=tag,number=number,first=letter(first),certain_first=int(bool(first.clear)),
                           second=letter(second)if second else "",certain_second=int(bool(second and second.clear)),
                           expected=expected,expected2="اليا" if second else "",
                           first_correct=int(first_match),full_correct=int(first_match and second_match),
                           clear_correct=int(first_match and bool(first.clear)),
                           clear_full=int(first_match and bool(first.clear) and second_match and bool(not second or second.clear)))


def summaries(table):
    for n in range(1,20):
        t=[r for r in table if r["number"]==n]
        assert len(t)==4
        def record(col):
            return " ".join(k+"="+str(v) for k,v in sorted(Counter(row[col] for row in t if row[col]).items()))
        counts={col:sum(r[col]for r in t) for col in ("first_correct","clear_correct","full_correct","clear_full")}
        yield dict(n=n,first=record("first"),second=record("second"),**counts,pass_first=int(counts["clear_correct"]>=3),
                   pass_both=int(counts["clear_full"]>=3))


def wording(pages):
    for i in (2,3):
        for tag,text in pages[i]:
            a=[w for j,line in enumerate(text.split("/"),1) for w in tokens(line,i,j)]
            for phrase in ("وانما المشية علي هيكل الانسان","هيكل الله وهو هيكل الانسان",
                           "هيكل الله وهو بهيكل الانسان","احاطة العلم والغلبة لا احاطة الجسدية"):
                words=normalize(phrase).split()
                matches=[a[j:j+len(words)]for j in range(len(a))if [x.text for x in a[j:j+len(words)]]==words]
                yield dict(volume=src.LEAVES[i][0],reader=tag,phrase=phrase,found=len(matches),
                           clear=sum(all(w.clear for w in g) for g in matches),
                           lines=" ".join(f"{g[0].line}-{g[-1].line}" for g in matches))


def run(dest):
    dest.mkdir()
    p=load(dest)
    table=list(figures(p))
    results=list(summaries(table))
    save(dest,"figures",table)
    save(dest,"votes",results)
    save(dest,"human",list(wording(p)))
    print("First, both:",sum(x["pass_first"] for x in results),sum(x["pass_both"]for x in results))


if __name__=="__main__":
    run(Path(sys.argv[1]))
