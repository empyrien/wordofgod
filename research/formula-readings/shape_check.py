"""Check whether two semantically different readings receive identical scores.
python3 -B shape_check.py .work/collection
Only invented text is printed.
"""
import itertools,sys
from pathlib import Path
import bab_seams as b
from shape_run import sources


def main(folder):
    ref=b.cola(dict(sources(folder))['BH00005'].decode('utf-8-sig'))
    judge=b.judge(ref[:len(ref)*4//5])
    def scores(text):
        ps=b.select(b.cola(text))
        print(' | '.join(' '.join(p)for p in ps))
        assert len(ps)==4
        return [sum(judge(x[-1],y[0])for x,y in zip(v,v[1:])) for v in itertools.permutations(ps)]
    other=b.TOY.replace('مشيت بنور القلب','زرعت بذور العنب')
    assert other!=b.TOY
    a=scores(b.TOY);z=scores(other)
    print(len(a),'orders,',len(set(a)),'scores,',sum(x!=y for x,y in zip(a,z)),'differences')
    assert a==z and len(set(a))>1


if __name__=='__main__':main(Path(sys.argv[1]))
