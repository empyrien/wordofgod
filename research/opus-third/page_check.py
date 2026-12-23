"""A direct check against held page turns. Run from this study with collection and new output folder."""
import csv,sys,itertools
from pathlib import Path
from collections import defaultdict
import study as s
import lengths

# Opening coordinates in BB00012. Compare the manuscript as well as these anchors.
ANCHORS={
    71:(116,1),
    72:(120,1),
    73:(124,7),
    74:(126,160),
    75:(131,17),
    76:(133,127),
    77:(136,33),
    78:(138,7),
    79:(140,84),
    80:(142,58),
    81:(144,84),
    82:(147,17),
    83:(150,9),
    84:(153,38),
    85:(155,6),
    86:(158,34),
    87:(161,39),
    88:(165,57),
    89:(169,31),
    90:(185,1),
    91:(187,12),
    92:(190,105),
    93:(193,66),
    94:(197,76),
    95:(202,20),
    96:(206,90),
    97:(208,39),
    98:(210,35),
    99:(215,8),
    100:(217,78),
    101:(219,38),
    102:(224,3),
    103:(227,70),
    104:(231,36),
    105:(234,102),
    106:(240,39),
    107:(244,34),
}
# INBA 60 handwritten page, one-based line. Treat start anywhere within that line.
ACROSS={71:(100,2),83:(114,7),95:(132,14),107:(148,11)}
# The title region and first words occupy several lines on p.57. See page-check.md.
BOUNDS60=((57,3,6),(71,11,11))
METRICS=('written','joined','letters')
CUT=12


def count(words):
    return {'written':len(words),'joined':len(words)-words.count('و'),'letters':sum(map(len,words))}


def even(lo,hi):
    return [k for k in range(2,25,2) if lo<=k<=hi]


def transit(unit,base):
    lo=unit/max(base)
    hi=unit/min(base)
    avg=unit/(sum(base)/len(base))
    return {'min_pages':lo,'estimated_pages':avg,'max_pages':hi,
            'error_from_12':avg-CUT,'even':even(lo,hi)}


def witness60():
    def point(p,j):
        return (p+(j-1)/18,p+j/18)
    def between(a,b):
        return b[0]-a[1],sum(b)/2-sum(a)/2,b[1]-a[0]
    spans=[]
    for i in (71,83,95):
        spans.append(between(point(*ACROSS[i]),point(*ACROSS[i+CUT])))
    entry,exit=BOUNDS60
    lead=between((point(*entry[:2])[0],point(entry[0],entry[2])[1]),point(*exit[:2]))
    ratios=[[CUT/t for t in reversed(a)] for a in spans]
    totals=lengths.plate_lengths()
    after=[lengths.add(totals[p])['letters'] for p in lengths.COPIES]
    base=[lengths.add(totals[p])['letters'] for p in lengths.PAGES]
    ending=(min(after)/max(base),(sum(after)/len(after))/(sum(base)/len(base)),max(after)/min(base))
    def apply(r):
        return [e+p*t for e,p,t in zip(ending,lead,r)]
    return {'copied_pages':spans,'ratios':ratios,'opening':lead,'ending':ending,
            'interval_predictions':[apply(r) for r in ratios],
            'mean_ratio_prediction':apply([sum(x)/len(x) for x in zip(*ratios)]),
            'pooled_prediction':apply([36/sum(x) for x in zip(*spans)][::-1])}


def number(root):
    sys.path.insert(0,str(s.HERE.parent/'all-records'))
    import inclusion
    d=next(dict(q) for pin,_,q in inclusion.readings(root) if pin=='BB00012')
    return {(i,j):w for i,q in d.items() for j,w in enumerate(s.normalize(q).split(),1)}


def run(root,dest):
    dest.mkdir()
    seq=number(root)
    assert len(ANCHORS)==37 and list(ANCHORS.values())==sorted(set(ANCHORS.values()))
    assert all(z in seq for z in ANCHORS.values())
    def clip(i,j):
        return [w for z,w in seq.items() if ANCHORS[i]<=z<ANCHORS[j]]
    pages={n:count(clip(n,n+1)) for n in range(71,107)}
    base=lengths.plate_lengths()
    with (dest/'pages.csv').open('x') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['INBA98','paragraph','word','indexed_start',*METRICS,'outside_screen'])
        for i,(p,j) in ANCHORS.items():
            phrase=' '.join(seq[a] for a in list(seq)[list(seq).index((p,j)):][:8])
            rec=pages.get(i)
            data=[rec[m] for m in METRICS]+[rec['letters']>1353 or rec['letters']<394] if rec else ['']*4
            writer.writerow([i,p,j,phrase,*data])
    checks={}
    for m in METRICS:
        reference=[lengths.add(base[k])[m] for k in lengths.PAGES]
        checks[m]={}
        for i in (71,83,95):
            length=count(clip(i,i+CUT))[m]
            assert length==sum(pages[q][m] for q in range(i,i+CUT))
            trial=transit(length,reference)
            checks[m][i]={'extent':length,**trial}
            print(i,m,length,round(trial['estimated_pages'],2),trial['even'])
    # Repeat the missing-text *range* under the envelope of all observed window averages.
    initial,_=lengths.inventory(root)
    sizes=lengths.analysis(base,initial)['comparisons']
    bigger={}
    for m in METRICS:
        original=[lengths.add(base[k])[m] for k in lengths.PAGES]
        broad=original+[q['extent']/CUT for q in checks[m].values()]
        bounds=next(x for x in sizes if x['metric']==m and x['with_heading'])
        lo=bounds['extent_min']/max(broad)
        hi=bounds['extent_max']/min(broad)
        bigger[m]=dict(min_pages=lo,max_pages=hi,even=even(lo,hi))
    preliminary=witness60()
    print('new bounds',bigger)
    print('INBA60',preliminary)
    s.save_json(dest/'page-check.json',{'intervals':checks,'wider':bigger,'INBA60':preliminary})


if __name__=='__main__':
    run(*(Path(x) for x in sys.argv[1:]))
