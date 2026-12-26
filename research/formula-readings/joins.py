"""Call slotjoins with a trace of the two decisions. Never output raw joins.
python3 -B joins.py RAW OUTPUT
"""
import json,sys
from pathlib import Path
import hashlib,io
from contextlib import redirect_stdout
from collections import Counter
import numpy as np
from measure import primary,write
import slotjoins as s


def audit(it):
    raw=s.series
    make=s.matrices
    test=s.test
    cut=s.holm
    lengths=Counter()
    info=[]
    tables=[]
    def series(T,closer):
        r=raw(T,closer)
        lengths[len(r)]+=1
        return r
    def matrices(flat,fold,cls,series):
        data=make(flat,fold,cls,series)
        if not tables:
            # Re-run the opening call, one work per test fold at a time.
            # Reserve pairs are never present in this dictionary.
            for f in sorted(set(f for f,_ in series.values())):
                b={w:p for w,p in series.items() if p[0]==f}
                sub=make(flat,fold,cls,b)
                for w,m in sub.items():np.testing.assert_array_equal(m,data[w])
        tables.append(data)
        return data
    def holm(ws,rng):
        trial=len(tables)
        clone=np.random.default_rng()
        clone.bit_generator.state=rng.bit_generator.state
        ranked=sorted((test(w,clone,9999+100*len(ws)),key) for key,w in ws.items())
        passed=cut(ws,rng)
        accum=0.0
        for i,(p,k) in enumerate(ranked):
            accum=max(accum,min(1.0,p*(len(ws)-i)))
            m=ws[k]
            r=dict(stage=trial,work=k,pairs=len(m),raw=p,holm=accum,passed=int(k in passed),
                   statistic=np.trace(m).item(),positive=int((np.diag(m)>0).sum()),
                   zero=int((np.diag(m)==0).sum()))
            assert r['passed']==int(accum<=.05)
            info.append(r)
        return passed
    try:
        s.series=series
        s.matrices=matrices
        s.holm=holm
        with redirect_stdout(io.StringIO()) as buf:
            wins=s.run(it)
        report=buf.getvalue().splitlines()
    finally:
        s.holm=cut;s.matrices=make;s.series=raw
    assert len(tables)==2
    stats=dict(report=report,families=lengths.total(),has_series=lengths.total()-lengths[0],
        at_least_38=sum(v for k,v in lengths.items() if k>=38),longest=max(lengths),
        testable=len(tables[0]),opened_pass=len(tables[1]),both=wins,
        lengths=dict(sorted(lengths.items())))
    return stats,info


def main(raw,out):
    stats,tests=audit(primary(raw))
    print({k:v for k,v in stats.items() if k!='lengths'})
    (out/'joins.json').write_text(json.dumps(stats,indent=2)+'\n')
    write(out/'joins-tests.csv',tests)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
