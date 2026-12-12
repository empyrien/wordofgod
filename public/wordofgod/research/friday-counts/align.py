"""Test the litany collation and check for excluded spellings, without editing inputs."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import html
import json
import re

from counts import HERE, GROUP, paragraphs, quran, records, ref, tahlil, tokens

# Hand collation. Only the tahlil loci are listed. Extra quotation in 41 is Q 39.67.
LOCI = {
    25:'2.163 2.255',26:'3.2 3.6',27:'3.18 3.18 4.87',28:'6.102 6.106',
    29:'7.158 9.31',30:'9.129 10.90',31:'11.14 13.30',32:'16.2 20.8 20.14 20.98',
    33:'21.25 21.87',34:'23.116 27.26',35:'28.70 28.88',36:'35.3 37.35',
    37:'39.6 40.3',38:'40.62 40.65',39:'44.8 47.19',40:'59.22 59.23',41:'',42:'64.13 73.9'}
RUBRIC = 'ثم قل عشر مرات'
P = re.compile(r'(?<!\S)(\S{0,2}مكلم) موسي من الشجر[ةه](?!\S)')
TENS = re.compile(r'(?<!\S)[وف]?دعا[ءا]? العشرات(?!\S)')


def litany(q, text):
    data=[]
    expected=[(ref(k),j,v[j+3]) for k,v in q.items() for j in tahlil(v)]
    i=0
    for n,loci in LOCI.items():
        t=tokens(text[n-1])
        row=dict(paragraph=n,refs=loci.split(),ten=' '.join(t[:4])==RUBRIC,
                 strict=len(list(tahlil(t))),anchors=[])
        if n==33:
            assert t[16]=='الء'
            t[16]='الا'
        for j in tahlil(t):
            k,start,answer=expected[i]
            assert k==row['refs'][len(row['anchors'])] and t[j+3]==answer
            row['anchors'].append(dict(verse=k,offset=j+1,verse_offset=start+1,ending=answer))
            i+=1
        assert len(row['anchors'])==len(row['refs'])
        data.append(row)
    assert i==len(expected)
    return dict(rubrics=sum(r['ten'] for r in data),strict=sum(r['strict'] for r in data),
                identified=i,verses=len({x for x,j,v in expected}),rows=data,
                p44=sum(t=='سبحانك' for t in tokens(text[43])))


def scan(folder,q):
    results={k:dict(tens=[],tree=[],unmatched_openings=[],rubrics=Counter()) for k in ('BB','BH')}
    for pin,meta,raw in records(folder):
        key=pin[:2]
        ps=paragraphs(raw)
        d=results[key]
        if pin=='BB00041':
            results['litany']=litany(q,ps)
        for i,p in enumerate(ps,1):
            t=tokens(p)
            line=' '.join(t)
            address=f'{pin}.{i}'
            if RUBRIC in line:
                d['rubrics'][pin]+=len(re.findall(r'(?<!\S)'+RUBRIC+r'(?!\S)',line))
            if 'العشرات' in line and TENS.search(line):
                d['tens'].append(address)
            if 'مكلم' not in line and 'فتوقعوا' not in line:
                continue
            openings={j for j in range(len(t)-1) if t[j:j+2]==['فتوقعوا','ظهور']}
            for match in P.finditer(line):
                j=line.count(' ',0,match.start())
                cue=j-2 in openings
                openings.discard(j-2)
                x=t[j+4:j+9]
                d['tree'].append(dict(at=address+'.'+str(j+1),cue=cue,family=GROUP[pin],
                                      speaker=t[j],mount=x[:2]==['علي','الطور'],
                                      four=x[:4]==['علي','الطور','فيظهر','هذا'],
                                      eligible='ظاهر' in x,following=' '.join(x[:2])))
            if openings:
                d['unmatched_openings'].append(address)
    for d in (results['BB'],results['BH']):
        d['rubrics']={k:v for k,v in d['rubrics'].items() if v}
        for k in ('tens','unmatched_openings'):
            d[k].sort()
        d['tree'].sort(key=lambda r:r['at'])
    return results


def compare_pages(folder,q):
    # Optional. Each site embeds an extra contents list or a second mobile copy.
    canon=[ref(k) for k,v in q.items() for i in tahlil(v)]
    # Align the one shared formula by the LEFT frame, allowing the right frame to be 28.70.
    target=[k for k in canon if k not in ('27.26','28.70','28.88','40.65')]
    expected=[v[i+3] for k,v in q.items() for i in tahlil(v) if ref(k) in target]
    for tag,pages in [('old',[382,383]),('iq',[132,133,134])]:
        tail=[]
        counts=[]
        for num in pages:
            raw=(folder/f'{tag}{num}.html').read_text()
            doc=re.sub(r'<(style|script).*?</\1>','',raw,flags=re.S)
            src=' '.join(html.unescape(re.sub('<[^>]*>',' ',doc)).split())
            src=src.split('مساهمون')[0] if tag=='old' else src.split('في يوم عرفة')[-1]
            v=tokens(src)
            counts.append(len(list(tahlil(v))))
            if tag=='iq':
                for start in ('لا اله هو','لا لاه هو'):
                    src_norm=' '.join(v).replace(start,'لا اله الا هو')
                    v=src_norm.split()
            tail.extend(v[i+3] for i in tahlil(v))
        assert tail==expected,(tag,counts,tail)
        print(tag,counts,len(tail),'after declared adjustments')


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('collection',type=Path)
    parser.add_argument('quran',type=Path)
    parser.add_argument('--pages',type=Path)
    parser.add_argument('--write',action='store_true')
    a=parser.parse_args()
    q=quran(a.quran)
    if a.pages:
        compare_pages(a.pages,q)
    data=scan(a.collection,q)
    p=HERE/'align.json'
    s=json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+'\n'
    if a.write:
        p.write_text(s,encoding='utf8')
    if p.read_text(encoding='utf8')!=s:
        raise ValueError('Alignment differs')
    print(p.name,sha256(s.encode()).hexdigest())


if __name__=='__main__':
    main()
