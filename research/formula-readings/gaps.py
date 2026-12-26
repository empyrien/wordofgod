"""Test all multi-question-mark stretches, withhold whole matched units.
python3 -B gaps.py RAW OOL17_PDF OUT
"""
import re
import csv
from missing import B,chapters,primary,build,supplies,choose,fold,Path,write,sys
from red import clean,parts,PdfReader


def printed(older):
    units=parts(older)
    cues=(Path(__file__).with_suffix('.txt')).read_text().splitlines()
    page_gaps=[]
    for page,pg in enumerate(PdfReader(older).pages[1:],2):
        matches=re.findall(r'[؟?]{2,}',pg.extract_text())
        page_gaps.extend([str(page)+(f'.{k+1}' if k else '') for k in range(len(matches))])
    assert [r.split()[0]for r in cues]==page_gaps
    for s in cues:
        k,c=s.split(' ',1)
        i=int(k.split('.')[0])
        a,b=(tuple(map(fold,t.split()))for t in c.split('/'))
        u=''.join(a+b)
        options=[r['index']for r in units if r['pdf']<=i<=r['end'] and clean(u) in r['body']]
        if len(options)>1:
            # First text after the third red opening on each of these pages.
            assert not a and i in (115,124)
            j={115:242,124:262}[i]
            assert j in options
        else:j,=options
        yield k,j,a,b


def run(raw,older,out):
    paras=chapters(next(ps for h,f,l,ps in primary(raw) if h==B))
    left,right,_=build(paras,False)
    match={int(r['j']):int(r['i'])for r in csv.DictReader((out/'red-matched.csv').open())}
    guesses=[]
    for k,j,a,b in printed(older):
        hold=match.get(j,0)
        skip=paras[hold-1][0] if hold else -1
        l=supplies(left.get(a,[]),skip,b)
        r=supplies(right.get(b,[]),skip,a)
        both=choose(l,r)
        guesses.append(dict(page=k,unit=j,pair=hold or '',eligible=int(len(a)==len(b)==2),
            left_types=len(l[0]),right_types=len(r[0]),shared=len(both),
            answer=next(iter(both)) if len(both)==1 else '',known=int(j in (282,358))))
    write(out/'missing-print.csv',guesses)
    print(len(guesses),sum(r['eligible']for r in guesses),sum(r['shared']==1 for r in guesses))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
