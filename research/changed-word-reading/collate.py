"""Collate each passage where another author quotes the commentary against the commentary's own wording.

Usage: python3 collate.py <inba3.txt> <PI collection folder> <partial-inventory folder> <quotations.json> <out.csv> <out.json>

A passage is one paragraph of a text that shares a run of seven or more words with one chapter, at least one
of them a word form absent from the Qur'an. Exact runs of three or more words are chained in order to find
where the quotation begins and ends. The comparison is carried past the last run in two cases: up to the word
that closes a quotation (intaha) when it stands within eight words, and up to the paragraph's last word when
the paragraph ends within eight words and that word stands among the commentary's next eight. The two
stretches are then aligned word by word, and every stretch that does not match is a difference.
"""
import csv
import difflib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import text
import transfer

SEED, GAP = 3, 8
CLOSE = 'انتهي'  # intaha, 'it is ended', written after a quotation
MINOR = ('conjunction or alif only', 'article only', 'spelling or ending')


def letters(spelling):
    """All letters of a word as written, without vowel signs or the hamza sign."""
    return ''.join(text.LETTERS.findall(text.bare(spelling))).replace('ء', '')


def shaped(pairs):
    """(matching form, spelling, letters) for each (reduced word, spelling); a detached conjunction is shown with its word."""
    out = []
    for reduced, spelling in pairs:
        full = letters(spelling)
        lead = reduced[0] if reduced[0] in 'وف' and text.reduce(full) != reduced and text.reduce(reduced[0] + full) == reduced else ''
        out.append((text.key(reduced), (lead + ' ' if lead else '') + spelling, lead + full))
    return out


def tokens(raw):
    """Words of a paragraph; a word with a Persian-only letter cannot match anything."""
    out, stretch = [], []
    for piece in raw.split() + [None]:
        if piece is None or transfer.PERSIAN_ONLY.search(piece):
            out.extend(shaped(text.words(' '.join(stretch))))
            stretch = []
            if piece is not None:
                out.append(('#' + piece, piece, piece))
        else:
            stretch.append(piece)
    return out


def runs(a, b):
    """Maximal exact runs of SEED or more words shared by a and b, as (start in a, start in b, length)."""
    index = defaultdict(list)
    for i in range(len(a) - SEED + 1):
        index[tuple(a[i:i + SEED])].append(i)
    found = []
    for j in range(len(b) - SEED + 1):
        for i in index.get(tuple(b[j:j + SEED]), ()):
            if i > 0 and j > 0 and a[i - 1] == b[j - 1]:
                continue
            n = SEED
            while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]:
                n += 1
            found.append((i, j, n))
    return found


def chain(found, anchor):
    """Runs reachable from the anchor run by steps of at most GAP words on both sides, in order."""
    kept = [anchor]
    for forward in (True, False):
        cur = anchor
        while True:
            options = []
            for r in found:
                if forward:
                    da, db = r[0] - (cur[0] + cur[2]), r[1] - (cur[1] + cur[2])
                else:
                    da, db = cur[0] - (r[0] + r[2]), cur[1] - (r[1] + r[2])
                if 0 <= da <= GAP and 0 <= db <= GAP and da + db > 0:
                    options.append((da + db, -r[2], r))
            if not options:
                break
            cur = min(options)[2]
            kept.append(cur)
    return sorted(kept)


def loose(full):
    """Letters without a leading conjunction and without any alif."""
    if len(full) > 2 and full[0] in 'وف':
        full = full[1:]
    return full.replace('ا', '')


def one_word(a, b):
    """Kind of difference between two single words, given as (matching form, spelling, letters)."""
    fa, fb = a[2], b[2]
    if loose(fa) == loose(fb) or loose('و' + fa) == loose(fb) or loose(fa) == loose('و' + fb):
        return 'conjunction or alif only'
    if fa == 'ال' + fb or fb == 'ال' + fa:
        return 'article only'
    if text.spelling_only(a[0], b[0]):
        return 'spelling or ending'
    return 'word changed'


