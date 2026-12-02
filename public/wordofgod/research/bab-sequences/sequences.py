"""Find ordered fingerprints of non-Joseph Qur’ánic verses in INBA 3."""

import argparse
import hashlib
import json
import random
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


HEADING = re.compile(r"^[^\S\n]*[\[(]?[^\S\n]*سورة\s+[^\n]+", re.MULTILINE)
TOC = re.compile(r"(?:^|\x07)(\d+)\x07\s*سورة[^\x07]*\x07(\d+)")
FOLD = str.maketrans("ٱأإآىکیؤئ", "اااايكيوي")
DISCOVERY = ((1, 51), (54, 79), (96, 111))
CONTROL = ((52, 53), (80, 95))
ITERATIONS = 9999


def words(raw):
    cleaned = "".join(
        c for c in unicodedata.normalize("NFC", raw).translate(FOLD)
        if not unicodedata.category(c).startswith("M") and c != "ـ"
    )
    cleaned = re.sub(r"(?<![ء-ي])([وف])\s+(?=[ء-ي])", r"\1", cleaned)
    tokens = re.findall(r"[ء-ي]+", cleaned)
    # Medial alif can be a full letter in INBA and a superscript in Qur’ánic spelling.
    return [token[0] + token[1:-1].replace("ا", "") + token[-1]
            if len(token) > 2 else token for token in tokens]


def fingerprints(tokens):
    for i in range(len(tokens) - 3):
        piece = tuple(tokens[i:i + 4])
        if sum(map(len, piece)) >= 13:
            yield piece


def quran(path):
    data = json.loads(path.read_text())
    verses = {}
    sources = defaultdict(set)
    for surah in data:
        for verse in surah["verses"]:
            key = (surah["id"], verse["id"])
            verses[key] = verse["text"]
            for piece in fingerprints(words(verse["text"])):
                sources[piece].add(key)
    assert len(verses) == 6236
    index = {piece: min(refs) for piece, refs in sources.items()
             if len(refs) == 1 and min(refs)[0] != 12}
    return verses, index


def qa(path):
    manuscript = path.read_text()
    chapters = list(HEADING.finditer(manuscript))
    pages = {int(x): int(y) for x, y in TOC.findall(manuscript[:chapters[0].start()])}
    assert len(chapters) == len(pages) == 111
    extracted = {}
    diagnostics = {}
    basmala = words("بسم الله الرحمن الرحيم")
    for number, chapter in enumerate(chapters, 1):
        end = chapters[number].start() if number < len(chapters) else len(manuscript)
        raw = manuscript[chapter.end():end].split("___")[0]
        raw = re.sub(r"(?m)^[ \t]*ص[ \t]*\d+[ \t]*", " ", raw)
        segments = [(i, section.strip()) for i, section in enumerate(raw.split("*"), 1) if words(section)]
        # QA 71 puts the basmala on the same line as its title.
        if words(chapter.group())[-4:] != basmala:
            invocation, *segments = segments
            if words(invocation[1])[:4] != basmala:
                raise ValueError(f"Unexpected invocation in QA {number}: {invocation[1]}")
        # QA 2 puts the first verse’s disconnected letters in the basmala segment.
        # QA 81 separates its two Joseph verses with an asterisk.
        epigraph_count = {1: 0, 81: 2}.get(number, 1)
        extracted[number] = segments[epigraph_count:]
        diagnostics[number] = {"manuscript_page_at_chapter_start": pages[number],
                               "removed_epigraphs": [i for i, _ in segments[:epigraph_count]],
                               "segment_count": len(extracted[number])}
    return extracted, diagnostics


def anchors(chapters, index):
    found = {}
    for chapter, segments in chapters.items():
        found[chapter] = {}
        for position, raw in segments:
            candidates = defaultdict(set)
            for piece in fingerprints(words(raw)):
                if piece in index:
                    candidates[index[piece]].add(" ".join(piece))
            if candidates:
                found[chapter][position] = {ref: sorted(pieces) for ref, pieces in candidates.items()}
    return found


def cross_path(chapters, order, ordinal):
    best = ()
    for part in order:
        previous = {}
        for chapter in part:
            current = {}
            for source in chapters[chapter]:
                compatible = (path for earlier, path in previous.items()
                              if 0 < ordinal[source] - ordinal[earlier] <= 60)
                prefix = max(compatible, key=len, default=())
                current[source] = (*prefix, (chapter, source))
                if len(current[source]) > len(best):
                    best = current[source]
            previous = current
    return best


