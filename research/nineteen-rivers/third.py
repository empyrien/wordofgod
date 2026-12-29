"""The short calendar and five competing columns. No sequence alignment.
python3 -B third.py RAW OUTPUT [PRIVATE_NOTES]
"""
from paris import transcribed, MASTER, read, write, raw_text, fold, Path, INSERTS
import sys

MONTHS=range(1,20)
PATHS={'end_IV':(75,'عاون جازل'),'IX_X':(168,'فالق راتق فاتق سابق سامق'),
       'X':(186,'كابر باذخ'),'XIV':(250,'صالب'),'XVI':(289,'زادد')}
# One-based places *after* the initial two words of each paragraph.
# Exclusions in the hypotheses below are NEVER used in the primary comparison.
VARIANTS={5:((1,2,4),(1,2,5)),6:((17,18,19),),12:((2,),)}
def index(r,k):
    return 19*(r-1)+k


def comparisons():
    master=read(MASTER)
    assert [int(t['row']) for t in master]==list(range(1,362))
    tests={k:{i:fold(t[k]) for i,t in enumerate(master,1)}
           for k in ('opening','closing_1','closing_2','closing_3')}
    tests['Paris']=transcribed()[0]
    return tests


def maps(i):
    return {'same':i,'before':i-1,'after':i+1,'reverse':362-i,
            'reverse_inside_month':19*((i-1)//19)+19-((i-1)%19)}


def matrices():
    return ('complete_months','literal_slots','edited_sensitivity','alternative_5')


def selections(words,mode):
    for month,seq in words.items():
        if mode=='complete_months' and len(seq)!=19:continue
        omitted=()
        if month in VARIANTS and mode in matrices()[2:]:
            omitted=VARIANTS[month][int(mode=='alternative_5' and month==5)]
        cells=[(j,w) for j,w in enumerate(seq,1) if j not in omitted]
        if mode!='literal_slots':
            assert len(cells)==19
        for day,(j,w) in enumerate(cells[:19],1):
            yield index(month,day),j+2,w


def totals(tag,seq,t,writer):
    for option,ref in t.items():
        score={k:sum(ref.get(maps(i)[k])==w for i,w in seq.items()) for k in maps(1)}
        pairs=[i for i in seq if i%19==0 and i+1 in seq]
        n=sum(all(seq[j]==ref[j] for j in (i,i+1)) for i in pairs)
        writer.append(dict(selection=tag,word=option,n=len(seq),**score,boundaries=len(pairs),
                           both=n))
        if option=='closing_2':print(writer[-1])


def main(raw,out,private=None):
    words={i:list(map(fold,v[2:])) for i,v in raw_text(raw,'BB00352').items()}
    assert sorted(words)==list(MONTHS)
    assert {i:len(v) for i,v in words.items() if len(v)!=19}=={5:22,6:22,12:20}
    print('after headers',sum(map(len,words.values())),[len(v) for v in words.values()])
    tests=comparisons()
    pairs=[]
    report=[]
    notes=private.open('w') if private else None
    for mode in matrices():
        values={i:w for i,j,w in selections(words,mode)}
        for i,j,w in selections(words,mode):
            r,k=divmod(i-1,19)
            hit={name:int(w==ref[i]) for name,ref in tests.items()}
            pairs.append(dict(selection=mode,position=i,month=r+1,day=k+1,word=j,
                              added=int(i in INSERTS),**hit))
            if notes and not hit['closing_2']:
                print(mode,i,r+1,k+1,j,w,tests['closing_2'][i],file=notes)
        subsets={'after_1':{i:w for i,w in values.items() if i>19},'all':values,
                 'additions':{i:w for i,w in values.items() if i in INSERTS}}
        if mode=='complete_months':subsets['seen_1']={i:w for i,w in values.items() if i<=19}
        for key,seq in subsets.items():
            totals(f'{mode}_{key}',seq,tests,report)
    by_pos={i:w for i,_,w in selections(words,'complete_months')}
    targets=[]
    for label,(i,guess) in PATHS.items():
        expected=list(map(fold,guess.split()))
        got=[by_pos[k] for k in range(i,i+len(expected))]
        targets.append(dict(group=label,start=i,words=len(got),forecast=' '.join(expected),
                             exact=int(expected==got),different=' '.join(str(i+k)
                                  for k,(a,b) in enumerate(zip(expected,got)) if a!=b)))
        if notes:print(label,expected,got,file=notes)
    print('exact predictions',sum(r['exact'] for r in targets),'/',len(targets))
    if notes:notes.close()
    out.mkdir(exist_ok=True,parents=True)
    for f,rows in [('short',pairs),('short-totals',report),('forecasts',targets)]:
        write(out/(f+'.csv'),' '.join(rows[0]),rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
