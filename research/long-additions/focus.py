"""Return to the lettering of the three reviewed examples.
python3 -B focus.py RAW DOCS SCREEN NEW_OUT
DOCS should also contain the pinned additional-tablets-bahaullah.xhtml.
"""
import csv
import hashlib
import json
import re
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from scan import U,offsets,read,typed_words,HERE


def aligned(q,body,base=0):
    cost,stop=U.least(q,body)
    check,length=U.least(q[::-1],body[:stop][::-1])
    assert check==cost
    return cost,base+stop-length,base+stop


def collation(forms,doc,n,parts):
    t,loc=U.page_text(doc)
    assert ''.join(x for x,_,_ in forms)==t
    # A row such as "*** ص *** 33" still announces a page. Preserve the
    # unchanged letter offsets. Only refine the page tag for finding this window.
    from typed import paras
    pages=[]
    current=0
    for line in paras(doc):
        m=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص[*\s]*(\d+))',line)
        if m:current=int(m[1] or m[2])
        pages.append(current)
    loc=[(pages[i],i) for _,i in loc]
    # DOCX page numbers, not viewer coordinates. Include both neighbouring items.
    lo=next(i for i,(page,_) in enumerate(loc) if page>=31)
    hi=next(i for i,(page,_) in enumerate(loc) if page>=52)
    positions=[]
    output=[]
    for p,q in parts:
        cost,a,b=aligned(q,t[lo:hi],lo)
        positions.append((a,b))
        output.append([n,p,len(q),a,b,cost,*loc[a],*loc[b-1]])
    return positions,output


def compare_changes(record,slot,forms,row,volume):
    """Evaluate single interval removal, permitting all equivalent split locations.
    Record words refer to one published electronic text. The copy has its own spacing.
    """
    source=''.join(record)
    w=[t for t,_,_ in forms]
    text=''.join(w)
    positions=offsets(w)
    left,right,a,b,x,y=[int(row[k]) for k in ('left','right','split1','split2','first','stop')]
    assert text[x-(a-left):x]==source[left:a] and text[y:y+(right-b)]==source[b:right]
    partial=int(x!=positions[int(row['wa'])])+int(y!=positions[int(row['wb'])])
    assert partial==int(row['partial'])
    correction=source[a:b]
    base=x-a+left
    end=y+right-b
    assert text[base:x]+correction+text[y:end]==source[left:right]
    steps=[]
    for k in range(int(row['wa'])-70,int(row['wa'])+71):
        m=k+int(row['added'])
        if positions[k]<base or positions[m]>end:continue
        if text[base:positions[k]]+correction+text[positions[m]:end]==source[left:right]:
            steps.append([k,m])
    result=dict(source=slot,copy=volume,source_letters_checked=right-left,copy_letters_checked=end-base,
        edge_fragments=partial,added_word_count=int(row['added']),replaced_letters=len(correction),
        replaced_sequence=correction,all_equivalent_whole_word_cuts_within_70=steps)
    if slot=='BH00027':
        # Choose after BOTH sets of titles, not the automatic leftmost equivalent cut.
        closing=U.letters('العليم الحكيم')
        titles=[j for j,m in steps if ''.join(w[j-2:j])==closing==''.join(w[m-2:m])]
        assert len(titles)==1
        start=titles[0]
        stop=start+int(row['added'])
        result['after_titles']=[start,stop]
        result['prayer_starts']=int(w[start]==U.letters('صل'))
        result['next_is_persian_address']=int(w[stop:stop+3]==[U.letters(a) for a in 'يا محبوب فؤادي'.split()])
        assert result['prayer_starts'] and result['next_is_persian_address']
        # Longest consecutive sequence shared by the two closings, within the final 13 words.
        from difflib import SequenceMatcher
        r=SequenceMatcher(None,w[start-13:start],w[stop-13:stop],autojunk=False).find_longest_match(0,13,0,13)
        result['shared_words_of_two_last_13']=r.size
        result['shared_location_in_closings']=[r.a,r.b]
    return result


def longest(needles,raw):
    sets={}
    lengths={key:len(s) for key,s in needles.items()}
    # At least four complete words, with letter variants normalized as elsewhere.
    for key,t in needles.items():
        for i in range(len(t)-3):
            sets.setdefault(tuple(t[i:i+4]),[]).append((key,i))
    best={k:(0,'',0,0) for k in lengths}
    for p,s in read(raw):
        if p=='BH00109':continue
        for j in range(len(s)-3):
            for key,i in sets.get(tuple(s[j:j+4]),()):
                n=4
                while n+i<lengths[key] and n+j<len(s) and needles[key][i+n]==s[j+n]:
                    n+=1
                if n>best[key][0]:
                    best[key]=(n,p,i,j)
    return best

def main(raw,docs,screen,out):
    rows=list(csv.DictReader((screen/'locations.csv').open()))
    records={p:{} for p in ['BH00109','BH00027','BH00258']}
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] in records:
            p,n,*w=line.split()
            records[p][int(n)]=[x for x in map(U.letters,w) if x]
    def piece(p,first,last):
        return [t for n,w in records[p].items() if first<=n<=last for t in w]
    parts=[(f'{a}-{b}',''.join(piece('BH00109',a,b))) for a,b in [(1,24),(25,38),(39,43)]]
    checks={}
    ranges=[]
    probes={'second_opening':piece('BH00109',25,26)[:48],'third_opening':piece('BH00109',39,39)[:48]}
    for i in (1,2,30,36):
        row=rows[i-1]
        v,p=int(row['v']),row['pin']
        doc=docs/f'typed{v}.docx'
        forms=typed_words(doc)
        w=piece(p,1,10000)
        checks[i]=compare_changes(w,p,forms,row,v)
        if p=='BH00109':
            intervals,detail=collation(forms,doc,v,parts)
            ranges+=detail
            checks[i]['between_1_2_letters']=intervals[1][0]-intervals[0][1]
            checks[i]['between_2_3_letters']=intervals[2][0]-intervals[1][1]
            probes['close'+str(v)]=[s for s,n,k in forms[int(row['wa']):int(row['wb'])]]
        if p=='BH00258':
            path=docs/'additional-tablets-bahaullah.xhtml'
            target=list(csv.DictReader((HERE.parent/'epistle-context'/'sources.tsv').open(),delimiter='\t'))
            assert next(r['sha256'] for r in target if r['name']==path.name)==hashlib.sha256(path.read_bytes()).hexdigest()
            results=[''.join(e.itertext()) for e in ET.parse(path).iter() if e.tag.endswith('}p')
                     and any(x.attrib.get('id')=='358354852' for x in e.iter())]
            assert len(results)==1
            a,b=int(row['left']),int(row['right'])
            checks[i]['official_ref']='358354852'
            official=U.letters(results[0])
            checks[i]['official_equals_record_entire_18']=official==''.join(piece(p,18,18))
            checks[i]['official_contains_short_reading']=''.join(w)[a:b] in official
            checks[i]['official_contains_long_reading']=''.join(x for x,_,_ in forms[int(row['wa']):int(row['wb'])]) in official
    checks['other_records']=longest(probes,raw)
    out.mkdir()
    (out/'checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
    U.write(out,'amin.csv','volume paragraphs letters start stop edits start_page paragraph end_page last_paragraph',ranges)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
