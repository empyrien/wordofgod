#!/usr/bin/env python3
# page.py -- frozen, exploratory survey of EXPLICIT, LITERAL directions about the
# material layout of text (ink colour, margin, facing page, interlinear addition,
# text in the centre of a drawn figure) in the Writings of the Bab (BB) and
# Baha'u'llah (BH), with 'Abdu'l-Baha (AB) used only as a base-rate comparison.
#
# Design is described in page.md and is FROZEN. This script invents no findings:
# it emits located candidates (coordinates only -- the corpus text is never written
# to OUT), per-panel base rates, and a synthetic self-check. All human judgement of
# meaning, novelty and authority happens afterwards, off this script.
#
# Usage (offline, run by the supervisor):
#   python3 -B page.py RAW OUT
#   python3 -B page.py RAW OUT --read     # prints shortlist windows to terminal, saves nothing
#
# Standard library only. No network, no subprocess, no import of other study code.

import sys
import os
import csv
import json
import unicodedata
import hashlib

# ----------------------------------------------------------------------------- #
# Frozen parameters
# ----------------------------------------------------------------------------- #
WINDOW_RADIUS = 10          # tokens on each side of a writing word
SHINGLE = 6                 # consecutive words used for the formula test
FORMULA_FAMILY_MAX = 4      # a shingle in >4 families is treated as a shared formula
SHORTLIST_SCORE_MIN = 3     # HIGH-risk G1 candidates need at least this literal score

# ----------------------------------------------------------------------------- #
# Normalization (search key only; reporting is by coordinate)
# ----------------------------------------------------------------------------- #
_FOLD = {
    'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا',  # hamza-alif -> alif
    'ى': 'ي', 'ی': 'ي',   # alif-maqsura, Persian ya -> ya
    'ک': 'ك',                        # Persian kaf -> kaf
    'ۀ': 'ه', 'ة': 'ه',    # heh-ye, ta-marbuta -> heh
    'ؤ': 'و',                        # waw-hamza -> waw
    'ئ': 'ي',                        # ya-hamza -> ya
    'ء': '',                              # standalone hamza -> drop
    'ـ': '',                              # tatwil -> drop
}


def normalize(s):
    s = unicodedata.normalize('NFKC', s)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    return ''.join(_FOLD.get(ch, ch) for ch in s)


_PRE1 = ('و', 'ف')          # wa, fa
_PRE2 = ('ب', 'ك', 'ل')  # bi, ka, li


def stems(tok):
    """Normalized token plus a few proclitic-stripped forms used for matching."""
    out = {tok}
    if tok[:1] in _PRE1 and len(tok) > 2:
        out.add(tok[1:])
    for b in list(out):
        if b[:1] in _PRE2 and len(b) > 2:
            out.add(b[1:])
    for b in list(out):
        if b.startswith('ال') and len(b) > 3:   # leading 'al-'
            out.add(b[2:])
    return out


