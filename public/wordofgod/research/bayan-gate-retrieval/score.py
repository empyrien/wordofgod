"""Recover original-language Arabic Bayán gates from Persian commentary."""
import argparse
from collections import Counter
import hashlib
import html
import itertools
import json
import math
from pathlib import Path
import re
import unicodedata

FOLD = str.maketrans('أإآٱككىیيئـ', 'ااااککیییی ')
PAGE = re.compile(r'^\s*ص\s+(\d+)\s*$')
WORD = re.compile(r'[\u0621-\u063a\u0641-\u064a\u066e-\u066f\u0671-\u06d3]+')
QUOTATION = re.compile(r'«[^»]*»|“[^”]*”|”[^“]*“|"[^"]*"|‹[^›]*›')
PERSIAN_HEADER = re.compile(r'^الباب\s+(.+?)\s+من الواحد\s+(.+?)$')
SUMMARY = re.compile(r'ملخص\s+این\s+(?:باب|بیان)\s+(?:انکه|ان\s+که)\b')
PERSIAN_ORDINALS = (
    'الاول الثانی الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر'
).split()
ARABIC_ORDINALS = ('الحادی', *PERSIAN_ORDINALS[1:9])
NUMBERS = set('''
واحد واحدة اثنان اثنین اثنی اثنتان اثنتین ثلاث ثلاثة اربع اربعة خمس خمسة ست ستة
سبع سبعة ثمان ثمانی ثمانیة ثمانین تسع تسعة عشر عشرة عشرون عشرین ثلاثین ثلاثون
اربعین اربعون خمسین خمسون ستین ستون سبعین سبعون تسعین تسعون مائة مایة مایات ماتین
ماتان مایتین مایتان مایتی مایتا الف الفان الفین الاف مئات مایتین مایتان
یك یک دو سه چار چهار پنج شش هفت هشت نه ده یازده دوازده سیزده چهارده پانزده
شانزده هفده هیجده هجده نوزده بیست سی چهل پنجاه شصت هفتاد هشتاد نود صد دویست
سیصد چهارصد پانصد ششصد هفتصد هشتصد نهصد هزار میلیون نخست دوم سوم چهارم پنجم
ششم هفتم هشتم نهم دهم یازدهم دوازدهم هزاری
'''.split())
NUMBERS |= {term[2:] for term in (*PERSIAN_ORDINALS, *ARABIC_ORDINALS)}
ARABIC = {
    'V': ['bl50', 'bl51', 'bl52', 'bl53', 'bl54', 'bl55', 'bl56', 'bl57',
          'bl58', 'bl59', 'bl5a', 'bl5b', 'bl5c', 'bl5d', 'bl5e'],
    'IX': ['bl7a', 'bl7b', 'bl7c', 'bl7d', 'bl7e', 'bl7f', 'bl7g', 'bl7h', 'bl7i'],
}
UNITS = {'V': ('الخامس', 4), 'IX': ('التاسع', 1)}


def normalize(text):
    return ''.join(
        c for c in unicodedata.normalize('NFKC', text).translate(FOLD)
        if unicodedata.category(c) != 'Mn' and c != '\u0640'
    )


def count_type(word):
    form = word[1:] if word.startswith('و') and word not in NUMBERS else word
    return len(word) >= 3 and form not in NUMBERS and form.removeprefix('ال') not in NUMBERS


def tokens(text):
    return WORD.findall(text)


def persian_gates(path, unit):
    target, first = UNITS[unit]
    headers = []
    lines = []
    page = None
    for line in path.read_text(encoding='utf-8').splitlines():
        marker = PAGE.fullmatch(line)
        if marker:
            page = int(marker[1])
            continue
        line = normalize(line)
        header = PERSIAN_HEADER.fullmatch(line.strip())
        if header:
            headers.append((len(lines), header[1], header[2], page))
        lines.append((line, page))
    gates = []
    for index, (line, heading, volume, page) in enumerate(headers):
        if volume != target:
            continue
        end = headers[index + 1][0] if index + 1 < len(headers) else len(lines)
        section = lines[line + 1:end]
        gates.append((heading, page, section))
    expected = (*PERSIAN_ORDINALS, *(
        f'{term} و العشر' for term in ARABIC_ORDINALS
    )) if unit == 'V' else PERSIAN_ORDINALS
    if [re.sub(r'\s+', ' ', gate[0]) for gate in gates] != list(expected):
        raise ValueError(f'{unit}: unexpected Persian gate headings')
    parsed = []
    for heading, page, section in gates[first-1:first-1+len(ARABIC[unit])]:
        body = '\n'.join(text for text, _ in section)
        cue = SUMMARY.search(body)
        if cue:
            body = body[cue.end():]
        elif unit == 'IX' and heading == 'السابع' and section[1][0].startswith('بانکه اصل'):
            # This gate's single Arabic rubric line is followed by Persian without the usual cue.
            body = '\n'.join(text for text, _ in section[1:])
        else:
            raise ValueError(f'{unit}: no Persian summary cue on page {page}')
        quote_count = len(QUOTATION.findall(body))
        # Empty token is a boundary, so exact runs cannot cross a quotation.
        parts = QUOTATION.split(body)
        words = []
        for part in parts:
            if words:
                words.append('')
            words.extend(tokens(part))
        parsed.append((words, {'printed_start_page': page, 'explicit_quotes_removed': quote_count}))
    return parsed


