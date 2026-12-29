"""Map identical openings and complete cards to the earlier judgments."""
from pathlib import Path
import csv, json, sys
from hashlib import sha256

HERE=Path(__file__).resolve().parent


def read(folder):
    tail=json.loads((folder/'continuation.json').read_text())['cards']
    out=[]
    for deck in 'AB':
        for entry in json.loads((folder/f'cards_deck{deck}.json').read_text())['cards']:
            cid=str(entry['card_id'])
            text=tuple(entry['words'])
            full=text+tuple(tail[cid]['words'])
            out.append((cid,text,full))
    assert len(set(t for i,t,f in out))==len(out)
    return out


def digest(t):
    return sha256(' '.join(t).encode()).hexdigest()


def build(old,new,dest):
    table=[]
    for lane,before in zip(['study','pilot'],old):
        prior=read(before)
        intro={t:i for i,t,f in prior}
        whole={f:i for i,t,f in prior}
        n=len(prior[0][1])
        orig=(HERE/('instructions.txt' if lane=='study' else 'pilot/read.txt')).read_text()
        now=read(new/lane)
        for ident,opening,full in now:
            table.append([lane,ident,intro.get(opening,''),whole.get(full,''),digest(opening),digest(full)])
        for kind,oldmap in [('opening',intro),('continuation',whole)]:
            cards=[]
            for ident,opening,full in now:
                t=opening if kind=='opening' else full
                if t not in oldmap:
                    cards.append((ident,' '.join(t)))
            if kind=='opening':
                note=orig
            else:
                note=(f'Independent Arabic and Persian literary judgment. Test the continuation from word {n+1} through the end, '
                      f'including the join after word {n}. Do ALL the words make a connected thought, allowing an open '
                      'edge? Do not insert or reorder anything or skip a word. Y means connected, U one specific doubtful '
                      'link, N fails. Give a literal reading and explain the continuation for Y or U, and say exactly where '
                      'the language fails for N. Note recognisable quotations. No other tools. One line per ID, in given order.\n'
                      'ID|Y U or N|reading or reason|quotation or -\n')
            for letter,seq in [('a',cards),('b',list(reversed(cards)))]:
                p=dest/kind/(('d1' if lane=='study' else 'd2')+letter)
                p.mkdir(parents=True)
                (p/'cards.txt').write_text(''.join(i+' '+x+'\n' for i,x in seq))
                (p/'read.txt').write_text(note)
            print(lane,kind,len(cards))
    with (dest/'matches.csv').open('x',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['design','card','old_opening','old_complete','opening_hash','whole_hash'])
        writer.writerows(table)


if __name__=='__main__':
    a,b,new,out=map(Path,sys.argv[1:])
    build([a,b],new,out)
