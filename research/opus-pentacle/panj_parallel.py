"""Check two internal parallels in the inventory, the printed pages and a manuscript.
python3 -B panj_parallel.py COLLECTION PLATES NEW_DIRECTORY
"""
from collections import defaultdict
from pathlib import Path
import sys,json
from ending import normalize,inclusion
import echo_pages
from ink_manuscript import tokens,places
from star_ink import QUAL,CONTROL,parse,closed,confident,sha
from pen_review import PAPER
from positional import write

JEWELS="الجهر المتجاهر والسذج المتساذج واليقت المتياقت".split()
FOUR="طرازيات المتطارزات جوهريات المتجاهرات ساذجيات المتساذجات كافوريات المتكافرات".split()
FIRST="بهائيات جلاليات جماليات عظميات نوريات".split()
LAST="ملكيات المتمالكات عليات المتعاليات".split()
PDFS={"panjOOL.pdf":(PAPER,[128,129]),
      "japa-11-05.pdf":("becf6d792cce4ff2f8d2a69d35a6b71106744e8c3114494608b9a10ac5f2cac0",[9])}


def originals(dest):
    d=Path("echo-readings")
    book=json.loads((d/"sheet.json").read_text())
    assert book["inputs"]==dict(zip(echo_pages.CHECKS,echo_pages.DIGESTS))
    roles={(g,t):(i,c)for g,t,i,c in echo_pages.assignment()}
    receipts=[];p=defaultdict(list)
    for g,items in book["batches"].items():
        receipt=json.loads((d/(g+".json")).read_text())
        for name,a in items.items():
            tag=g+"-"+name
            f=d/(tag+".tsv")
            info=receipt[name]
            assert info["status"]=="sealed" and info["reads"]==info["images"]==2
            assert info["model"]=="claude-opus-5-6" and sha(f.read_bytes())==info["response"]
            assert a["prompt"]==info["prompt"]==sha(echo_pages.request(a["items"]).encode())
            rows=parse(f)
            assert [z["id"]for z in rows]==sorted(a["items"])
            assert all(z["confidence"]in QUAL for z in rows)
            targets={a["items"][z["id"]]["pin"]:z["text"]for z in rows}
            i,c=roles.pop((g,name))
            w=targets[c]
            receipts.append(dict(reader=tag,page=i,control=c,
                 exact=int(closed(CONTROL[c])in closed(w)),clear=int(closed(CONTROL[c]) in "".join(confident(w)))))
            p[i].append((tag,targets[i]))
    assert not roles and all(len(r)==4 for r in p.values())
    write(dest,"receipts",receipts)
    return {i:sorted(s)for i,s in p.items()}


def display(z):
    return [(w.text,w.clear,w.line)for j,line in enumerate(z.split("/"),1)for w in tokens(line,1,j)]


def pdftext(base):
    import pypdfium2 as pdf
    for name,(h,pages)in PDFS.items():
        assert sha((base/name).read_bytes())==h
        with pdf.PdfDocument(base/name)as d:
            words=[normalize(w)for p in pages for r in d[p-1].get_textpage().get_text_range().splitlines()[1:]
                   for w in reversed(r.split())]
        yield name,words


def plural(words):
    words=words[words.index("وعليها")+1:]
    words=words[:words.index("وامثال")]
    return words


def inventory(row):
    assert len(row)%3==0 and all(w in ("من","ومن")for w in row[::3])
    return list(zip(row[1::3],row[2::3]))


def reading(p,i,column):
    tag,z=p[i][column]
    return tag,display(z)


def panel(row,label):
    return [dict(edition=label,item=j,first=a,second=b)for j,(a,b)in enumerate(row,1)]


def spells(rows,items,probes,test,out):
    text=[[w[0]for ix in items for w in col[ix]]for col in rows]
    clear=[[w[1]for ix in items for w in col[ix]]for col in rows]
    for mark,expected in probes:
        def count(m,f):
            return sum(z[m:f]==expected[m:f] for z in text),sum(z[m:f]==expected[m:f] for z in clear)
        for j,u in enumerate(expected):
            a,b=count(j,j+1)
            out.append(dict(witness=test,check=mark,span="word",number=j+1,prediction=u,first=a,clear=b,
                            passes=int(b>=3)))
        for j in range(0,len(expected),2):
            a,b=count(j,j+2)
            out.append(dict(witness=test,check=mark,span="pair",number=j//2+1,prediction=" ".join(expected[j:j+2]),
                            first=a,clear=b,passes=int(b>=3)))
        a,b=count(0,len(expected))
        out.append(dict(witness=test,check=mark,span="sequence",number=1,prediction=" ".join(expected),
                        first=a,clear=b,passes=int(b>=3)))