def collate(mine, theirs):
    """Align two stretches word by word; returns (kind, start and end in mine, start and end in theirs)."""
    matcher = difflib.SequenceMatcher(None, [t[0] for t in mine], [t[0] for t in theirs], autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal' or i2 - i1 == j2 - j1:
            # Words that match can still differ by a conjunction or an alif; compare the letters as written as well.
            out.extend((one_word(mine[i1 + n], theirs[j1 + n]), i1 + n, i1 + n + 1, j1 + n, j1 + n + 1)
                       for n in range(i2 - i1) if mine[i1 + n][2] != theirs[j1 + n][2]
                       and (tag != 'equal' or loose(mine[i1 + n][2]) != loose(theirs[j1 + n][2])))
        elif tag == 'delete':
            out.append(('omitted in the quotation', i1, i2, j1, j2))
        elif tag == 'insert':
            out.append(('added in the quotation', i1, i2, j1, j2))
        else:
            out.append(('reworded', i1, i2, j1, j2))
    # The same words left out in one place and put in a few words away are a change of order.
    merged, skip = [], set()
    for x, first in enumerate(out):
        if x in skip:
            continue
        for y in range(x + 1, min(x + 3, len(out))):
            second = out[y]
            gone = [loose(t[2]) for t in mine[first[1]:first[2]] + mine[second[1]:second[2]]]
            come = [loose(t[2]) for t in theirs[first[3]:first[4]] + theirs[second[3]:second[4]]]
            if {first[0], second[0]} == {'omitted in the quotation', 'added in the quotation'} \
                    and second[1] - first[2] <= 6 and gone == come:
                merged.append(('word order', first[1], second[2], first[3], second[4]))
                skip.update(range(x + 1, y + 1))
                break
        else:
            merged.append(first)
    return merged


def main():
    inba, folder, inv_folder, quotes, out_csv, out_json = sys.argv[1:7]
    sys.path.insert(0, inv_folder)
    import inventory
    folder = Path(folder)
    chapters = text.commentary(inba)
    wanted = defaultdict(set)
    titles = {}
    for run in json.load(open(quotes, encoding='utf-8'))['runs']:
        if run['pin'][:2] in ('BH', 'AB') and run['words_not_in_quran'] > 0:
            wanted[run['pin']].add((run['paragraph'], run['chapter']))
            titles[run['pin']] = run['title']
    rows, passages = [], []
    for name in inventory.SNAPSHOT['sha256']:
        if not name.startswith('original-'):
            continue
        for filename, raw in inventory.contents(folder, name):
            pin = filename[:-4] if filename.endswith('.txt') else filename
            if pin not in wanted:
                continue
            paragraphs = inventory.paragraphs(raw)
            for number, n in sorted(wanted[pin]):
                theirs = tokens(paragraphs[number - 1])
                ch = chapters[n - 1]
                mine = shaped(zip(ch['toks'], ch['raws']))
                found = runs([t[0] for t in mine], [t[0] for t in theirs])
                kept = chain(found, max(found, key=lambda r: r[2]))
                a0, a1 = kept[0][0], kept[-1][0] + kept[-1][2]
                b0, b1 = kept[0][1], kept[-1][1] + kept[-1][2]
                tail = [loose(t[2]) for t in theirs[b1:]]
                ahead = [loose(t[2]) for t in mine[a1:a1 + GAP]]
                if loose(CLOSE) in tail[1:GAP + 1]:
                    more = tail.index(loose(CLOSE))
                    a1, b1 = min(len(mine), a1 + more), b1 + more
                elif 0 < len(tail) <= GAP and tail[-1] in ahead:
                    a1, b1 = a1 + ahead.index(tail[-1]) + 1, len(theirs)
                count = Counter()
                for kind, i1, i2, j1, j2 in collate(mine[a0:a1], theirs[b0:b1]):
                    count[kind] += 1
                    i1, i2, j1, j2 = a0 + i1, a0 + i2, b0 + j1, b0 + j2
                    rows.append(dict(
                        catalogue_id=pin, title=titles[pin], paragraph=number, chapter=n,
                        typed_verse=ch['verse'][min(i1, len(mine) - 1)], kind=kind,
                        commentary_reads=' '.join(t[1] for t in mine[i1:i2]),
                        quotation_reads=' '.join(t[1] for t in theirs[j1:j2]),
                        words_before=' '.join(t[1] for t in mine[max(a0, i1 - 4):i1]),
                        words_after=' '.join(t[1] for t in mine[i2:i2 + 4])))
                passages.append(dict(
                    catalogue_id=pin, title=titles[pin], paragraph=number, chapter=n,
                    typed_verses=sorted({ch['verse'][i] for i in range(a0, a1)}),
                    words_compared_in_commentary=a1 - a0, words_compared_in_quotation=b1 - b0,
                    minor_differences=sum(count[k] for k in MINOR),
                    other_differences=sum(v for k, v in count.items() if k not in MINOR)))
    rows.sort(key=lambda r: (r['chapter'], r['typed_verse'], r['catalogue_id'], r['paragraph']))
    with open(out_csv, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    passages.sort(key=lambda p: (p['chapter'], p['catalogue_id'], p['paragraph']))
    summary = dict(passages=len(passages),
                   passages_without_any_difference=sum(1 for p in passages if p['minor_differences'] + p['other_differences'] == 0),
                   words_compared_in_commentary=sum(p['words_compared_in_commentary'] for p in passages),
                   words_compared_in_quotation=sum(p['words_compared_in_quotation'] for p in passages),
                   differences=dict(sorted(Counter(r['kind'] for r in rows).items())), by_passage=passages)
    Path(out_json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print({k: v for k, v in summary.items() if k != 'by_passage'})


if __name__ == '__main__':
    main()
