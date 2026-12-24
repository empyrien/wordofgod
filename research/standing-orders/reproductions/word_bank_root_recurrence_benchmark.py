"""Benchmark root recurrence on synthetic annotated token sequences."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import chain
from random import Random
from typing import Iterator, Optional

BASE_LENGTH = 96
BASE_VOCABULARY = 24
LENGTH_LEVELS = (24, 48, 96, 192)
VOCABULARY_LEVELS = (12, 24, 48, 96)
REFRAIN_LEVELS = (0, 1, 4, 9)
REFRAIN = ("root00", "root01", "root02", "root03")
FIXTURE_SEED = 241
SHUFFLE_SEED = 907
SHUFFLES = 128
WINDOW_SIZE = 8
TARGET_CAPACITY = 3
ROOTS = tuple(f"root{index:02d}" for index in range(max(VOCABULARY_LEVELS)))
REFERENCE = tuple(f"bank-{root}" for root in ROOTS)
REFERENCE_PAIRS = frozenset(zip(REFERENCE, REFERENCE[1:]))


@dataclass(frozen=True)
class Token:
    surface: str
    root: Optional[str]


@dataclass(frozen=True)
class Recurrence:
    recurrences: int
    positions: tuple[int, ...]
    adjacent_steps: int
    eligible_windows: tuple[tuple[str, ...], ...]

    @property
    def steps(self) -> int:
        return max(0, len(self.positions) - 1)

    @property
    def windows(self) -> int:
        return max(0, len(self.positions) - WINDOW_SIZE + 1)


def sliding_windows(surfaces: tuple[str, ...]) -> Iterator[tuple[str, ...]]:
    for start in range(len(surfaces) - WINDOW_SIZE + 1):
        yield surfaces[start : start + WINDOW_SIZE]


def measure(source: tuple[Token, ...], target: tuple[Token, ...]) -> Recurrence:
    queues = defaultdict(deque)
    for position, token in enumerate(target):
        if token.root is not None:
            queues[token.root].append(position)

    seen = set()
    recurrences = 0
    emissions = []
    for token in source:
        root = token.root
        if root is None:
            continue
        if root not in seen:
            seen.add(root)
            continue
        recurrences += 1
        queue = queues.get(root)
        if queue:
            emissions.append(queue.popleft())

    adjacent_steps = sum(
        current == previous + 1
        for previous, current in zip(emissions, emissions[1:])
    )
    source_surfaces = tuple(token.surface for token in source)
    target_surfaces = tuple(token.surface for token in target)
    copies = set(chain(sliding_windows(source_surfaces), sliding_windows(target_surfaces)))
    emitted_surfaces = tuple(target_surfaces[position] for position in emissions)
    eligible = tuple(window for window in sliding_windows(emitted_surfaces) if window not in copies)
    return Recurrence(recurrences, tuple(emissions), adjacent_steps, eligible)


def synthetic_coherence(result: Recurrence) -> Optional[Fraction]:
    """Average the share of reference successor pairs in each eligible window."""
    if not result.eligible_windows:
        return None
    matches = sum(
        pair in REFERENCE_PAIRS
        for window in result.eligible_windows
        for pair in zip(window, window[1:])
    )
    return Fraction(matches, (WINDOW_SIZE - 1) * len(result.eligible_windows))


def tokens(roots: tuple[str, ...], prefix: str) -> tuple[Token, ...]:
    return tuple(Token(f"{prefix}-{root}", root) for root in roots)


def balanced_roots(length: int, vocabulary_size: int) -> tuple[str, ...]:
    """Randomize a multiset in which each root has an equal count."""
    if length % vocabulary_size:
        raise ValueError("Length must be a multiple of vocabulary size")

    roots = list(ROOTS[:vocabulary_size]) * (length // vocabulary_size)
    Random(FIXTURE_SEED).shuffle(roots)
    return tuple(roots)


def refrain_count(roots: tuple[Optional[str], ...]) -> int:
    return sum(
        roots[start : start + len(REFRAIN)] == REFRAIN
        for start in range(len(roots) - len(REFRAIN) + 1)
    )


def refrain_roots(copies: int) -> tuple[str, ...]:
    """Replace spaced filler windows with copies of the same short sequence."""
    roots = list(balanced_roots(BASE_LENGTH, BASE_VOCABULARY))
    for index in range(copies):
        start = 8 * (index + 1)
        roots[start : start + len(REFRAIN)] = REFRAIN
    result = tuple(roots)
    if len(result) != BASE_LENGTH or len(set(result)) != BASE_VOCABULARY:
        raise RuntimeError("Refrain replacement changed length or vocabulary")
    if refrain_count(result) != copies:
        raise RuntimeError("Unexpected number of contiguous refrain copies")
    return result


def fixtures() -> Iterator[tuple[str, int, tuple[str, ...]]]:
    for length in LENGTH_LEVELS:
        yield "length", length, balanced_roots(length, BASE_VOCABULARY)
    for size in VOCABULARY_LEVELS:
        yield "vocabulary", size, balanced_roots(BASE_LENGTH, size)
    for copies in REFRAIN_LEVELS:
        yield "refrain", copies, refrain_roots(copies)


def shuffled_sources(source: tuple[Token, ...]) -> Iterator[tuple[Token, ...]]:
    """Permute assigned roots while keeping source surfaces and gaps fixed."""
    rng = Random(SHUFFLE_SEED)
    roots = [token.root for token in source if token.root is not None]
    counts = Counter(roots)
    for _ in range(SHUFFLES):
        shuffled = roots.copy()
        rng.shuffle(shuffled)
        if Counter(shuffled) != counts or shuffled == roots:
            raise RuntimeError("Expected a changed root order with identical counts")
        shuffled_roots = iter(shuffled)
        yield tuple(
            replace(token, root=next(shuffled_roots)) if token.root is not None else token
            for token in source
        )


def show_fraction(value: Optional[Fraction]) -> str:
    return f"{float(value):.4f}" if value is not None else "NA"


def show_range(values: list[Optional[Fraction]]) -> str:
    defined = [value for value in values if value is not None]
    if not defined:
        return "NA"
    interval = f"{show_fraction(min(defined))}..{show_fraction(max(defined))}"
    return f"{interval},NA" if len(defined) < len(values) else interval


def continuity(result: Recurrence) -> Optional[Fraction]:
    return Fraction(result.adjacent_steps, result.steps) if result.steps else None


def print_shuffle_row(
    label: str, source: tuple[Token, ...], target: tuple[Token, ...], observed: Recurrence
) -> None:
    observed_positions = Counter(observed.positions)
    ordered_continuity = continuity(observed)
    continuity_draws = []
    coherence_draws = []
    eligible_draws = []
    refrain_draws = []
    for shuffled in shuffled_sources(source):
        result = measure(shuffled, target)
        if result.recurrences != observed.recurrences or Counter(result.positions) != observed_positions:
            raise RuntimeError("Shuffling changed recurrence count or emitted target positions")
        continuity_draws.append(continuity(result))
        coherence_draws.append(synthetic_coherence(result))
        eligible_draws.append(len(result.eligible_windows))
        refrain_draws.append(refrain_count(tuple(token.root for token in shuffled)))
    changed = sum(draw != ordered_continuity for draw in continuity_draws)
    eligible_range = f"{min(eligible_draws)}..{max(eligible_draws)}"
    refrain_range = f"{min(refrain_draws)}..{max(refrain_draws)}"
    print(
        f"{label:<17}{show_range(continuity_draws):>17}{changed:11}"
        f"{eligible_range:>13}{show_range(coherence_draws):>21}{refrain_range:>12}"
    )


def reference_cases() -> Iterator[tuple[str, tuple[Token, ...], tuple[Token, ...], Recurrence]]:
    source = (Token("unassigned", None),) + tokens(
        ("root00", "missing", "root00", "missing", "root00", "root00", "root01", "root01"),
        "source",
    )
    target = (
        Token("bank-root01", "root01"),
        Token("unassigned", None),
        Token("bank-root00", "root00"),
        Token("bank-root00", "root00"),
    )
    exhausted = measure(source, target)
    if exhausted != Recurrence(5, (2, 3, 0), 1, ()):
        raise RuntimeError("Missing/exhausted queues failed their reference case")
    print("Missing/exhausted queues    3/5 emissions, 1/2 adjacent, target positions 3 4 1")

    ordered_source = tokens(ROOTS[:8] * 2, "source")
    contiguous_target = tokens(ROOTS[:8], "bank")
    copied_target = measure(ordered_source, contiguous_target)
    gapped_target = contiguous_target[:4] + (Token("gap", None),) + contiguous_target[4:]
    ordered = measure(ordered_source, gapped_target)
    source_echo = tuple(Token(token.surface, None) for token in contiguous_target)
    copied_source = measure(source_echo + ordered_source, gapped_target)

    window = REFERENCE[:8]
    if copied_target != Recurrence(8, tuple(range(8)), 7, ()):
        raise RuntimeError("Target copy failed to exclude a contiguous window")
    if ordered != Recurrence(8, (0, 1, 2, 3, 5, 6, 7, 8), 6, (window,)):
        raise RuntimeError("Non-copy window or its ordered position path differed")
    if copied_source != replace(ordered, eligible_windows=()):
        raise RuntimeError("Source copy failed to exclude a contiguous window")

    print("Contiguous target copy      8/8 emissions, 7/7 adjacent, 0/1 eligible windows")
    print("Gapped target               8/8 emissions, 6/7 adjacent, 1/1 eligible windows")
    print("Contiguous source copy      8/8 emissions, 6/7 adjacent, 0/1 eligible windows")
    print(f"Gapped target coherence proxy {show_fraction(synthetic_coherence(ordered))}")
    yield "contiguous target", ordered_source, contiguous_target, copied_target
    yield "gapped target", ordered_source, gapped_target, ordered


def main() -> None:
    target = tokens(ROOTS * TARGET_CAPACITY, "bank")
    print("Root recurrence on synthetic texts")
    print(f"Fixture seed {FIXTURE_SEED} and target capacity {TARGET_CAPACITY} per root")
    print("Synthetic coherence proxy is the reference successor-pair share across eligible windows")
    print("Coverage is emissions/recurrences and continuity is forward-adjacent steps/all steps")
    print("Coverage and continuity are undefined for 0/0. NA marks an undefined score.")
    print()
    print("fixture          tokens  roots  refrain  emissions   adjacent   eligible  proxy")
    results = []
    for factor, level, roots in fixtures():
        source = tokens(roots, "source")
        observed = measure(source, target)
        label = f"{factor} {level}"
        emissions = f"{len(observed.positions)}/{observed.recurrences}"
        adjacent = f"{observed.adjacent_steps}/{observed.steps}"
        eligible = f"{len(observed.eligible_windows)}/{observed.windows}"
        print(
            f"{label:<17}{len(roots):6}{len(set(roots)):7}{refrain_count(roots):9}"
            f"{emissions:>11}{adjacent:>11}{eligible:>11}"
            f"{show_fraction(synthetic_coherence(observed)):>8}"
        )
        results.append((label, source, target, observed))

    print()
    print("Reference checks")
    results.extend(reference_cases())

    print()
    print(f"Fixed-count source-root shuffles ({SHUFFLES} per fixture, seed {SHUFFLE_SEED})")
    print("All draws preserved coverage and the emitted target-position multiset")
    print("fixture            continuity range    changed     eligible          proxy range     refrain")
    for label, source, pair_target, observed in results:
        print_shuffle_row(label, source, pair_target, observed)


if __name__ == "__main__":
    main()
