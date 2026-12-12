"""Compare the attribute slots and named letters in the paired prayers."""
import json
from prayers import Path, sys, records, normalize, paragraphs, save, HERE

ORDER=["BB00236","BB00230","BB00251","BB00168"]


def study(folder):
    data=json.loads((HERE/"attributes.json").read_bytes())["ذات"]["BB"]["records"]
    expected={row["letter"]:row["attribute"] for row in data["BB00236"]}
    out={}
    assert len(expected)==28
    for pin in ORDER:
        _,_,raw=next(records(folder,pin))
        ps=[normalize(p).split() for p in paragraphs(raw)]
        after=pin in ORDER[2:]
        result=[]
        for row in data[pin]:
            w=ps[row["p"]-1]
            j=row["marker"]-1
            assert w[j]=="ذات" and w[j+1]==row["name"]
            i=next((k for k in range(j+2,len(w)) if w[k] in ("التي","الذي")),None)
            attr=(w[i-1] if i else "") if after else row["attribute"]
            faith=[k for k,x in enumerate(w) if x in ("يؤمن","يوءمن")]
            polarity=len(faith)==1 and ((w[faith[0]-1]=="لم")==after)
            c=row["letter"]
            result.append(dict(p=row["p"],letter=c,attribute=attr,word_expected=expected[c],
                        same_letter=attr[1:2]==c,same_word=attr==expected[c],polarity=polarity))
        def totals(r):
            return dict(n=len(r),**{k:sum(x[k] for x in r) for k in ("same_letter","same_word","polarity")})
        out[pin]=dict(rows=result,full=totals(result),without_second=totals(result[:1]+result[2:]))
        print(pin,out[pin]["full"],out[pin]["without_second"])
        print([(x["p"],x["letter"],x["attribute"],x["word_expected"]) for x in result if not x["same_word"]])
    return out


if __name__=="__main__":
    save("mirror.json",study(Path(sys.argv[1])))
