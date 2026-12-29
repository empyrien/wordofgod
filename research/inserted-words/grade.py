"""python3 -B grade.py PACKETS ANSWERS NEW_DIR
Only category votes here. Check the glosses separately for shared sense.
"""
import sys
from collections import Counter,defaultdict
from pathlib import Path
from cards import rows, dump, digest


def judgments(packets,answers):
    votes,notes = {},{}
    for sheet in sorted(packets.glob('[ab][0-9]*.txt')):
        name = sheet.stem
        ids = [s.split(' ',1)[0] for s in sheet.read_text().splitlines()]
        marks = {}
        for line in (answers/(name+'.psv')).read_text().splitlines():
            i,j,gloss = line.strip().split('|')
            assert i in ids and i not in marks and j in ('Y','U','N') and gloss.strip(),(name,i)
            marks[i] = j
            assert (i,name[0]) not in votes
            votes[i,name[0]] = j
            notes[i,name[0]] = gloss
        assert sorted(marks)==sorted(ids), (name,set(ids)-marks.keys())
    return votes,notes


def grade(packets,answers,out):
    votes,notes = judgments(packets,answers)
    paths = defaultdict(dict)
    cases, paired = defaultdict(Counter),defaultdict(Counter)
    entries = rows(packets/'key.tsv')
    assert {i for i,p in votes}=={r['card'] for r in entries}
    details = []
    for r in entries:
        tag,kind,i = r['path'],r['kind'],r['card']
        author = tag.split('/')[3][:2]
        assert kind not in paths[tag]
        m = votes[i,'a']+votes[i,'b']
        paths[tag][kind] = (i,m)
        for k in ('all',author):
            tally = cases[k,kind]
            tally['n']+=1
            tally['both_clear']+=m=='YY'
            tally['both_possible']+='N' not in m
            tally['different']+=m[0]!=m[1]
        details.append([tag,kind,i,m])
    for tag,group in paths.items():
        author = tag.split('/')[3][:2]
        x = group['inserts'][1]=='YY'
        for kind,(i,m) in group.items():
            if kind=='inserts':
                continue
            y = m=='YY'
            for k in ('all',author):
                t = paired[k,kind]
                t[['neither','control','inserts','both'][int(x)*2+int(y)]]+=1
    out.mkdir()
    dump(out/'votes.tsv','path kind card marks',details)
    for filename,registry,cols in [('counts',cases,'n both_clear both_possible different'),
                                    ('pairs',paired,'neither control inserts both')]:
        dump(out/(filename+'.tsv'),'target kind '+cols,
             ([k,g]+[c[x] for x in cols.split()] for (k,g),c in sorted(registry.items())))


if __name__=='__main__':
    grade(*map(Path,sys.argv[1:4]))
