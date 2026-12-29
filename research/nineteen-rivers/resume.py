"""Run the fixed return-order study. python3 -B resume.py RAW OUT [BH BB AB]"""
from contextlib import redirect_stdout
from pathlib import Path
from io import StringIO
import random,sys
from springs import fold,read,write
import resumption as experiment


def records(raw,author):
    from itertools import groupby
    meta={q['pin']:q for q in read(raw/'records.csv')}
    for h,rows in groupby((line.split() for line in (raw/'forms.tsv').open()
                          if line.startswith(author)),lambda r:r[0]):
        units=[(int(p),list(map(fold,t))) for _,p,*t in rows if t]
        if units:yield h,meta[h]['family'],units


def run(raw,out,author):
    dest=out/('resume-'+author+'.txt')
    log=StringIO()
    with redirect_stdout(log):
        result,sites=experiment.analyse(records(raw,author))
        print(result)
    info=log.getvalue()
    if author=='BH':assert 'discovery passage: 1\n' in info
    dest.write_text(info)
    print(info,end='',flush=True)
    if sites:
        sample=set(random.Random(168377).sample(range(len(sites)),30)) if result=='SUPPORT' else set()
        rows=[dict(id=i,work=w,family=f,start=a+1,check=int(i in sample),arm=arm,
                   word1=x,word2=y,orientation=d)
              for i,(f,w,a,s,c) in enumerate(sites)
              for arm,items in [('series',s),('comparison',c)] for x,y,d in items]
        write(out/f'resume-{author}.csv',' '.join(rows[0]),rows)
    return result


def example(raw,out):
    with redirect_stdout(StringIO()):
        works=experiment.prepare(records(raw,'BH'),())
    freq=experiment.famfreq(works)
    cap=experiment.COMMON*len({f for _,f,t in works})
    ts=next(t for h,f,t in works if h=='BH11741')
    data=[]
    for i,j in experiment.series(ts):
        cells=experiment.links(ts,i,j,freq,cap)
        data.append(dict(first=i+1,end=j,count=len(cells),
                first_word=' '.join(a for a,b,d in cells),second_word=' '.join(b for a,b,d in cells),
                orientation=' '.join(str(d) for a,b,d in cells)))
    print('Diagnostic only',data,flush=True)
    if data:write(out/'resume-example.csv',' '.join(data[0]),data)


if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:3])
    for a in sys.argv[3:] or ['BH','BB','AB']:
        print(a,flush=True)
        run(raw,out,a)
        if a=='BH':example(raw,out)