def within_path(positions, order):
    best = ()
    for chapter, segments in order.items():
        cache = {}
        for segment in segments:
            current = {}
            for source in positions[chapter][segment]:
                surah, verse = source
                prefix = max((cache.get((surah, earlier), ()) for earlier in range(verse - 8, verse)), key=len)
                path = (*prefix, (chapter, segment, source))
                current[source] = path
                if len(path) > len(best):
                    best = path
            for source, path in current.items():
                if len(path) > len(cache.get(source, ())):
                    cache[source] = path
    return best


def orders(intervals):
    return [list(range(start, end + 1)) for start, end in intervals]


def summarize(observed, trial_scores):
    count = sum(score >= len(observed) for score in trial_scores)
    return {"path": observed, "score": len(observed), "permutations": ITERATIONS,
            "exceeded_or_tied": count, "p": (count + 1) / (ITERATIONS + 1),
            "null_mean": sum(trial_scores) / len(trial_scores), "null_max": max(trial_scores)}


def analyze(positions, ordinal, intervals, permute, block_size=None):
    ordered_chapters = orders(intervals)
    ordered_segments = {chapter: list(positions[chapter]) for group in ordered_chapters for chapter in group}
    sources = {chapter: sorted({ref for matches in groups.values() for ref in matches})
               for chapter, groups in positions.items()}
    crossed = cross_path(sources, ordered_chapters, ordinal)
    within = within_path(positions, ordered_segments)
    if not permute:
        return {"cross": crossed, "within": within}
    rng = random.Random(8362194)
    crossed_trials = []
    within_trials = []
    for _ in range(ITERATIONS):
        chapter_orders = []
        for part in ordered_chapters:
            size = block_size or len(part)
            blocks = (part[i:i + size] for i in range(0, len(part), size))
            chapter_orders.append([chapter for block in blocks for chapter in rng.sample(block, len(block))])
        segment_orders = {chapter: rng.sample(part, len(part)) for chapter, part in ordered_segments.items()}
        crossed_trials.append(len(cross_path(sources, chapter_orders, ordinal)))
        within_trials.append(len(within_path(positions, segment_orders)))
    results = {"cross": summarize(crossed, crossed_trials), "within": summarize(within, within_trials)}
    first, second = sorted(results.values(), key=lambda result: result["p"])
    first["holm_p"] = min(1, 2 * first["p"])
    second["holm_p"] = max(first["holm_p"], second["p"])
    return results


def remove_common_sources(positions, maximum_chapters):
    counts = Counter(ref for found in positions.values()
                     for ref in {ref for matches in found.values() for ref in matches})
    repeated = {ref for ref, count in counts.items() if count > maximum_chapters}
    retained = {chapter: {segment: {ref: pieces for ref, pieces in matches.items() if ref not in repeated}
                          for segment, matches in found.items()} for chapter, found in positions.items()}
    return {chapter: {segment: matches for segment, matches in found.items() if matches}
            for chapter, found in retained.items()}, sorted(repeated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inba", type=Path)
    parser.add_argument("quran", type=Path)
    parser.add_argument("--details", type=Path)
    parser.add_argument("--sensitivity", action="store_true")
    args = parser.parse_args()
    verses, index = quran(args.quran)
    chapters, diagnostics = qa(args.inba)
    positions = anchors(chapters, index)
    ordinal = {ref: index for index, ref in enumerate(verses)}
    outcomes = {"discovery": analyze(positions, ordinal, DISCOVERY, permute=True),
                "controls": [analyze(positions, ordinal, (part,), permute=False) for part in CONTROL],
                "input_sha256": {"inba_export": hashlib.sha256(args.inba.read_bytes()).hexdigest(),
                                 "quran_json": hashlib.sha256(args.quran.read_bytes()).hexdigest()},
                "chapters": diagnostics}
    if args.sensitivity:
        filtered, repeated = remove_common_sources(positions, maximum_chapters=11)
        outcomes["sensitivity"] = {
            "removed_common_sources": repeated,
            "remaining": analyze(filtered, ordinal, DISCOVERY, permute=True),
            "six_chapter_block_shuffle": analyze(positions, ordinal, DISCOVERY, permute=True, block_size=6)["cross"],
            "excluding_lawson_chapters_49_50": analyze(
                positions, ordinal, ((1, 48), (51, 51), (54, 79), (96, 111)), permute=True,
            ),
        }
    if args.details:
        outcomes["evidence"] = [
            {"chapter": chapter, "segment": segment, "quran_ref": ref, "fingerprints": pieces}
            for chapter, found in positions.items()
            for segment, sources in found.items()
            for ref, pieces in sources.items()
        ]
        args.details.write_text(json.dumps(outcomes, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: v for k, v in outcomes.items() if k not in ("chapters", "evidence")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