# ----------------------------------------------------------------------------- #
# Frozen lexicon (method's own controlled vocabulary; written to glossary.tsv)
# Entries are raw; they are normalized at build time so both sides fold alike.
# ----------------------------------------------------------------------------- #
RAW_CATS = {
    # explicit writing / inscribing (the ANCHOR). "kitab" (book) is deliberately absent.
    'WRITE': ['كتب', 'اكتب', 'اكتبوا', 'اكتبي', 'نكتب', 'تكتب', 'يكتب', 'كتابة', 'مكتوب',
              'ارقم', 'ارقموا', 'رقم', 'مرقوم', 'يرقم', 'نقش', 'انقش', 'انقشوا', 'منقوش',
              'ينقش', 'نقشت', 'مسطور', 'سطرت', 'رسم', 'ارسم', 'ارسموا', 'مرسوم', 'مدون',
              'دونوا', 'ليكتب', 'لتكتب',
              'بنویس', 'نویس', 'نوشته', 'نوشت', 'مینویس', 'نگار', 'بنگار', 'نگاشته',
              'نوشتند', 'نوشتن'],
    # concrete writing materials (boost literal score; NOT an anchor on their own)
    'MATERIAL': ['مداد', 'حبر', 'قلم', 'اقلام', 'دواة', 'لوح', 'الواح', 'ورق', 'ورقة',
                 'صحيفة', 'صحائف', 'كاغذ', 'قرطاس', 'جلد', 'دفتر'],
    # colour terms
    'COLOR': ['احمر', 'حمراء', 'حمرة', 'قرمز', 'قرمزي', 'ارغوان', 'ارغواني', 'سرخ', 'لعل',
              'ذهب', 'ذهبي', 'مذهب', 'طلا', 'طلايي', 'ابيض', 'بيضاء', 'اسود', 'سوداء',
              'سياه', 'اخضر', 'خضراء', 'سبز', 'ازرق', 'زرقاء', 'اصفر', 'صفراء'],
    # typical metaphor companions of colour (set the metaphor flag)
    'COLOR_META': ['خمر', 'خمرة', 'وجه', 'خد', 'شفق', 'دم', 'ورد', 'شفة', 'عين', 'ياقوت',
                   'شمس', 'نور', 'بحر', 'صبح', 'فجر', 'كاس', 'كوثر', 'رحيق'],
    # concrete margin words
    'MARGIN': ['هامش', 'هوامش', 'حاشية', 'حواشي', 'طرة', 'ذيل'],
    # drawn figures
    'SHAPE': ['هيكل', 'هياكل', 'دائرة', 'دوائر', 'مربع', 'مثلث', 'مخمس', 'خماسي', 'نجمة',
              'نجم', 'وفق', 'اوفاق', 'طلسم', 'خاتم', 'حلقة', 'قوس', 'شكل', 'اشكال', 'جدول',
              'مستطيل', 'معين'],
    # centre / interior
    'CENTER': ['وسط', 'مركز', 'قلب', 'داخل', 'جوف', 'باطن', 'ضمن'],
    # facing / recto-verso / two pages
    'FACING': ['مقابل', 'المقابل', 'مقابلة', 'تلقاء', 'ظهر', 'بطن', 'صفحتين', 'ورقتين', 'وجهين'],
    # page words
    'PAGE': ['صفحة', 'صفحات', 'صحيفة', 'ورقة', 'ورق', 'كاغذ'],
    # "between" and "line(s)" -> interlinear when both present
    'BETWEEN': ['بين', 'ميان', 'لابلای', 'لای'],
    'LINE': ['سطر', 'سطور', 'اسطر', 'خط', 'خطوط', 'سطرين'],
    # command mood
    'IMP': ['اكتب', 'اكتبوا', 'اكتبي', 'ارقم', 'ارقموا', 'انقش', 'انقشوا', 'ارسم', 'ارسموا',
            'اجعل', 'اجعلوا', 'ضع', 'ضعوا',
            'اذكر', 'اذكروا', 'ليكتب', 'لتكتب', 'ليرقم', 'بنویس', 'بنگار', 'قل', 'قولوا', 'دونوا'],
    # modal necessity / fittingness
    'MODAL': ['ينبغي', 'يجب', 'يلزم', 'لازم', 'واجب', 'حري', 'باید', 'لابد', 'ضروري'],
}
CATS = {name: set(normalize(w) for w in lst) for name, lst in RAW_CATS.items()}

TYPE_RISK = {
    'shape_center': 'HIGH', 'shape': 'HIGH', 'interlinear': 'HIGH',
    'facing': 'HIGH', 'margin': 'HIGH', 'color': 'MED',
}
TYPE_PRIORITY = ['shape_center', 'shape', 'interlinear', 'facing', 'margin', 'color']
GRADE_RANK = {'G3': 3, 'G2': 2, 'G1': 1}


def tags_of(nt):
    r = set()
    sv = stems(nt)
    for name, st in CATS.items():
        if sv & st:
            r.add(name)
    return r


