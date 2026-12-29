"""Typed INBA compact-form search. Run: python3 -B unnamed_typed.py MANIFEST OUT [--context].
Primary forms are as fixed in the research plan; variants are explicitly exploratory.
Coordinates are zero-based DOCX paragraphs (including blanks), half-open character offsets
in the continuous compact stream, and last recognized typed page marker, not manuscript pages.
"""
import argparse
from bisect import bisect_right
from collections import Counter
import csv
from pathlib import Path
import re
import unicodedata as ud
from xml.etree import ElementTree as ET
from zipfile import ZipFile

PRIMARY = ['من غیر اسم', 'بدون اسم', 'بی اسم', 'من غیر نام', 'بدون نام', 'عدد واحد']
EXPLORE = ['بغیر اسم', 'بغیر نام', 'غیر اسم', 'غیر نام', 'بی نام', 'بلا اسم', 'بلا نام',
           'لا اسم', 'لا نام', 'بی اسامی', 'بدون اسامی', 'من غیر اسامی', 'بلا اسامی',
           'غیر مسمی', 'بی مسمی', 'بدون مسمی', 'من غیر ذکر اسم', 'بدون ذکر اسم',
           'بی ذکر اسم', 'بغیر ذکر اسم', 'من غیر ذکر نام', 'بدون ذکر نام',
           'بغیر ذکر نام', 'عدد الواحد', 'عدد حرف واحد', 'عدد اسم واحد', 'اعداد واحد', 'عدد اسم اعظم', 'عدد اسمی اعظم', 'عدد نوزده', 'عدد تسعة عشر',
           'عدم ذکر اسم', 'اسم نوشته نشد', 'اسماء نوشته نشد', 'اسم ذکر نشد', 'اسماء ذکر نشد',
           'اسم مرقوم نشد', 'اسماء مرقوم نشد', 'اسم نداشت', 'اسامی نداشت', 'اسم ننوشته',
           'اسماء ننوشته', 'من دون اسم', 'مندون نام', 'من دون ذکر اسم', 'من دون اسامی']
TRANSLATE = str.maketrans('کیىۀہەؤئأإآٱ', 'كييهههوياااا')
PAGE = re.compile(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)')

def letters(s):
    return re.sub(r'[^ء-غف-يپچژگ]', '', ud.normalize('NFKD', s).translate(TRANSLATE))

def paragraphs(path):
    with ZipFile(path) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    return [''.join(e.text or '' for e in p.iter() if e.tag.endswith('}t'))
            for p in root.iter() if p.tag.endswith('}p')]

def stream(paras):
    pieces, loc, ends = [], [], []
    page, offset = 0, 0
    for i, text in enumerate(paras):
        text = ''.join(str(int(c)) if c.isdecimal() else c for c in text)
        marker = PAGE.match(text)
        if marker:
            page = int(marker[1] or marker[2])
            text = text[marker.end():]
        compact = letters(text)
        if compact:
            pieces.append(compact)
            loc.append((i, page))
            offset += len(compact)
            ends.append(offset)
    return ''.join(pieces), loc, ends

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('manifest', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--context', action='store_true')
    args = parser.parse_args()
    with args.manifest.open() as f:
        volumes = list(csv.DictReader(f, delimiter='\t'))
    rows = []
    for vol in volumes:
        primary_spans = []

        paras = paragraphs(vol['docx'])
        compact, loc, ends = stream(paras)
        for category, terms in [('primary', PRIMARY), ('exploratory', EXPLORE)]:
            for term in terms:
                for hit in re.finditer('(?=' + letters(term) + ')', compact):
                    start, end = hit.start(), hit.start() + len(letters(term))
                    # For exploratory suffixes of primary forms keep only independent candidates.
                    if category == 'exploratory' and any(a <= start and b >= end for a,b in primary_spans):
                        continue
                    if category == 'primary':
                        primary_spans.append((start,end))
                    i, j = bisect_right(ends,start), bisect_right(ends,end-1)
                    (p, page), (q, last_page) = loc[i],loc[j]
                    rows.append(dict(category=category, term=term, volume=vol['witness'],
                                     first_paragraph=p,last_paragraph=q,first_marker=page,last_marker=last_page,
                                     start=start,end=end))
                    if args.context:
                        print(f"{category} {term} v{vol['witness']} p{p}-{q} marker {page}-{last_page} @{start}")
                        print(compact[max(0,start-125):start] + ' [ ' + compact[start:end] + ' ] ' + compact[end:end+170])
    rows.sort(key=lambda r: (int(r['volume']),r['start'],r['category']))
    with args.out.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(volumes), 'volumes searched;', len(rows),'matches')
    print(Counter(r['term'] for r in rows))

if __name__ == '__main__':
    main()
