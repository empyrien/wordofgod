"""Map short addresses to other copies and compare only attested orders.
python3 -B packet.py PREPARED_INVENTORY PRIVATE_SCAN_DIR DESTINATION
Coordinates are zero-based with an exclusive right endpoint. No raw texts in outputs.
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import string
import sys

from gather_sites import read,write,letters,doc_words
from novelty import edit_substring,read as encoded

# A01...A20 are labels in physical order in volume 19. Identities chosen
# after image inspection. A21 is the separate Nabil address. These labels
# have no numerical role in identifying matches.
START19 = [45079,45187,45244,45340,45450,45517,45612,45692,45741,45857,
           45936,46018,46084,46187,46229,46291,46340,46400,46447,46521]
START32 = [50837,50944,51000,51097,51208,51274,51371,51452,51516,51600,
           51684,51752,51855,51898,51962,52010,52069,52116,52192]
START41 = [21734,21792,21836,21894,21995,22072,22120,22176,22247,22330,
           22377,22441,22481,22526,22633,22712,22807,22926,22993]
ORDER41 = [17,18,15,13,7,8,2,19,11,20,12,14,16,1,10,6,9,5,3]
PI = {89:17,90:7,91:15,92:16,93:2,94:11,95:12,97:21,98:9,99:10,100:4,101:1}
LABEL = ['Ali','Khalil','Muhammad before Ali (afflictions)','Muhammad before Ali (balance)',
         'Aqa','Jafar before Quli','Muhammad Taqi','Rida','Abd Allah','Ali (kh alif)',
         'Muhammad before Sadiq','Jibrail','Fath Allah','Jabbar','Qasim','Ibrahim',
         'Mustafa',"Nimat Allah",'Shirzad','Muhammad Ismail','Nabil']


def close(x,y):
    """Full edit distance between normalized strings."""
    if len(x) > len(y):
        x,y = y,x
    last = list(range(len(x)+1))
    for i,b in enumerate(y,1):
        current = [i]
        for j,a in enumerate(x,1):
            current.append(min(last[j]+1,current[j-1]+1,last[j-1]+(a!=b)))
        last = current
    return last[-1]


def span(words,start,end):
    assert letters(words[start]) == 'يا'
    if letters(words[end-1])=='هوالله':
        end-=1
    elif letters(''.join(words[end-2:end]))=='هوالله':
        end-=2
    if letters(''.join(words[end-2:end]))=='مقابلهشد':
        end-=2
    return end


def compile_data(raw,private):
    pp = defaultdict(list)
    for r in read(private/'prep/coordinates.tsv'):
        pp[int(r['witness'])].append((int(r['word_offset']),int(r['page'])))
    def page(v,i):
        return pp[v][bisect_right(pp[v],(i,10**7))-1][1]
    w = {}
    for r in read(private/'prep/witness-manifest.tsv'):
        v = int(r['witness'])
        if v in (19,32,41):
            p = Path(r['docx'])
            assert sha256(p.read_bytes()).hexdigest()==r['sha256']
            w[v]=list(doc_words(p))
    pi={}
    with (raw/'forms.tsv').open() as f:
        for s in f:
            if s.startswith('BH00022\t'):
                _,par,*ws=s.split()
                pi[int(par)]=ws
    table=[]
    def add(key,book,num,x,y,first,last,body):
        table.append(dict(item=key,name=LABEL[key-1],source=book,place=num,
                          first=first,last=last,start=x,end=y,words=y-x,body=letters(''.join(body))))
    for v,order,starts,end in [
            (19,list(range(1,21)),START19,46571),
            (32,[k for k in range(1,21) if k!=8],START32,52242),
            (41,ORDER41,START41,23085)]:
        assert len(order)==len(starts)
        for j,(key,x,y) in enumerate(zip(order,starts,starts[1:]+[end]),1):
            y=span(w[v],x,y)
            add(key,str(v),j,x,y,page(v,x),page(v,y-1),w[v][x:y])
    for par,key in PI.items():
        z=pi[par]
        x=next(i for i,a in enumerate(z) if letters(a)=='يا')
        y=len(z)-int(letters(z[-1]) in {'هوالله','انتهي'})
        add(key,'PI',len([p for p in PI if p<=par]),x,y,par,par,z[x:y])
    for key,x,y in [(21,27602,27696),(4,39220,39328)]:
        add(key,'41-outside','',x,y,page(41,x),page(41,y-1),w[41][x:y])
    templates={r['item']:r['body'] for r in table if r['source']=='19' or (r['source']=='PI' and r['item']==21)}
    for row in table:
        body=row.pop('body')
        scores=sorted((close(t,body),k) for k,t in templates.items())
        first,ident=scores[0]
        row.update(letters=len(body),edits=first,nearest=ident,runner=scores[1][1],
                   runner_edits=scores[1][0])
        partial=sorted((edit_substring(body,t),k) for k,t in templates.items())
        row.update(inside_edits=partial[0][0],inside=partial[0][1],inside_runner_edits=partial[1][0])
        assert row['item']==partial[0][1] and partial[0][0]<partial[1][0],row
    for v,x,y in [(19,66200,66264),(32,71261,71322)]:
        assert letters(w[v][x])=='انتهي' and letters(w[v][y])=='بحور'
        s=letters(''.join(w[v][x+1:y]))
        assert letters('بعد از عرض اسامی') in s and letters('مخصوص هر یک نازل شد') in s
        assert letters('بعد از عرض اسامی') not in letters(''.join(t for p in pi.values() for t in p))
    return table,templates,page


def order_stats(a,b):
    shared=set(a)&set(b)
    x=[k for k in a if k in shared]
    y=[k for k in b if k in shared]
    assert len(x)==len(y)==len(shared)
    def neighbors(seq):
        return set(zip(seq,seq[1:]))
    return dict(shared=len(shared),precedence=len(set(combinations(x,2))&set(combinations(y,2))),
                pairs=len(x)*(len(x)-1)//2,adjacent=len(neighbors(x)&neighbors(y)),edges=max(0,len(x)-1),
                consecutive_in_both=len(neighbors(a)&neighbors(b)))


def compare(table):
    orders={'PI':list(PI.values()),'19':list(range(1,21)),'32':list(range(1,21)),
            '32-typed':[k for k in range(1,21) if k!=8],'41':ORDER41}
    for label,ref in [('19','19'),('32','32-typed'),('41','41'),('PI','PI')]:
        assert [r['item'] for r in table if r['source']==label]==orders[ref]
    for a,b in combinations(orders,2):
        yield dict(left=a,right=b,**order_stats(orders[a],orders[b]))


def search(private,templates,page):
    # Same one-character normalization as prepare.py. Positions are approximate,
    # evaluated by edit distance of a template to its best-fitting substring.
    # This permissive check includes short partials and the 19 index quotations.
    chars=''.join(chr(x) for x in range(ord('ء'),ord('غ')+1))+''.join(chr(x) for x in range(ord('ف'),ord('ي')+1))+'پچژگ'
    convert=str.maketrans(dict(zip(chars,string.ascii_letters+string.digits)))
    queries={k:t.translate(convert) for k,t in templates.items()}
    seeds=defaultdict(list)
    for key,t in queries.items():
        for i in range(0,len(t)-15,8):
            seeds[t[i:i+16]].append((key,i))
    for file in ['records','witnesses']:
        for ident,family,s,offsets in encoded(private/'prep'/(file+'.tsv')):
            anchors=defaultdict(list)
            for seed,refs in seeds.items():
                j=s.find(seed)
                while j!=-1:
                    for key,i in refs:
                        anchors[key].append((j-i,i))
                    j=s.find(seed,j+1)
            for k,locations in sorted(anchors.items()):
                t=queries[k]
                margin=round(.25*len(t))
                locations.sort()
                j=0
                while j<len(locations):
                    b=locations[j][0]
                    h=j+1
                    while h<len(locations) and locations[h][0]<=b+margin:
                        h+=1
                    group=locations[j:h]
                    j=h
                    if len({i for _,i in group})<3:
                        continue
                    center=group[len(group)//2][0]
                    start=max(0,center-margin)
                    end=min(len(s),center+len(t)+margin)
                    cost=edit_substring(t,s[start:end])
                    if cost*100>len(t)*30:
                        continue
                    n=max(0,bisect_right(offsets,center)-1)
                    yield dict(item=k,file=file,source=ident,family=family,near_word=n,
                               near_page=page(int(ident),n) if file=='witnesses' else '',
                               seeds=len(group),letters=len(t),edits=cost,
                               fraction=round(cost/len(t),4))


def main(raw,private,out):
    table,templates,page=compile_data(raw,private)
    out.mkdir(exist_ok=True)
    for name,rows in [('units',table),('order',list(compare(table))),
                      ('locations',list(search(private,templates,page)))]:
        write(out/(name+'.csv'),' '.join(rows[0]),rows)
        print(name,len(rows))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
