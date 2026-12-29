"""Historical calibration on two documented examples of tashṭīr.
python3 -B halves_check.py SOURCES OUT PRIVATE [compare|deck|judge]
No poems are stored in this repository.
"""
import re,sys,html
from fractions import Fraction
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import halves
from halves import select,trial,verdict,refuse,normalize,SPAN,MIN_ROWS
from parallel_read import write,read,digest

URL={'A':'https://qafiyah.com/poems/CmRW','B':'https://almoajam.org/lists/inner/6748',
     'S':'https://diwanlibrary.com/poems/busiri-burda'}

FOLD=str.maketrans('إأآٱؤئیکىة','ااااوييكيه','ـ')


def strip(s):
    t=html.unescape(re.sub(r'<[^>]*>','',s))
    return [z for w in t.split()if (z:=''.join(c for c in
         normalize('NFC',w).translate(FOLD)if c.isalpha()))]


def source(data,out):
    a,b,c=[(data/('halves-'+name+'.html')).read_text()for name in ('expansion','second','poem')]
    raw={'A':re.findall(r'class="text-(?:start sm:pe|end sm:ps)-12">([^<]*)',a),
         'B':re.findall(r"class='col-md-6 (?:left|right)-p' align='justify'\s*>([^<]+)",
                       b[b.index('<h2 id="target19630">'):b.index('<h2 id="target19631">')]),
         'S':re.findall(r'class="verse-hemistich verse-(?:sadr|ajuz)">(.*?)</span>',c)}
    assert list(map(len,raw.values()))==[60,44,318]
    results=[];poems={}
    for name,lines in raw.items():
        h=[strip(t)for t in lines]
        assert all(h)
        p=list(zip(h[::2],h[1::2]))
        results.append(dict(label=name,n=len(p),words=sum(map(len,h)),
                first_end=halves.last_letter(p[0][1][-1]),received=digest('\n'.join(' '.join(t)for t in h)),
                url=URL[name],reason=refuse(p)))
        poems[name]=p
    write(out/'halves-inputs.csv',results)
    return poems


def edits(w,v):
    last=list(range(len(v)+1))
    for a in w:
        cur=[last[0]+1]
        for j,b in enumerate(v):
            cur.append(min(cur[-1]+1,last[j+1]+1,last[j]+(a!=b)))
        last=cur
    return last[-1]


def compare(data,out,local):
    poems=source(data,out)
    book=poems['S']
    heads=[];comparisons=[]
    for label in ['A','B']:
        host=poems[label];positions=select(host)
        assert len(positions)==sum(len(host[i][i%2])for i in range(len(host)))
        hits=[]
        for i in range(0,len(host),2):
            ix=i//2+1
            closest=[]
            row=dict(label=label,first=i+1,second=i+2,ordinal=ix)
            for j,side in enumerate(['start','end']):
                w=''.join(host[i+j][j])
                d=[]
                for k,b in enumerate(book,1):
                    s=''.join(b[j]);ed=edits(w,s)
                    d.append((Fraction(ed,max(len(w),len(s))),k,ed))
                x,k,ed=min(d)
                ok=[n for v,n,e in d if v<=Fraction(1,10)]
                closest.append(ok)
                row.update({side+'_ordinal_edits':d[ix-1][2],side+'_closest':k,side+'_edits':ed,
                            side+'_fraction':float(x),side+'_choices':len(ok)})
            good=len(closest[0])==len(closest[1])==1 and closest[0]==closest[1]
            row['found']=closest[0][0]if good else 0
            if good:hits.append(closest[0][0])
            comparisons.append(row)
        heads.append(dict(label=label,pairs=len(host)//2,matches=len(hits),mapped=' '.join(map(str,hits)),
                          passes=int(20*len(hits)>=9*len(host) and hits==sorted(set(hits)))))
    write(out/'halves-comparisons.csv',comparisons);write(out/'halves-positive.csv',heads)
    print(heads)

QUESTION="""Arabic literary philology. Each numbered FIRST half of a poetic line is followed by possible SECOND halves A, B, etc., from nearby lines. Assess each pairing independently, reading the first part then the candidate, in that order. No bias toward a single answer. Several, all, or none can fit. Spelling is unvocalized and simplified. Do not correct, add, drop or reorder words. A 1 means this second half grammatically and semantically completes or continues a specific construction left open by the first (e.g. a relative clause, the answer to a condition, a missing predicate, a necessary argument). Mark 0 for other options or an incoherent first half. If the first half is already a complete utterance on its own such that many things might follow, or is too ambiguous to judge, give a single - instead of numbers. Distinguish an uncertain reading from a plainly broken one. Ignore metre and rhyme as independent evidence. Report R if you recognize a source line, N otherwise. Exactly one short line per ID, no heading, e.g. H001|010100|N|conditional, or H002|-|R|complete. One binary digit per candidate in the order given or a single -. Reason under eight English words. Use no other texts or tools."""


