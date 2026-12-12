"""Read only the single public BB00005 record from the PI_browser checkout."""
import hashlib
import re
import sys
import tarfile
from pathlib import Path

archive = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / 'PI_browser/data/collection/original-0.tar'
with tarfile.open(archive) as collection:
    data = collection.extractfile('original_texts - copy/BB00005.txt').read()
print('BB00005 SHA-256', hashlib.sha256(data).hexdigest())
pars = [''] + [s.strip() for s in data.decode().splitlines() if s.strip()]

def words(s):
    s = re.sub('[ـ\u064b-\u065f\u0670]', '', s.translate(str.maketrans('کی','كي')))
    return s.split()

def ending(i):
    return words(pars[i])[-3:]

def forms(noun):
    if noun.startswith('ال') and len(noun) == 5:
        x, y, z = noun[2:]
        return ['الم'+x+'ت'+y+z, 'المت'+x+'ا'+y+z]
    return []

source = list(range(1205,1221))
window = list(range(1221,1305))
def starts(i, formula):
    text = words(pars[i])
    return text[:2] == formula or text[:3] == ['قل']+formula

def score(first):
    pairs = [(ending(s),ending(i)) for s,i in zip(source,range(first,first+16))]
    return [sum(a == b for a,b in pairs), sum(a[-1] == b[-1] for a,b in pairs),
            sum(a[0] == b[0] for a,b in pairs), sum(forms(b[0]) == b[1:] for _,b in pairs),
            sum(a[0] == b[0] and forms(b[0]) == b[1:] for a,b in pairs)]

for formula in ['سبحان الله','الحمد لله']:
    first = next((i for i in window if starts(i,formula.split())),None)
    print(formula, 'first',first,'scores',score(first) if first and first+15 in window else [0]*5)
print('Displaced triples',[(s,i) for s in source for i in window if ending(s) == ending(i)])
print('Displaced final words',[(s,i) for s in source for i in window if ending(s)[-1] == ending(i)[-1]])
print('Best contiguous triple score',max(score(i)[0] for i in window[:-15]))
print('Series lengths',sum(pars[i].count('بسم الله') for i in [1194,1195]),
      len(re.findall('بالله الله|باله الله|بالله ا لله',pars[1196])))
for i in [1195,1196]:
    tail = re.split('بسم الله |بالله الله |باله الله |بالله ا لله ',pars[i])[1:]
    print(i, [y.split()[-1] for y in tail[-13:]])

# Exploratory check of the actual continuation, allowing spacing in شاءالله.
for lo,hi in [(1205,1220),(1221,1300)]:
    eligible = correct = 0
    for i in range(lo,hi+1):
        row = words(pars[i])
        triple = row[row.index('ذلك')+1:]
        if i == 1300:
            triple = triple[:triple.index('فلتتفكرن')]
        if len(triple) == 2:
            print('Short line',i, *triple,'predicted insertion', forms(triple[0])[0])
        predicted = forms(triple[0])
        if predicted:
            eligible += 1
            correct += int(predicted == triple[1:])
    print(lo,hi,'eligible',eligible,'exact pairs',correct)
