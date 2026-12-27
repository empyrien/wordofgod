import csv,sys,re
from collections import defaultdict
from unnamed_wider import letters
rows=defaultdict(list)
for r in csv.DictReader(open(sys.argv[2])):
 if r['category']=='synonym' and r['form'] in ('لا نام','بی نام','لا اسم'):
  rows[(r['pin'],r['first'])].append(r)
for line in open(sys.argv[1]):
 if not line.strip():continue

 p,k,*w=line.strip().split('\t')
 if (p,k) not in rows:continue
 norm=[letters(z) for z in w]
 for r in rows[p,k]:
  s=letters(r['form']);hits=[]
  for j,x in enumerate(norm):
   for n in range(1,4):
    if ''.join(norm[j:j+n])==s:hits.append(j)
  if hits:print(p,k,r['form'],*[ ' '.join(w[max(j-12,0):j+18]) for j in hits])