# ----------------------------------------------------------------------------- #
# Core detector: scan one paragraph's normalized tokens -> candidate dicts
# Indices in the returned dict are 1-based word positions within the paragraph.
# ----------------------------------------------------------------------------- #
def detect(norm_tokens):
    n = len(norm_tokens)
    tagged = [tags_of(t) if t else set() for t in norm_tokens]

    def idxs(cat, lo, hi):
        return [j for j in range(lo, hi + 1) if cat in tagged[j]]

    best = {}  # (type) -> candidate (best score for this paragraph)
    for i in range(n):
        if 'WRITE' not in tagged[i]:
            continue
        lo = max(0, i - WINDOW_RADIUS)
        hi = min(n - 1, i + WINDOW_RADIUS)

        color_i = idxs('COLOR', lo, hi)
        margin_i = idxs('MARGIN', lo, hi)
        shape_i = idxs('SHAPE', lo, hi)
        center_i = idxs('CENTER', lo, hi)
        facing_i = idxs('FACING', lo, hi)
        between_i = idxs('BETWEEN', lo, hi)
        line_i = idxs('LINE', lo, hi)
        material_i = idxs('MATERIAL', lo, hi)
        imp_i = idxs('IMP', lo, hi)
        modal_i = idxs('MODAL', lo, hi)

        has_shape_center = bool(shape_i) and bool(center_i)
        has_interlinear = bool(between_i) and bool(line_i)

        flags = {
            'shape_center': has_shape_center,
            'shape': bool(shape_i),
            'interlinear': has_interlinear,
            'facing': bool(facing_i),
            'margin': bool(margin_i),
            'color': bool(color_i),
        }
        if not any(flags.values()):
            continue
        ctype = next(t for t in TYPE_PRIORITY if flags[t])

        cats = sorted(c for c in ('COLOR', 'MARGIN', 'SHAPE', 'CENTER', 'FACING',
                                  'BETWEEN', 'LINE', 'MATERIAL', 'IMP', 'MODAL')
                      if idxs(c, lo, hi))

        # metaphor flag: a colour sits next to a metaphor companion, no material present
        metaphor = False
        if color_i and not material_i:
            for ci in color_i:
                for mj in range(max(0, ci - 3), min(n - 1, ci + 3) + 1):
                    if 'COLOR_META' in tagged[mj]:
                        metaphor = True
                        break
                if metaphor:
                    break

        # contributing indices -> reported span
        contrib = [i]
        for lst in (color_i, margin_i, shape_i, center_i, facing_i,
                    between_i, line_i, material_i):
            contrib.extend(lst)
        span_lo, span_hi = min(contrib), max(contrib)

        # grade
        grade = 'G3' if imp_i else ('G2' if modal_i else 'G1')

        # nearest writing<->layout distance
        layout_idx = color_i + margin_i + shape_i + center_i + facing_i + between_i + line_i
        near = min(abs(i - j) for j in layout_idx) if layout_idx else WINDOW_RADIUS

        score = 0
        if material_i:
            score += 2
        if TYPE_RISK[ctype] == 'HIGH':
            score += 2
        if color_i and material_i:
            score += 1
        if imp_i:
            score += 2
        if modal_i:
            score += 1
        if near <= 4:
            score += 1
        if metaphor and not material_i:
            score -= 3

        excluded = (ctype == 'color') and metaphor and (not material_i) and (not imp_i) and (not modal_i)

        cand = {
            'type': ctype,
            'grade': grade,
            'linear_risk': TYPE_RISK[ctype],
            'literal_score': score,
            'metaphor_flag': metaphor,
            'excluded': excluded,
            'cats': cats,
            'win_lo': lo, 'win_hi': hi,          # 0-based window for shingles
            'span_lo1': span_lo + 1, 'span_hi1': span_hi + 1,  # 1-based report span
        }
        prev = best.get(ctype)
        if prev is None or cand['literal_score'] > prev['literal_score']:
            best[ctype] = cand
    return list(best.values())