def run(collection,plates,dest):
    dest.mkdir()
    p=originals(dest)
    book=next(dict(w)for pin,_,w in inclusion.readings(collection)if pin=="BB00005")
    pi=inventory(plural(normalize(book[546]).split()))
    forms=panel(pi,"PI")
    probes=[];photos=[];wordcounts=[];jewelwords=[]
    for label,w in pdftext(plates):
        forms.extend(panel(inventory(plural(w)),label))
    whole=[]
    for j in range(4):
        words=[];authors=[]
        for i in range(3):
            tag,x=reading(p,i,j)
            z=[r[0]for r in x]
            if i==0:x=x[z.index("وعليها")+1:]
            if i==2:x=x[:z.index("وامثال")]
            authors.extend([tag]*(len(x)//3))
            wordcounts.append(dict(reader=tag,page=159+i,pairs=len(inventory([r[0]for r in x]))))
            words.extend(x)
        pairs=inventory([w[0]for w in words])
        row=[]
        for k,(a,b)in enumerate(pairs):
            u,v=words[k*3+1:k*3+3]
            row.append([u,v])
            photos.append(dict(column=j+1,reader=authors[k],item=k+1,line=u[2],first=a,second=b,
                               clear1=u[1],clear2=v[1]))
        whole.append(row)
        forms.extend(panel(pairs,"print"+str(j+1)))
    spells(whole,range(9,13),[("four",FOUR)],"print",probes)
    series=[];tail=[]
    for label in dict.fromkeys(r["edition"]for r in forms):
        items=[(r["first"],r["second"]) for r in forms if r["edition"]==label]
        change=next((i for i,(_,b) in enumerate(items,1)if b.startswith("المست")),0)
        series.append(dict(source=label,pairs=len(items),first_must=change,
                           total_mut=sum(b.startswith("المت")for a,b in items),
                           total_must=sum(b.startswith("المست")for a,b in items),
                           first22=int(len(items)==22),ends22=int(change==23),
                           first_five=sum(a==v for (a,_),v in zip(items,FIRST)),
                           after20=sum(a==v for a,v in zip(items[20]+items[21],LAST))))
    for i,label in [(4,"print"),(5,"ink")]:
        variants=[]
        for j in range(4):
            tag,x=reading(p,i,j)
            w=[z[0]for z in x]
            loc=places(w,["خلق","الله","ذلك"])
            assert len(loc)==1
            k=loc[0]+3
            y=x[k:k+10]
            variants.append([y[t:t+2]for t in range(0,10,2)])
            for u,(a,b,line)in enumerate(y,1):
                jewelwords.append(dict(source=label,reader=tag,number=u,line=line,word=a,clear=b))
            before=w[:k]
            if i==4: before=[z[0]for z in reading(p,3,j)[1]]+before
            tail.append(continuation(label,tag,before,[r[0]for r in y]))
        spells(variants,range(3),[("jewels",JEWELS)],label,probes)
    pl=normalize(book[1351]).split()
    k=places(pl,["خلق","الله","ذلك"])[0]+3
    tail.append(continuation("PI","index",pl[:k],pl[k:]))
    for name,rows in [("pairs",forms),("counts",series),("lengths",wordcounts),("plural_photos",photos),
                      ("expectations",probes),("after",tail),("jewels",jewelwords)]:
        write(dest,name,rows)
    for r in series:print(*r.values())
    for r in probes:
        if r["span"]=="sequence":print(*r.values())


def continuation(label,tag,before,forms):
    assert len(before)>=50
    flank=before[-50:]
    return dict(source=label,reader=tag,before_trz=int(any("الطرز"in w for w in flank)),
                before_jrd=int(any("الجرد"in w for w in flank)),after=" ".join(forms[8:10]),
                predicted=int(forms[8:10]=="والصدف المتصادف".split()),
                alternate=int(forms[8:10]=="والثمر المتثامر".split()))


if __name__=="__main__":
    run(*(Path(f)for f in sys.argv[1:]))
