"""Build blind reader kits: every possible verse end in a chapter is numbered, with no sign of which ones the typed transcription marks.

Usage: python3 kit.py <typed transcription> <out folder> <chapter> [<chapter> ...]
"""
import random
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import qa_parse as q

TAN = 'ً'

def tokens(ch):
    """Words in order with the printed page, and whether a typed star follows each word."""
    out, page = [], ch['pages'][0]
    for kind, val in ch['body']:
        if kind == 'page':
            page = val
            continue
        parts = val.split('*')
        for k, part in enumerate(parts):
            if k > 0:
                if out:
                    out[-1]['star'] += 1
                else:
                    out.append(dict(w='', page=page, star=1))
            for w in part.split():
                if re.fullmatch(r'[_\W]+', w):
                    continue
                out.append(dict(w=w, page=page, star=0))
    return out

def pdf_page(p):
    """The scan carries written pages 62-63 before 56-61; elsewhere PDF page = written page + 4."""
    if 56 <= p <= 61:
        return p + 6
    if p in (62, 63):
        return p - 2
    return p + 4

def is_rhyme(w):
    sk = q.strip_marks(w)
    return TAN in w[-3:] and sk[-1:] in ('ا', 'ء', 'ى')

def candidates(ch):
    toks = tokens(ch)
    cands = []
    for i, t in enumerate(toks):
        last = i == len(toks) - 1
        if t['star'] or is_rhyme(t['w']) or last:
            cands.append(i)
    return toks, cands

def kit_text(ch):
    toks, cands = candidates(ch)
    idx = {i: k + 1 for k, i in enumerate(cands)}
    lines, cur, page = [], [], None
    for i, t in enumerate(toks):
        if t['page'] != page:
            if cur:
                lines.append(' '.join(cur)); cur = []
            page = t['page']
            lines.append(f'\n===== written page {page} (PDF page {pdf_page(page)}) =====')
        if t['w']:
            cur.append(t['w'])
        if i in idx:
            cur.append(f'[{idx[i]}]')
            lines.append(' '.join(cur)); cur = []
    if cur:
        lines.append(' '.join(cur))
    return '\n'.join(lines), toks, cands

if __name__ == '__main__':
    q.SRC = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    chapters = q.load()
    print('seeded draw:', random.Random(4662).sample(range(2, 112), 19))
    for n in map(int, sys.argv[3:]):
        text, toks, cands = kit_text(chapters[n - 1])
        (out / f'ch{n:03d}.txt').write_text(text + '\n', encoding='utf-8')
        print(n, 'written pages', chapters[n - 1]['pages'], 'numbered places', len(cands))