def arabic_gates(path, unit):
    _, first = UNITS[unit]
    source = path.read_text(encoding='utf-8')
    gates = []
    for number, anchor in enumerate(ARABIC[unit], first):
        element = re.findall(fr'<p id="{anchor}"[^>]*>(.*?)</p>', source, re.DOTALL)
        if len(element) != 1:
            raise ValueError(f'{unit}.{number}: missing or repeated Arabic anchor {anchor}')
        body = normalize(html.unescape(re.sub(r'<[^>]+>', '', element[0])))
        if number > 1:
            ordinal = PERSIAN_ORDINALS[number-1] if number <= 10 else ARABIC_ORDINALS[number-11]
            order = r'(?:\s+من بعد العشر)' if number > 10 else ''
            if number == 11:
                ordinal = '(?:الحادی|الواحد)'
            pattern = fr'^\s*ثم\s+(?:انتم\s+فی\s+)?{ordinal}{order}\s+'
            body, removed = re.subn(pattern, '', body, count=1)
            if removed != 1:
                raise ValueError(f'{unit}.{number}: unexpected Arabic ordinal at {anchor}')
        gates.append((tokens(body), anchor))
    return gates


def mask_runs(words, fourgrams):
    masked = set()
    for i in range(len(words) - 3):
        if tuple(words[i:i+4]) in fourgrams:
            masked.update(range(i, i + 4))
    return [word for i, word in enumerate(words) if i not in masked], len(masked)


def evaluate(persian, arabic, first, fourgrams=None):
    rows = []
    distribution = Counter({0: 1})
    for block in range(0, len(persian), 3):
        candidates = [set(filter(count_type, words)) for words, _ in arabic[block:block+3]]
        counts = Counter(itertools.chain.from_iterable(candidates))
        weights = {term: (1 + math.log(4 / (1 + d))) ** 2 for term, d in counts.items()}
        winners = []
        for offset, (words, metadata) in enumerate(persian[block:block+3]):
            masked = 0
            if fourgrams is not None:
                words, masked = mask_runs(words, fourgrams)
            query = counts.keys() & set(filter(count_type, words))
            query_norm = sum(weights[term] for term in sorted(query))
            scores = []
            shared = []
            for candidate in candidates:
                overlap = sorted(query & candidate)
                numerator = sum(weights[term] for term in overlap)
                candidate_norm = sum(weights[term] for term in sorted(candidate))
                denominator = math.sqrt(query_norm * candidate_norm)
                scores.append(numerator / denominator if denominator else 0.)
                shared.append(overlap)
            top = [i for i, score in enumerate(scores)
                   if math.isclose(score, max(scores), rel_tol=0., abs_tol=1e-12)]
            winner = top[0] if len(top) == 1 else None
            winners.append(winner)
            rows.append({
                'gate': first + block + offset,
                **metadata,
                'candidates': list(range(first + block, first + block + 3)),
                'arabic_anchors': [anchor for _, anchor in arabic[block:block+3]],
                'scores': scores,
                'matched_terms': shared,
                'masked_word_positions': masked,
                'predicted_gate': first + block + winner if winner is not None else None,
                'hit': winner == offset,
            })
        counts = Counter(sum(winner == target for winner, target in zip(winners, perm))
                         for perm in itertools.permutations(range(3)))
        joint = Counter()
        for a, a_count in distribution.items():
            for b, b_count in counts.items():
                joint[a + b] += a_count * b_count
        distribution = joint
    hits = sum(row['hit'] for row in rows)
    tail = sum(n for k, n in distribution.items() if k >= hits)
    return {'hits': hits, 'gates': len(rows), 'null': dict(sorted(distribution.items())),
            'tail_count': tail, 'permutation_count': sum(distribution.values()),
            'p': tail / sum(distribution.values()), 'rows': rows}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('persian_export', type=Path)
    parser.add_argument('arabic_v', type=Path)
    parser.add_argument('arabic_ix', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = {'protocol_sha256': digest(Path(__file__).with_name('protocol.md')),
              'persian_export_sha256': digest(args.persian_export), 'units': {}}
    for unit, path in [('V', args.arabic_v), ('IX', args.arabic_ix)]:
        persian = persian_gates(args.persian_export, unit)
        arabic = arabic_gates(path, unit)
        fourgrams = {tuple(words[i:i+4]) for words, _ in arabic
                     for i in range(len(words) - 3)}
        first = UNITS[unit][1]
        result['units'][unit] = {
            'arabic_html_sha256': digest(path),
            'primary': evaluate(persian, arabic, first),
            'long_match_mask': evaluate(persian, arabic, first, fourgrams),
        }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                           encoding='utf-8')


if __name__ == '__main__':
    main()