# ----------------------------------------------------------------------------- #
# Self-check: invented sentences (NOT corpus). Must pass before trusting census.
# ----------------------------------------------------------------------------- #
CONTROLS = [
    # (label, sentence, polarity, expected_type_or_None)
    ('pos_color_margin', 'اكتب هذه الكلمات بالمداد الاحمر في الهامش', 'pos', 'margin'),
    ('pos_shape_center', 'ارقم اسم الله في وسط الدائرة', 'pos', 'shape_center'),
    ('pos_interlinear', 'ليكتب المعنى بين السطور بالقلم', 'pos', 'interlinear'),
    ('pos_facing', 'اكتب الصحيفة الاولى في الصفحة المقابلة', 'pos', 'facing'),
    ('pos_gold_haykal', 'انقشوا الاسم بالذهب في وسط الهيكل', 'pos', 'shape_center'),
    ('pos_persian', 'این کلمات را به مداد سرخ در حاشیه بنویس', 'pos', 'margin'),
    ('pos_color_only', 'اكتبوا الايات بالمداد الاحمر', 'pos', 'color'),
    ('neg_red_wine', 'شربوا خمرا حمراء من كاس', 'neg', None),
    ('neg_red_dawn', 'طلع الشفق الاحمر', 'neg', None),
    ('neg_white_face', 'وجه الله الابيض', 'neg', None),
    ('neg_write_no_layout', 'كتب الكتاب في اللوح المحفوظ', 'neg', None),
    ('neg_shape_no_write', 'قلب الدائرة نور', 'neg', None),
    ('neg_red_pen', 'ذكر القلم الاحمر', 'neg', None),
]


def run_controls():
    rows = []
    ok = True
    for label, sent, pol, exp in CONTROLS:
        toks = [normalize(w) for w in sent.split()]
        cands = [c for c in detect(toks) if not c['excluded']]
        got_types = sorted(set(c['type'] for c in cands))
        if pol == 'pos':
            passed = (len(cands) >= 1) and (exp in got_types)
        else:
            passed = (len(cands) == 0)
        ok = ok and passed
        rows.append({
            'label': label, 'polarity': pol, 'expected_type': exp or '-',
            'observed_types': ','.join(got_types) or '-',
            'n_candidates': len(cands), 'pass': 'yes' if passed else 'no',
        })
    return ok, rows


# ----------------------------------------------------------------------------- #
# I/O helpers
# ----------------------------------------------------------------------------- #
def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 16), b''):
            h.update(chunk)
    return h.hexdigest()


def load_records(path):
    meta = {}
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            pin = (row.get('pin') or '').strip()
            if pin:
                meta[pin] = (
                    (row.get('family') or '-').strip(),
                    (row.get('panel') or '-').strip(),
                    (row.get('lang') or '-').strip(),
                )
    return meta


