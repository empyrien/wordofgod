"""After the calls are recorded, open recipient labels. No names exported."""
from collections import Counter,defaultdict
from math import comb
from pathlib import Path
import json
import re
import unicodedata
import sys
from context import read,write

# Metadata labels are only proxies. Do not treat 'son of X' as a letter to X.
GROUP = re.compile(r'\b(et al|and|others|friends|people|assembly|group|community|believers|followers|'
                   r'someone|unknown|unidentified|anonymous|unspecified|inhabitants|residents|person|'
                   r'companions|pilgrims|servants|committee|sons|daughters|baha is|bahais)\b')


def clean(s):
    return ' '.join(re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s.lower())
                           .encode('ascii','ignore').decode()).split())


def significance(hits,losses):
    n=hits+losses
    return sum(comb(n,i) for i in range(hits,n+1))/(1<<n)


def compare(raw,out):
    source={r['PIN']:r for r in read(raw/'catalog.csv')}
    calls=defaultdict(dict)
    for r in read(out/'calls.csv'):
        calls[int(r['trial'])][r['arm']]=r
    d=Counter()
    records=[]
    for k in sorted(calls):
        if not k:continue
        pair=calls[k]
        first=pair['pointer']
        name=clean(source[first['source']]['Recipient'])
        scope='named' if name else 'unlabelled'
        if name and GROUP.search(name):scope='group'
        def result(arm):
            if arm not in pair:return ''
            row=pair[arm]
            if not name:return ''
            return int(row['call']=='1' and clean(source[row['target']]['Recipient'])==name)
        a,b=result('pointer'),result('matched')
        records.append(dict(trial=k,source=first['source'],kind=scope,
                            paired=int('matched' in pair),pointer=a,matched=b))
        d[scope]+=1
        if 'matched' in pair and scope=='named':
            d['paired_named']+=1
            d['real_calls']+=int(first['call'])
            d['comparison_calls']+=int(pair['matched']['call'])
            d['real_correct']+=a
            d['comparison_correct']+=b
            d['win']+=int(a>b)
            d['loss']+=int(b>a)
            d['tie']+=int(a==b)
    d['one_sided']=significance(d['win'],d['loss'])
    d['discordant']=d['win']+d['loss']
    d['passed']=d['discordant']>=10 and d['one_sided']<=.01
    write(out/'labels.csv','trial source kind paired pointer matched',records)
    txt=json.dumps(d,indent=2,sort_keys=True)
    (out/'score.json').write_text(txt+'\n')
    print(txt)


if __name__=='__main__':
    assert significance(9,1)==11/1024
    compare(*map(Path,sys.argv[1:]))
