"""Independent reader's substring checks, adapted to the same pinned regular IDs."""
import sys,argparse,re,unicodedata,random
sys.dont_write_bytecode=True
from pathlib import Path
from products import load,save
fold=str.maketrans({'أ':'ا','إ':'ا','ٱ':'ا','آ':'ا','ى':'ي','ی':'ي','ئ':'ي','ک':'ك','ؤ':'و','ة':'ه','ۀ':'ه','ہ':'ه','ھ':'ه','ء':None})
def norm(x):
    x=unicodedata.normalize('NFKD',x.translate(fold))
    return ''.join(c for c in x if c.isalpha() and c!='ـ')
def make_tests(docs):
  bh=docs['BH00008'][109]
  qs=re.split('(?:قوله عز و جل|قوله جل ذکره|قوله جل شأنه|قوله تبارک و تعالی)',bh)[1:]
  tests={f'BBp{i}':norm(p) for i,p in enumerate(docs['BB00525'],1)}
  tests.update({f'BHq{i}':norm(p.removesuffix(' و ')) for i,p in enumerate(qs,1)})
  ring=norm('خاتم في يدي من يظهره الله')
  for q in ['BBp3','BHq2','BHq3']: tests[q+'cut']=tests[q].split(ring)[0]
  tests['BHq2norings']=tests['BHq2'].split(norm('كخاتمة في يدي'))[0]
  tests['BBp3norings']=tests['BBp3'].split(norm('كخاتم في يدي'))[0]
  return tests
def sam(s):
  nodes=[{}]; lengths=[0]; links=[-1]; last=0
  for c in s:
    current=len(nodes); nodes.append({}); lengths.append(lengths[last]+1); links.append(0)
    p=last
    while p>=0 and c not in nodes[p]: nodes[p][c]=current; p=links[p]
    if p>=0:
      q=nodes[p][c]
      if lengths[p]+1==lengths[q]: links[current]=q
      else:
        clone=len(nodes); nodes.append(nodes[q].copy()); lengths.append(lengths[p]+1); links.append(links[q])
        while p>=0 and nodes[p].get(c)==q: nodes[p][c]=clone; p=links[p]
        links[current]=links[q]=clone
    last=current
  return nodes, lengths, links
def lcsub(tbl,s):
  nodes,lengths,links=tbl
  state=0; length=0; best=(0,0)
  for i,c in enumerate(s):
    while state and c not in nodes[state]:
      state=links[state]; length=lengths[state]
    if c in nodes[state]:
      state=nodes[state][c]; length+=1
      if length>best[0]: best=(length,i+1)
    else: state=0; length=0
  return best
def levenshtein(q,s):
  prev=[(0,j) for j in range(len(s)+1)]
  for i,a in enumerate(q,1):
    now=[(i,0)]
    for j,b in enumerate(s,1):
      x,p=prev[j]; y,r=prev[j-1]; z,t=now[-1]
      now.append(min((x+1,p),(y+int(a!=b),r),(z+1,t)))
    prev=now
  return min((dist,start,end) for end,(dist,start) in enumerate(prev))
def myers_init(q):
    eqs={}
    for i,c in enumerate(q): eqs[c]=eqs.get(c,0)|(1<<i)
    return (eqs,1<<(len(q)-1),len(q))
def distances(init,s):
    eqs,last,dist=init
    pv=~0; mv=0; yield dist
    for c in s:
        eq=eqs.get(c,0); Xv=eq|mv; Xh=(((eq&pv)+pv)^pv)|eq
        Ph=mv|~(Xh|pv); Mh=pv&Xh
        if Ph&last: dist+=1
        elif Mh&last: dist-=1
        Ph<<=1; Mh<<=1
        pv=Mh|~(Xv|Ph); mv=Ph&Xv
        yield dist

def main(root):
    rng=random.Random(18)
    for _ in range(250):
        q=''.join(rng.choices('abc',k=rng.randint(1,45)))
        s=''.join(rng.choices('abcd',k=rng.randrange(100)))
        assert min(distances(myers_init(q),s))==levenshtein(q,s)[0]
    docs={k:ps for k,ps in load(root)if k.startswith('BB')or k=='BH00008'}
    tests=make_tests(docs)
    docs.pop('BH00008')
    docs={doc:[norm(x)for x in ps]for doc,ps in docs.items()}
    results={}
    for name in ['BBp1','BBp2','BBp3','BBp3cut','BHq1','BHq2norings','BHq3cut']:
        q=tests[name];init=myers_init(q);tbl=sam(q)
        edits=[];spans=[]
        for k,ps in docs.items():
            if k=='BB00525':continue
            dist,j=min((min(distances(init,x)),i)for i,x in enumerate(ps,1))
            n,jj=max((lcsub(tbl,x)[0],i)for i,x in enumerate(ps,1))
            edits.append([dist,k,j]);spans.append([n,k,jj])
        results[name]=dict(length=len(q),edits=sorted(edits)[:6],spans=sorted(spans,reverse=True)[:6])
    for names in [('BHq1','BHq2cut'),('BHq1','BHq2norings')]:
        x,y=(tests[n] for n in names); a,b=myers_init(x),myers_init(y[::-1])
        out=[]
        for d,ps in docs.items():
            mincost=(len(x)+len(y),-1,-1,-1)
            for j,p in enumerate(ps,1):
                if len(p)+mincost[0]<len(x)+len(y): continue
                lbest=len(x)
                li=0
                for i,(L,R) in enumerate(zip(distances(a,p),list(distances(b,p[::-1]))[::-1])):
                    if L<lbest: lbest,li=L,i
                    if lbest+R<mincost[0]: mincost=(lbest+R,j,li,i)
            out.append((mincost[0], d, mincost[1:]))
        results['pair_'+names[1]]=dict(length=len(x)+len(y),edits=sorted(out)[:8])
    return dict(records=len(docs),results=results)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('distance.json',data,args.write)
    for k,v in data['results'].items():print(k,v['length'],v['edits'][:3])