def iter_paragraphs(forms_path):
    """Yield (pin, paragraph_int, surface_tokens) for non-blank forms.tsv lines."""
    with open(forms_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line.strip():
                continue
            parts = line.split('\t')
            if len(parts) < 3:
                continue
            pin = parts[0].strip()
            try:
                para = int(parts[1])
            except ValueError:
                continue
            yield pin, para, parts[2:]


def coord_hash(pin, para, ctype):
    return hashlib.sha256(('%s|%d|%s' % (pin, para, ctype)).encode('utf-8')).hexdigest()


# ----------------------------------------------------------------------------- #
# Main
# ----------------------------------------------------------------------------- #
def main():
    if len(sys.argv) < 3:
        sys.stderr.write('usage: python3 -B page.py RAW OUT [--read]\n')
        return 2
    raw, out = sys.argv[1], sys.argv[2]
    read_mode = (len(sys.argv) >= 4 and sys.argv[3] == '--read')

    forms_path = os.path.join(raw, 'forms.tsv')
    records_path = os.path.join(raw, 'records.csv')
    for p in (forms_path, records_path):
        if not os.path.exists(p):
            sys.stderr.write('missing input: %s\n' % p)
            return 2

    meta = load_records(records_path)

    # ---- self-check -------------------------------------------------------- #
    controls_ok, control_rows = run_controls()

    # ---- pass 1: candidates + base rates ----------------------------------- #
    panels = ('BB', 'BH', 'AB', '-')
    base = {p: {'paragraphs': 0, 'write': 0, 'color': 0, 'shape': 0,
                'margin': 0, 'candidate': 0} for p in panels}

    candidates = []      # all candidate rows (every panel)
    surf_cache = {}      # (pin,para) -> surface tokens, only for candidate paragraphs
    n_paragraphs = 0

    for pin, para, surface in iter_paragraphs(forms_path):
        n_paragraphs += 1
        fam, panel, lang = meta.get(pin, ('-', '-', '-'))
        pkey = panel if panel in base else '-'
        base[pkey]['paragraphs'] += 1

        norm = [normalize(w) for w in surface]
        tagsets = [tags_of(t) if t else set() for t in norm]
        if any('WRITE' in t for t in tagsets):
            base[pkey]['write'] += 1
        if any('COLOR' in t for t in tagsets):
            base[pkey]['color'] += 1
        if any('SHAPE' in t for t in tagsets):
            base[pkey]['shape'] += 1
        if any('MARGIN' in t for t in tagsets):
            base[pkey]['margin'] += 1

        cands = detect(norm)
        if not cands:
            continue
        base[pkey]['candidate'] += 1
        surf_cache[(pin, para)] = surface
        for c in cands:
            c.update({'pin': pin, 'family': fam, 'panel': panel, 'lang': lang,
                      'paragraph': para})
            # window shingles (normalized) for the formula test
            win = [norm[j] for j in range(c['win_lo'], c['win_hi'] + 1)]
            grams = set()
            if len(win) >= SHINGLE:
                for k in range(len(win) - SHINGLE + 1):
                    grams.add(tuple(win[k:k + SHINGLE]))
            c['_grams'] = grams
            candidates.append(c)

    # ---- pass 2: count families per shingle used by a shortlist-eligible cand #
    def eligible(c):
        if c['panel'] not in ('BB', 'BH') or c['excluded']:
            return False
        if GRADE_RANK[c['grade']] >= 2:
            return True
        return c['linear_risk'] == 'HIGH' and (not c['metaphor_flag']) \
            and c['literal_score'] >= SHORTLIST_SCORE_MIN

    target = set()
    for c in candidates:
        if eligible(c):
            target |= c['_grams']

    gram_fams = {}
    if target:
        for pin, para, surface in iter_paragraphs(forms_path):
            fam = meta.get(pin, ('-', '-', '-'))[0]
            norm = [normalize(w) for w in surface]
            if len(norm) < SHINGLE:
                continue
            for k in range(len(norm) - SHINGLE + 1):
                g = tuple(norm[k:k + SHINGLE])
                if g in target:
                    gram_fams.setdefault(g, set()).add(fam)

    for c in candidates:
        fam_counts = [len(gram_fams.get(g, ())) for g in c['_grams']]
        c['formula_flag'] = bool(fam_counts) and max(fam_counts) > FORMULA_FAMILY_MAX

    # ---- assemble shortlist (BB/BH) ---------------------------------------- #
    shortlist = [c for c in candidates if eligible(c)]
    shortlist.sort(key=lambda c: (-GRADE_RANK[c['grade']], -c['literal_score'],
                                  coord_hash(c['pin'], c['paragraph'], c['type'])))

    # ---- --read mode: print windows to terminal only, write nothing -------- #
    if read_mode:
        print('# shortlist windows (terminal only; nothing saved). %d rows' % len(shortlist))
        for c in shortlist:
            surface = surf_cache.get((c['pin'], c['paragraph']), [])
            window = surface[c['win_lo']:c['win_hi'] + 1]
            print('%s p%d w%d-%d [%s/%s %s]  %s' % (
                c['pin'], c['paragraph'], c['span_lo1'], c['span_hi1'],
                c['type'], c['grade'], c['linear_risk'], ' '.join(window)))
        return 0 if controls_ok else 1

    # ---- write outputs ----------------------------------------------------- #
    os.makedirs(out, exist_ok=True)

    cand_cols = ['pin', 'family', 'panel', 'lang', 'paragraph', 'win_start', 'win_end',
                 'type', 'grade', 'linear_risk', 'literal_score', 'metaphor_flag',
                 'formula_flag', 'excluded', 'cats', 'check_manuscript']

    def row_of(c):
        return {
            'pin': c['pin'], 'family': c['family'], 'panel': c['panel'], 'lang': c['lang'],
            'paragraph': c['paragraph'], 'win_start': c['span_lo1'], 'win_end': c['span_hi1'],
            'type': c['type'], 'grade': c['grade'], 'linear_risk': c['linear_risk'],
            'literal_score': c['literal_score'],
            'metaphor_flag': 'yes' if c['metaphor_flag'] else 'no',
            'formula_flag': 'yes' if c.get('formula_flag') else 'no',
            'excluded': 'yes' if c['excluded'] else 'no',
            'cats': ';'.join(c['cats']),
            'check_manuscript': 'yes' if c['linear_risk'] == 'HIGH' else 'no',
        }

    def write_tsv(name, cols, rows):
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter='\t')
            w.writeheader()
            for r in rows:
                w.writerow(r)

    write_tsv('shortlist.tsv', cand_cols, [row_of(c) for c in shortlist])

    all_sorted = sorted(candidates, key=lambda c: (
        c['panel'], -GRADE_RANK[c['grade']], -c['literal_score'],
        coord_hash(c['pin'], c['paragraph'], c['type'])))
    write_tsv('all_candidates.tsv', cand_cols, [row_of(c) for c in all_sorted])

    write_tsv('base_rates.tsv',
              ['panel', 'paragraphs', 'with_write', 'with_color', 'with_shape',
               'with_margin', 'with_candidate'],
              [{'panel': p, 'paragraphs': base[p]['paragraphs'],
                'with_write': base[p]['write'], 'with_color': base[p]['color'],
                'with_shape': base[p]['shape'], 'with_margin': base[p]['margin'],
                'with_candidate': base[p]['candidate']} for p in panels])

    write_tsv('controls.tsv',
              ['label', 'polarity', 'expected_type', 'observed_types',
               'n_candidates', 'pass'], control_rows)

    with open(os.path.join(out, 'glossary.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['category', 'normalized_headword'])
        for name in sorted(CATS):
            for hw in sorted(CATS[name]):
                w.writerow([name, hw])

    # ---- summary ----------------------------------------------------------- #
    def tally(rows, key):
        d = {}
        for c in rows:
            d[c[key]] = d.get(c[key], 0) + 1
        return d

    if not controls_ok:
        outcome = 'self_check_failed'
    elif shortlist:
        outcome = 'candidates_need_reading'
    else:
        outcome = 'no_candidate_under_these_rules'

    results = {
        'study': 'directions about the page (ink colour, margin, facing, interlinear, shape-centre)',
        'outcome': outcome,
        'note': 'Candidates are located leads for human verification against manuscripts. '
                'No claim of design, authorship intent, novelty, or authority is made here.',
        'inputs': {
            'forms_tsv_sha256': sha256(forms_path),
            'records_csv_sha256': sha256(records_path),
            'paragraphs_read': n_paragraphs,
            'records_with_metadata': len(meta),
        },
        'parameters': {
            'window_radius': WINDOW_RADIUS, 'shingle': SHINGLE,
            'formula_family_max': FORMULA_FAMILY_MAX,
            'shortlist_score_min': SHORTLIST_SCORE_MIN,
            'anchor': 'explicit writing verb/participle (noun "book" excluded)',
            'census_panels': ['BB', 'BH'], 'comparison_panel': 'AB',
            'lexicon_sizes': {k: len(v) for k, v in CATS.items()},
        },
        'self_check': {'passed': controls_ok,
                       'n_pass': sum(1 for r in control_rows if r['pass'] == 'yes'),
                       'n_total': len(control_rows)},
        'summary': {
            'candidates_all_panels': len(candidates),
            'shortlist_bb_bh': len(shortlist),
            'shortlist_by_type': tally(shortlist, 'type'),
            'shortlist_by_grade': tally(shortlist, 'grade'),
            'shortlist_formula_flagged': sum(1 for c in shortlist if c.get('formula_flag')),
            'shortlist_check_manuscript': sum(1 for c in shortlist if c['linear_risk'] == 'HIGH'),
        },
        'limits': [
            'Nearness within the window is not grammar; the span is a pointer for a human reader.',
            'The lexicon is a frozen short list; misses go to a separate, labelled version.',
            'Formula and metaphor flags are heuristics.',
            'The script cannot see manuscripts; whether a linear edition omits a sequence must be '
            'decided at the cited span against a facsimile. An empty shortlist is not proof.',
        ],
    }
    with open(os.path.join(out, 'results.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2, sort_keys=True)

    return 0 if controls_ok else 1


if __name__ == '__main__':
    sys.exit(main())
