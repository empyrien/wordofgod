"""All repetitions and shapes in the first 84 varying rows. No fitted probabilities.
python3 -B same_line.py OUTPUT
"""
from collections import defaultdict,Counter
from itertools import combinations
from pathlib import Path
import sys
from daily import evidence,comparisons,ocean,TERMINAL,fold,read,write,DATA

# Stripped skeleton is deliberately coarse. The optional enlarged version
# also conflates final and isolated letters with distinct shapes.
BASE=('بتث','جحخ','دذ','رز','سش','صض','طظ','عغ')
EXTRA=('بتثنيپ','جحخچ','دذ','رزژ','سش','صض','طظ','عغ','فق')


def shape(word,key='plain'):
    if not word:return ''
    if key=='joined':
        # Medial and initial forms of b/n/y and q/f have one base shape.
        return shape(word[:-1],'broad')+shape(word[-1],'dots')
    groups={'plain':(), 'dots':BASE, 'broad':EXTRA}[key]
    return word.translate(str.maketrans({c:g[0] for g in groups for c in g}))


def repeats(words,n,config,limit):
    d=defaultdict(list)
    for i in range(1,limit-n+2):
        row=tuple(shape(words.get(i+j,''),config) for j in range(n))
        if all(row):d[row].append(i)
    return sorted((a,b) for k in d for a,b in combinations(d[k],2))


def main(out):
    out.mkdir(exist_ok=True,parents=True)
    raw,labels=evidence()
    base=comparisons()['opening']
    forms=ocean(base)['first_basmala']
    names=read(DATA/'masked.csv')
    assert len(names)==80
    for lab in ('C','D'):
        # Isolated FIRST words. Do not apply the extra letters in the margin.
        ins={int(r['day']):fold(r['first']) for r in names if r['reader']==lab and r['sample']=='name'}
        assert len(ins)==24
        labels[lab]=ins
        labels['lead_plus_'+lab]={**labels['lead'],**ins}
    labels['lead_first']={**labels['lead'],69:'اسمع'}
    labels['summary']=base
    labels['table_basmala']=forms
    assert forms[38]=='اشدد' and forms[68]=='اسدد'
    rows=[]
    for lab,words in labels.items():
        n=86 if lab in ('summary','table_basmala') else TERMINAL
        for style in ['plain','dots','joined','broad']:
            for k in range(1,5):
                pairs=repeats(words,k,style,n)
                ok=sum(all(words.get(i+j,'') for j in range(k)) for i in range(1,n-k+2))
                same=[(i,j) for i,j in pairs if j-i==30]
                rows.append(dict(reader=lab,kind=style,length=k,available=ok,total=len(pairs),
                    thirty=len(same),positions=' '.join(f'{i}-{j}' for i,j in pairs)))
                if style=='plain' and 2<=k<=3:print(lab,k,ok,len(pairs),pairs[:12])
    write(out/'repeats.csv',' '.join(rows[0]),rows)
    candidates=[]
    for lab,words in [('summary',base),('table_basmala',forms)]:
        for style in ['dots','joined','broad']:
            ab=[(i,j) for i,j in repeats(words,1,style,86) if words[i]!=words[j]]
            for i,j in ab:
                candidates.append(dict(source=lab,style=style,i=i,j=j,distance=j-i,
                                       left=words[i],right=words[j]))
    write(out/'lookalikes.csv',' '.join(candidates[0]),candidates)
    print(Counter((a['source'],a['style']) for a in candidates))
    a=labels['D']
    assert repeats(a,3,'plain',TERMINAL)==[(37,67)]
    assert repeats(labels['C'],2,'plain',TERMINAL)==[(38,68)]


if __name__=='__main__':main(Path(sys.argv[1]))
