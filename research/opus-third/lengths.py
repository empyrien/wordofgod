"""Conditional space occupied by two text blocks. See catchword-plan.md and inside-page-plan.md."""
from collections import defaultdict, Counter
from pathlib import Path
import csv,sys,itertools
import study as s

FOLDER=s.HERE/'trial'/'edges'
PAGES=['45','46','47','48','49','50']
COPIES=['Berlin','Princeton']
VIEWS=['written','joined','separated','letters']


def plate_lengths():
    pages=defaultdict(list)
    for row in s.table(FOLDER/'lengths.csv',['page','line',*VIEWS,'lengths']):
        n=row['page']
        assert int(row['line'])==1+len(pages[n])
        sizes=row['lengths'].split()
        # The only single letters in the field transcription are two lone waws.
        observed=(len(sizes),len(sizes)-sizes.count('1'),len(sizes)+sum(v.startswith('+') for v in sizes),sum(map(int,sizes)))
        assert tuple(int(row[k]) for k in VIEWS)==observed
        pages[n].append(dict(zip(VIEWS,observed)))
    assert list(pages)==PAGES+COPIES
    assert [len(pages[n]) for n in pages]==[16]*6+[13,8]
    return pages


def inventory(folder):
    sys.path.insert(0,str(s.HERE.parent/'all-records'))
    import inclusion
    d=next(dict(q) for pin,_,q in inclusion.readings(folder) if pin=='BB00012')
    base=' '.join(d[i] for i in range(1,40)).split()
    last=d[40].split()
    assert last[45:50]==['مملوك','احد','احدا','من','دون']
    def view(t):
        w=s.normalize(' '.join(t)).split()
        assert sum(x==s.END for x in w)==0
        return dict(written=len(w), joined=len(w)-w.count('و'),
                    separated=len(w),letters=sum(map(len,w)))
    # Keep the editor's division of waw here, apart from the joined count.
    ranges={i:view(base+last[:i]) for i in (46,47)}
    extras=[z for z in s.normalize(' '.join(base+last[:47])).split() if len(z)>1 and z.startswith('و')]
    return ranges,dict(Counter(extras))


def add(lines):
    return {k:sum(r[k] for r in lines) for k in VIEWS}


def analysis(pages,initial):
    totals={p:add(ls) for p,ls in pages.items()}
    tests=[]
    for view,heading in itertools.product(VIEWS,[True,False]):
        perc={}
        for p in PAGES:
            lines=pages[p]
            if not heading and p=='48':
                lines=lines[:13]+lines[14:]
            perc[p]=add(lines)[view]/len(lines)
        n=list(perc.values())
        lo=min(initial[i][view]+totals[p][view] for i in initial for p in COPIES)
        hi=max(initial[i][view]+totals[p][view] for i in initial for p in COPIES)
        fits={str(t):lo<=16*t*max(n) and hi>=16*t*min(n) for t in range(2,25,2)}
        tests.append(dict(metric=view,with_heading=heading,per_line=perc,
                          extent_min=lo,extent_max=hi,even_pages=fits,
                          min_pages=lo/max(n)/16,max_pages=hi/min(n)/16,
                          mean_density_pages=(lo+hi)/2/(sum(n)/len(n))/16))
    return {'pages':totals,'estimated_epistle':initial,'comparisons':tests}


def run(root,out):
    initial,extras=inventory(root)
    report=analysis(plate_lengths(),initial)
    report['inventory_initial_waws_not_separate']=extras
    s.save_json(out,report)
    print(report['pages'])
    print(initial)
    for r in report['comparisons']:
        print(r['metric'],r['with_heading'],r['extent_min'],r['extent_max'],
              *(round(r[z],2) for z in ('min_pages','mean_density_pages','max_pages')),
              [int(k) for k,v in r['even_pages'].items() if v])


if __name__=='__main__':
    run(*(Path(x) for x in sys.argv[1:]))