def sources(data,out):
    p=source(data,out)
    return {'A':p['A'],'B':p['B'],'C':p['S'][:30],'D':p['S'][30:52]}


def prepare(data,out,local):
    pp=sources(data,out);seq=0
    batches=[]
    for name,poem in pp.items():
        assert not refuse(poem)
        for backwards in (0,1):
            rows=[]
            # Both starts in trial() require the same indices, up to len-2.
            for i in range(len(poem)-1):
                seq+=1
                a=poem[i][0][::(-1 if backwards else 1)]
                options=list(range(max(0,i-SPAN),min(len(poem),i+SPAN+1)))
                def scramble(j):return digest(f'27157.{name}.{i}.{backwards}.{j}')
                options.sort(key=scramble)
                label=' '.join(chr(j+65)+') '+' '.join(poem[v][1])for j,v in enumerate(options))
                t=' '.join(a)+'\n'+label
                r=dict(poem=name,line=i+1,reversed=backwards,n=len(options),
                       options=' '.join(str(j+1)for j in options),sha256=digest(t))
                rows.append((scramble(-1),t,r))
            rows.sort()
            for b in range(0,len(rows),8):batches.append(rows[b:b+8])
    batches.sort(key=lambda g:digest(g[0][0]+'batch'))
    labels=sorted(range(1,seq+1),key=lambda j:digest(str(j)+'half27157'))
    rows=[]
    for j,group in enumerate(batches,1):
        text=[]
        for _,l,r in group:
            k=f'H{labels[len(rows)]:03}'
            rows.append(dict(item=k,batch=j,**r))
            text.append(k+'  '+l)
        (local/f'verse{j}.txt').write_text(QUESTION+'\n\n'+'\n\n'.join(text)+'\n')
    write(out/'halves-deck.csv',rows)
    print('batches',len(batches),'firsts',len(rows),'pairs',sum(r['n']for r in rows))


def grade(data,out,local):
    pp=sources(data,out)
    deck=read(out/'halves-deck.csv')
    answers=read(out/'halves-blind.csv')
    assert Counter(r['item']for r in deck)==Counter(r['item']for r in answers)
    labels={r['item']:r for r in answers}
    results=[]
    for name,poem in pp.items():
        marks={}
        known=Counter()
        for r in deck:
            if r['poem']!=name:continue
            call=labels[r['item']];x=call['values'];n=int(r['n'])
            b=int(r['reversed']);i=int(r['line'])-1
            assert x=='-' or (set(x)<={'0','1'}and len(x)==n)
            if x=='-':known['inactive']+=1
            if call['recognition']=='R':known['known']+=1
            marks[b,i]={int(j)-1:None if x=='-'else int(x[k]) for k,j in enumerate(r['options'].split())}
        # Tag the two lists with their positions, retaining their strings and final letters.
        # Distinct lines may contain identical halves and are separate observations.
        class Phrase(list):pass
        class Start(Phrase):
            def __getitem__(self,s):
                if isinstance(s,slice) and s.step==-1:
                    v=Start(super().__getitem__(s));v.i=self.i;v.rev=1
                    return v
                return super().__getitem__(s)
        lines=[]
        for i,(a,b)in enumerate(poem):
            g=Start(a);g.i=i;g.rev=0
            q=Phrase(b);q.i=i
            lines.append((g,q))
        def mark(a,b):return marks[a.rev,a.i][b.i]
        for shift in (0,1):
            n,own,right,rev,t=trial(lines,mark,shift)
            results.append(dict(poem=name,shift=shift,openings=len(range(shift,len(poem)-1,2)),
                rows=n,surface=own,hits=right,scrambled=rev,nominal=t,recognized_rows_any=known['known'],
                inactive_rows_any=known['inactive'],verdict=verdict(lines,mark)if shift==0 else '',
                equality=int(n>0 and 5*rev==n)))
            print(results[-1])
    write(out/'halves-judgements.csv',results)


if __name__=='__main__':
    assert edits('abcd','abc')==edits('abc','axc')==1
    assert edits('abc','abc')==0
    {'compare':compare,'deck':prepare,'judge':grade}[sys.argv[4]](*map(Path,sys.argv[1:4]))
