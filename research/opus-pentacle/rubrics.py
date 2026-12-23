"""Audit the address divisions. See rubric-plan.md.

Do not rewrite an electronic source. A row with supplied division is identified,
and variant print readings are counted separately. The heading يا in 11 of
ET05 is never counted as an invocation in the column 'addresses'.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from fifty_five import SPEC, legacy, mark_list, txt

TENS = " يكلمنسعفص"
UNITS = " ابجدهوزحط"
ORDINAL = "- الحادي الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع".split()
DECADE = "- - العشرون الثلاثون الاربعون الخمسون الستون السبعون الثمانون التسعون".split()
KNOWN = {
    ("IT07",14): "يا دليل المتحيرين",
    ("IT07",19): "يا من لا ينظر الا بره",
    ("IT07",99): "يا من لا تشغله سمع",
}
EXPANSION = {71:"دعائم الاسلام",91:"الاستبصار"}


def heading(src,n):
    if n==1:
        return ""
    if n==100:
        return "المائة"
    t,u=divmod(n,10)
    if src=="ET05":
        return (TENS[t]+UNITS[u]).strip()
    if n==10:
        return "العاشر"
    if n<10:
        return ORDINAL[n]
    if n<20:
        return ORDINAL[u]+" عشر"
    if u==0:
        return DECADE[t]
    return ORDINAL[u]+" و"+DECADE[t]


def divide(words,src):
    # A possible opening never relies on division by ten. Headings may
    # precede a special prayer introduction or an unmarked series.
    end=-1
    for n in range(1,101):
        label=heading(src,n)
        if n==1:
            yield 0,0,label,"trimmed to prayer start"
            end=0
            continue
        if (src,n) in KNOWN:
            needle=KNOWN[src,n].split()
            matches=[k for k in range(end+1,len(words)) if words[k:k+len(needle)]==needle]
            assert len(matches)==1, (n,matches)
            end, = matches
            yield end,end,"","inferred from "+KNOWN[src,n]
            continue
        has_expansion=src=="ET05" and n in EXPANSION
        actual=EXPANSION[n] if has_expansion else label
        seq=actual.split()
        result=None
        for k in range(end+1,len(words)):
            if words[k:k+len(seq)]!=seq:
                continue
            j=k+len(seq)
            if words[j]=="اللهم":
                assert words[j+1]=="اني" and words[j+2] in ("اسئلك","اسالك"), (src,n,words[k:k+8])
                j+=3
                if words[j]=="باسمك":
                    j+=1
            if words[j] in ("يا","يامن"):
                result=k,j
                break
        if result is None:
            raise ValueError((src,n,label,end))
        k,end=result
        yield k,end,actual,"expanded, expected "+label if has_expansion else "present"


def split(work,src):
    w,loc=legacy(work,src)
    starts=list(divide(w,src))
    starts.append((len(w),len(w),"",""))
    rows=[]
    total=rank=0
    counts=[]
    for n,((h,i,label,state),(stop,_,_,_)) in enumerate(zip(starts,starts[1:]),1):
        parts=w[i:stop]
        cues=parts.count("يا")
        together=parts.count("يامن")
        a=cues+together
        markers=list(mark_list(parts,True))
        c=len(markers)
        if not 8<=a<=11:
            raise ValueError((src,n,h,i,stop,parts[:6],parts[-6:],a))
        rows.append([src,n,loc[i],label,state,cues,together,a,c,total+1,rank+1 if c else "",
                     int(parts[0]=="يامن")," ".join(parts[:4])])
        counts.append(a)
        total+=a
        rank+=c
    assert total==w.count("يا")+w.count("يامن")-int(src=="ET05")
    assert rank==len(list(mark_list(w,True)))
    return rows,counts


# Count every vertical insertion distinctly. This is a collation, not an
# automatic transcription of an image. Do not project the margin into an
# earlier text. Coordinates and proposed readings are documented separately.
BODY = {12:1,18:1,19:2,38:1}
MARGINS = {6:1,60:1,81:1,90:1,94:1}


def report(distribution,at,labels):
    return dict(addresses=sum(distribution),neq10={i:k for i,k in enumerate(distribution,1) if k!=10},
                section37=1+sum(distribution[:36]), section55=1+sum(distribution[:54]),
                markers=sum(at),first37=sum(at[:36])+1,final37=sum(at[:37]),
                middle=1+(sum(at)-1)/2, first55=sum(at[:54])+1,
                first37_as_written=labels)


def main(work,out):
    out.mkdir(parents=True,exist_ok=True)
    table,status=[],{}
    for name in SPEC:
        rows,count=split(work,name)
        table+=rows
        marks=[r[8] for r in rows]
        literal_37=1+sum(r[5] for r in rows[:36])+int(name=="ET05")
        status[name]=report(count,marks,literal_37)
        if name=="IT07":
            for margins in [False,True]:
                # Substitutions in one or more predicates do not add markers.
                cnt=[a+BODY.get(i,0)+int(margins)*MARGINS.get(i,0) for i,a in enumerate(count,1)]
                mn=[a+int(margins and i in (6,94)) for i,a in enumerate(marks,1)]
                status["parallel_print_"+("with_margins" if margins else "body_only")]=report(cnt,mn,None)
    txt(table,out,"headings.csv","edition section first_location header header_state free joined addresses occurrences ordinal first_rank starts_joined beginning")
    (out/"rubric-counts.json").write_text(json.dumps(status,ensure_ascii=False,sort_keys=True,indent=2)+"\n",
                                           encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    main(args.work,args.out)
