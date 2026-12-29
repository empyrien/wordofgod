"""Parse the Afnan Library INBA 3 typed transcription of the Qayyum al-Asma into chapters and star-delimited segments."""
import re, unicodedata, hashlib, json, sys
from pathlib import Path

SRC = None  # set by the caller: path to the textutil export of the typed transcription
SHA = '7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189'
HEAD = re.compile(r'^\s*سور[ةه]\s')
PAGE = re.compile(r'^\s*ص\s*([٠-٩0-9]+)\s*$')
DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
TANWIN = 'ً'

def strip_marks(s):
    s = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in s if not unicodedata.combining(c)).replace('ـ', '')

def load():
    raw = SRC.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA, 'unexpected transcription file'
    lines = raw.decode('utf-8').split('\n')
    heads = [i for i, l in enumerate(lines) if HEAD.match(l) and len(l) < 120]
    assert len(heads) == 111
    page = None
    page_at = {}
    for i, l in enumerate(lines):
        m = PAGE.match(l)
        if m:
            page = int(m.group(1).translate(DIG))
        page_at[i] = page
    chapters = []
    for n, a in enumerate(heads, 1):
        b = heads[n] if n < 111 else len(lines)
        head = lines[a]
        title, _, rest = head.partition('و هي')
        extra = head.split('آية', 1)[1] if 'آية' in head else ''
        items = []  # (kind, value)
        start_page = page_at[a] if page_at[a] is not None else 3
        if n == 1:
            start_page = 3
        # a heading directly after a page mark belongs to that page; otherwise the heading sits on the page already open
        pages = [start_page]
        body = [('text', extra)] if extra.strip() else []
        for i in range(a + 1, b):
            m = PAGE.match(lines[i])
            if m:
                p = int(m.group(1).translate(DIG))
                # page marks that only precede the next heading still belong to this chapter's span
                if any(lines[j].strip() and not PAGE.match(lines[j]) for j in range(i + 1, b)):
                    pages.append(p)
                    body.append(('page', p))
                continue
            if lines[i].strip():
                body.append(('text', lines[i]))
        chapters.append(dict(n=n, heading=head.strip(), title=title.strip(), pages=pages, body=body))
    return chapters

def segments(ch):
    """Return star-delimited segments with the printed page on which each one ends."""
    segs, cur, page = [], '', ch['pages'][0]
    stars = 0
    for kind, val in ch['body']:
        if kind == 'page':
            page = val
            continue
        parts = val.split('*')
        for k, part in enumerate(parts):
            if k > 0:
                stars += 1
                segs.append(dict(text=re.sub(r'\s+', ' ', cur).strip(), page=page, closed=True))
                cur = ''
            cur += ' ' + part
    if cur.strip():
        segs.append(dict(text=re.sub(r'\s+', ' ', cur).strip(), page=page, closed=False))
    return segs, stars

if __name__ == '__main__':
    SRC = Path(sys.argv[1])
    chs = load()
    out = []
    for ch in chs:
        segs, stars = segments(ch)
        out.append(dict(n=ch['n'], title=strip_marks(ch['title']), pages=ch['pages'], stars=stars,
                        nonempty=sum(1 for s in segs if s['text']), empty=sum(1 for s in segs if not s['text']),
                        unclosed_tail=bool(segs and not segs[-1]['closed'])))
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
