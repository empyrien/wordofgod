"""Reproduce the added-word experiment. python3 -B retrieval.py RAW OUT [BH BB AB]"""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import added
from resume import records
from springs import write


def run(raw,out,author):
    buf=StringIO()
    with redirect_stdout(buf):
        verdict,sites=added.analyse(records(raw,author))
        print(verdict)
    log=buf.getvalue()
    print(author,log,flush=True)
    if author=='BH':assert 'discovery passage: 1\n' in log
    (out/('added-'+author+'.txt')).write_text(log)
    if not sites:return
    rows=[]
    for word,fam,(lost,new),donors in sites:
        one=dict(family=fam,word=word,losses=len(lost),gains=len(new),donors=len(donors))
        for side,k in enumerate(('loss','gain')):
            votes=Counter(t for other,pair in donors for t in pair[side])
            v=max(votes.values())
            top={t for t,n in votes.items() if n==v}
            one.update({k+'_votes':v,k+'_ties':len(top),k+'_correct':len(top & new)})
        rows.append(one)
    assert len({(z['word'],z['family']) for z in rows})==len(rows)
    write(out/('added-'+author+'.csv'),' '.join(rows[0]),rows)


if __name__=='__main__':
    for author in sys.argv[3:] or ('BH','BB','AB'):
        run(Path(sys.argv[1]),Path(sys.argv[2]),author)
