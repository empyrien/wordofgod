"""Check the prayer's stopping points in two electronic editions and three typed volumes.

python3 -B editions.py OUT tablets.xhtml pmp92.html wolf.xhtml typed18.docx ms39.docx typed92.docx
Input descriptions and manual checks in README.md. No source text written.
"""
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from boundary import page_text
from typed import letters

START = letters('سبحانك يا إلهي لولا البلايا في سبيلك')
STOP = letters('المهيمن القيوم')
EXTENDED = letters('أنت العليم الخبير')
# Location IDs belong to the Reference Library. This is a documentary check
# at specified passages, not an unseen test or a rule learned from counts.
REFERENCES = [
    ("BH00018", 0, '752310949', "سبحانك اللهم", 'بگو يا حزب'),
    ("BH02524", 0, '556760768', "سبحانك اللهم", 'اوليا را'),
    ("PMP92", 1, '733557870', "سبحانك يا إلهي قد استظلت", ''),
    ("BH00005", 2, '809154310', 'عند ذلك ارتفع', ''),
    ("INBA18", 3, None, 'يا نعيم اين اذكار', ''),
    ("INBA39", 4, None, 'سبحانك اللهم', 'بگو يا حزب'),
    ("INBA92", 5, None, 'بسم الله الاقدس', '')
]


def article(path, code):
    source = path.read_text(encoding="utf-8-sig")
    anchors = re.split(r'''<a\b[^>]*\bid=["']''' + code + r'''["'][^>]*>''', source)
    assert len(anchors) == 2, code
    return letters(html.unescape(re.sub(r'<[^>]*>', ' ', anchors[1][:6000])))


def unique(options, part):
    found = [key for key, val in options if letters(val) in part]
    assert len(found) == 1, found
    return found[0]


def main(out, *files):
    assert len(files) == 6
    rows, openings = [], {}
    for name, i, code, next_start, after in REFERENCES:
        path = files[i]
        if code:
            s = article(path, code)
        else:
            s = page_text(path)[0]
        assert s.count(START) == 1, name
        a = s.index(START)
        b = s.index(STOP, a) + len(STOP)
        assert 405 <= b-a <= 505 and s[b:].startswith(letters(next_start)), name
        c = b
        if after:
            c = s.index(EXTENDED, b, b+390) + len(EXTENDED)
            assert c-b >= 300 and s[c:].startswith(letters(after)), name
        q = openings[name] = s[a:b]
        noun = unique([('amr','هذا الأمر'), ('zuhur','هذا الظهور')], q)
        obj = unique([('me','ليذكرني'), ('you','ليذكرك')], q)
        rows.append([name, code or '-', len(q), c-b, noun, obj,
                     hashlib.sha256(q.encode('utf-8')).hexdigest()])
    assert openings['PMP92'] == openings['BH02524']
    out.mkdir(parents=True)
    with (out/'editions.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['source','ref','opening_letters','additional_letters',
                         'noun','object','normalized_opening_sha256'])
        writer.writerows(rows)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
