"""Compare every added span with the prepared works and the other transcriptions.
python3 -B compare.py RAW DOCUMENTS SCREEN OUT
"""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
from scan import K,U,read,sources


def clusters(rows):
    parent=list(range(len(rows)))
    def root(i):
        while parent[i]!=i:
            i=parent[i]
        return i
    for i,r in enumerate(rows):
        for j in range(i):
            s=rows[j]
            if r['v']==s['v'] and 2*(min(r['wb'],s['wb'])-max(r['wa'],s['wa']))>=min(r['added'],s['added']):
                parent[root(i)]=root(j)
    return [root(i)+1 for i in range(len(rows))]


class Index:
    def __init__(self,raw,rows):
        self.rows=rows
        self.fam={r['pin']:r['family'] for r in csv.DictReader((raw/'records.csv').open())}
        self.anchors=defaultdict(set)
        self.lengths=defaultdict(set)
        self.sides={}
        self.gaps={}
        self.targets=defaultdict(list)
        self.covered=[bytearray(r['added']) for r in rows]
        self.windows=defaultdict(list)
        self.seen=defaultdict(set)
        self.scores=defaultdict(list)
        self.probe=defaultdict(list)

    def build(self,raw,docs,provider=sources):
        source_ids={x['pin'] for x in self.rows}
        texts={p:''.join(words) for p,words in read(raw) if p in source_ids}
        copies={r['v'] for r in self.rows}
        for v,words in provider(docs):
            if v not in copies:continue
            w=[s for s,n,k in words]
            t=''.join(w)
            for i,r in enumerate(self.rows):
                if r['v']!=v:continue
                s=texts[r['pin']]
                sides=(s[r['left']:r['split1']],s[r['split2']:r['right']])
                assert t[r['first']-len(sides[0]):r['first']]==sides[0]
                assert t[r['stop']:r['stop']+len(sides[1])]==sides[1]
                self.sides[i]=[]
                for a in sides:
                    keys={a[k:k+K] for k in range(len(a)-K+1)}
                    assert keys
                    self.sides[i].append(keys)
                    for x in keys:self.anchors[x]
                forms=w[r['wa']:r['wb']]
                q=''.join(forms)
                self.gaps[i]=q
                for k in range(len(q)-K+1):
                    self.probe[q[k:k+K]].append((i,k))
                for j in range(len(forms)-11):
                    target=''.join(forms[j:j+12])
                    self.windows[target[:K]].append((i,j,target))
                    if len(target)<K:
                        self.lengths[len(target)].add(target)

    def search(self,p,s,record):
        hits=defaultdict(list)
        fam=self.fam[p] if record else None
        widths=([K]+sorted(self.lengths)) if record else [K]
        for width in widths:
            for a in range(len(s)-width+1):
                k=s[a:a+width]
                if record:
                    if k in self.anchors and len(self.anchors[k])<=3:
                        self.anchors[k].add(fam)
                    for i,j,target in self.windows.get(k,()):
                        if s.startswith(target,a):
                            self.covered[i][j:j+12]=b'\x01'*12
                            self.seen[i].add(p)
                if width<K:continue
                for i,j in self.probe.get(k,()):
                    q=self.gaps[i]
                    if a and j and q[j-1]==s[a-1]:
                        continue
                    b=K
                    while a+b<len(s) and j+b<len(q) and q[j+b]==s[a+b]:
                        b+=1
                    r=self.rows[i]
                    if not record and p==r['v'] and a<r['stop'] and a+b>r['first']:
                        continue
                    hits[i].append((j,a,b))
        for i,runs in hits.items():
            r=self.rows[i]
            if record:
                panel='self' if p==r['pin'] else ('related' if self.fam[p]==self.fam[r['pin']] else 'other')
            else:
                panel='book' if p==r['v'] else 'other_book'
            # Score each matching region separately. Do not join unrelated parts of a book.
            regions=[]
            for j,a,n in sorted(runs,key=lambda t:t[1]):
                if not regions or a>regions[-1][0]+max(80,len(self.gaps[i])):
                    regions.append([a+n,[]])
                regions[-1][0]=max(regions[-1][0],a+n)
                regions[-1][1].append((j,a,n))
            for end,rr in regions:
                self.scores[i,panel].append((U.chain(rr),max(n for j,a,n in rr),p,rr[0][1],end))

    def finish(self,out):
        classes=clusters(self.rows)
        panels=['self','related','other','book','other_book']
        table=[]
        detail=[]
        for i,r in enumerate(self.rows):
            length=len(self.gaps[i])
            assert length
            rare=[min(len(self.anchors[x]) for x in s) for s in self.sides[i]]
            assert min(rare)>0
            line=[i+1,classes[i],r['pin'],r['v'],r['skip'],r['page1'],r['page2'],r['added'],length,
                  *rare,len(self.seen[i]),sum(self.covered[i]),max(map(len,self.covered[i].split(b'\x01')))]
            for panel in panels:
                summaries=sorted(self.scores[i,panel],reverse=True)
                if summaries:
                    covered,longest,p,start,end=summaries[0]
                    line.extend([p,round(covered/length,4)])
                else:
                    line.extend(['',0])
                for covered,longest,p,start,end in summaries:
                    if covered*5>=length or longest>=48:
                        detail.append([i+1,panel,p,start,end,covered,longest,length])
            table.append(line)
        h='case cluster pin volume skip start_page end_page words letters left_min right_min records_with_12 covered_words longest_free'
        h+=' '+' '.join(p+' '+p+'_share' for p in panels)
        U.write(out,'all.csv',h,table)
        U.write(out,'support.csv','case panel reference start stop covered longest length',sorted(detail))
        totals={}
        for panel,condition in [('exact',lambda x:x[4]==0),('diagnostic',lambda x:x[4]!=0),('all',lambda x:True)]:
            a=list(filter(condition,table))
            b=[x for x in a if max(x[9:11])<=3]
            c=[x for x in b if x[13]>=12]
            totals[panel]={'rows':len(a),'clusters':len({x[1] for x in a}),'distinctive':len(b),
                           'free':len(c),'distinct_free':len({x[1] for x in c})}
        (out/'counts.json').write_text(json.dumps(totals,indent=2)+'\n')
        print(totals)


def main(raw,docs,screen,out,provider=sources,reference=None):
    rows=[{k:(int(v) if k!='pin' else v) for k,v in r.items()} for r in csv.DictReader((screen/'locations.csv').open())]
    index=Index(raw,rows)
    index.build(raw,docs,provider)
    print('index built',len(index.gaps),len(index.probe),len(index.windows),flush=True)
    for p,forms in read(raw):
        index.search(p,''.join(forms),True)
    print('records checked',flush=True)
    for v,data in (reference or provider)(docs):
        index.search(v,''.join(s for s,n,k in data),False)
    out.mkdir()
    index.finish(out)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
