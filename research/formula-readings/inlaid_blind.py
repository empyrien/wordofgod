"""Reconstruct the shuffled prompts, without using source volumes or the adjacent text.
python3 -B inlaid_blind.py LOCAL_INLAID OUT [PRIVATE_PROMPT]
"""
from heading import Path,read,write,sys,Counter
from random import Random

PROMPT="""Philological blind reading of short fragments from public Persian or Arabic Tablets. Vowels and spaces removed, letter seats normalized. Is a fragment by itself an address or geographical designation that would make sense as a stand-alone heading? Use A for an explicit or very clear person, title with a name or directly named location; P for plausible place or name but ambiguous, e.g. also an ordinary word; N for everything else including ordinary prayers, honorific blessings with no name and garbled strings. No supplied words, spaces may be added but no letter changes. Don't force a quota. One row per ID as "ID|class|words with spaces|very short gloss", no header. No tools. State key uncertainties after."""


def run(local,out,question=None):
    data=[r for r in read(local)if r['arm']=='all']
    strings=sorted(set(r['aside']for r in data))
    Random(27889).shuffle(strings)
    slot={s:f'S{i:02}'for i,s in enumerate(strings,1)}
    if question:
        question.write_text(PROMPT+'\n\n'+''.join(v+' '+k+'\n'for k,v in slot.items()))
    answers={r['slot']:r['label']for r in read(out/'inlaid-blind.csv')}
    assert set(answers)==set(slot.values())
    scored=[]
    for r in data:
        k=slot[r['aside']]
        scored.append(dict(id=r['id'],slot=k,role=r['role'],exposed=r['exposed'],label=answers[k],sha256=r['other']))
    write(out/'inlaid-judge.csv',scored)
    print(Counter((r['role'],r['label'])for r in scored))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
