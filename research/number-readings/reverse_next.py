"""Apply the same numbers and stopping conditions to the next paragraphs.

Run on every naturally ending match. Review membership depends only on §3.
"""
from reverse import *
from forward_cards import written
import sys


def aq_text(root):
    numbered={}
    for line in (root/"forms.tsv").open(encoding="utf8"):
        if line.startswith("BH00001\t"):
            k,n,*w=line.rstrip("\n").split("\t")
            numbered[int(n)-1]=w
    assert [len(numbered[j])for j in (3,4,5)]==[52,63,26]
    return numbered


def join_counts(path):
    groups=[]
    for j in path:
        if not groups or j!=groups[-1][-1]+1:groups.append([])
        groups[-1].append(j)
    return max(0,len(groups)-1),max((len(x)for x in groups),default=0)


def main(root,out):
    z=load(HERE/"reverse-results/occurrences.csv")
    review=load(HERE/"reverse-results/to-read.csv")
    target=aq_text(root)
    fields=("method","label","source","start")
    def key(r):
        return tuple(r[k]for k in fields)
    selected={key(r):int(r["rank"])for r in review}
    who=defaultdict(list)
    for row in z:
        if int(row["natural"]):
            who[row["source"]].append(row)
    actual=dict(picks(load(PAIRFILE)))
    output=[]
    for k,f,ends,w,v in rawbook(root):
        if k not in who:continue
        for r in who[k]:
            m,lab=r["method"],r["label"]
            numbers=rawvals(m,w,v)
            start=int(r["start"])-1
            kept,cursor,why=apply(numbers,start,len(target[3]),m)
            assert complete(why)and cursor-start==int(r["consumed"]) and kept==actual[lab]
            start_valid=True
            for section in (4,5):
                n=len(target[section])
                begun=cursor
                if start_valid:
                    idx,cursor,why=apply(numbers,begun,n,m)
                else:idx,why=(),"prior_stop"
                stop=complete(why)
                joins,longest=join_counts(idx)
                output.append(dict(method=m,label=lab,source=k,family=f,match_start=start+1,
                     review=selected.get(key(r),""),section=section,paragraph_length=n,
                     next_unit=begun+1 if start_valid else "",units_used=cursor-begun,
                     reason=why,valid=int(stop),selected=len(idx),new_joins=joins,
                     longest_copy=longest,positions=string(idx)))
                start_valid=stop and cursor<len(numbers)
    output.sort(key=lambda x:(x["method"],x["label"],x["source"],x["match_start"],x["section"]))
    assert len(output)==sum(int(q["natural"])for q in z)*2
    assert sum(bool(r["review"])for r in output)==2*len(review)
    save(out/"continuations.csv",output)
    print("All attempts and selected continuations",len(output),sum(bool(r["review"])for r in output))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
