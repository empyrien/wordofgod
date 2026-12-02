"""Read paired Questions and Answers from the Persian Reference Library XHTML."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from xml.etree import ElementTree as ET


SOURCE_URL = (
    "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/"
    "kitab-i-aqdas/kitab-i-aqdas.xhtml"
)
SECTION_URL = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8"
SECTION_ANCHOR = "120464821"
PAIR_COUNT = 103
ENTRY_COUNT = 107
XHTML = "{http://www.w3.org/1999/xhtml}"
QUESTION_RUBRICS = {26: "سؤال ", 57: "سؤال ", 98: "و دیگر سؤال "}
ANSWER_RUBRIC = "جواب:"


class QuestionPair(NamedTuple):
    id: int
    question: str
    answer: str
    anchors: tuple[str, str, str]  # Number heading, question, answer.


def _paragraph(paragraph: ET.Element, entry: int, numbered: bool) -> tuple[str, str]:
    parts = [paragraph.text or ""]
    anchors = []
    numbers = []
    for child in paragraph:
        classes = set(child.get("class", "").split())
        if child.tag == XHTML + "a" and "sf" in classes:
            anchors.append(child.get("id", ""))
            if list(child) or (child.text or "").strip():
                raise ValueError(f"Entry {entry}: expected an empty source anchor")
        elif child.tag == XHTML + "a" and {"td", "ff", "gf"} <= classes:
            numbers.append("".join(child.itertext()))
        elif child.tag != XHTML + "sup" and not (
            child.tag == XHTML + "a" and "jc" in classes
        ):
            raise ValueError(f"Entry {entry}: unexpected inline markup {child.tag}")
        parts.append(child.tail or "")
    if len(anchors) != 1 or not re.fullmatch(r"[0-9]+", anchors[0]):
        raise ValueError(f"Entry {entry}: expected one numeric source anchor")
    if numbered:
        if len(numbers) != 1 or not numbers[0].isdecimal() or int(numbers[0]) != entry:
            raise ValueError(f"Entry {entry}: inline number disagrees with heading")
    elif numbers:
        raise ValueError(f"Entry {entry}: unexpected inline number")
    return "".join(parts).strip(), anchors[0]


def _remove_rubric(text: str, rubric: str, entry: int) -> str:
    if not text.startswith(rubric):
        raise ValueError(f"Entry {entry}: expected rubric {rubric!r}")
    body = text[len(rubric):].strip()
    if not body:
        raise ValueError(f"Entry {entry}: empty text after rubric")
    return body


def read_questions(path: str | Path) -> tuple[QuestionPair, ...]:
    """Validate the edition's entry structure and return its 103 explicit pairs."""
    root = ET.parse(path).getroot()
    document_id = root.find(f"./{XHTML}head/{XHTML}meta[@name='document-id']")
    if (
        root.get("lang") != "fa"
        or document_id is None
        or document_id.get("content") != "kitab-i-aqdas"
    ):
        raise ValueError("Expected the Persian Kitáb-i-Aqdas XHTML download")
    sections = [
        container
        for container in root.iter(XHTML + "div")
        if container.find(f"./{XHTML}div/{XHTML}h2/{XHTML}a[@id='{SECTION_ANCHOR}']")
        is not None
    ]
    if (
        len(sections) != 1
        or len(sections[0]) != ENTRY_COUNT + 1
        or sections[0][0].find(f"./{XHTML}h2/{XHTML}a[@id='{SECTION_ANCHOR}']") is None
    ):
        raise ValueError("Expected one Questions and Answers section with 107 entries")

    section = sections[0]
    ids = Counter(element.get("id") for element in root.iter() if element.get("id"))
    pairs = []
    for entry, block in enumerate(list(section)[1:], start=1):
        expected_paragraphs = 3 if entry <= PAIR_COUNT else 2
        if (
            block.tag != XHTML + "div"
            or len(block) != expected_paragraphs
            or any(paragraph.tag != XHTML + "p" for paragraph in block)
        ):
            raise ValueError(f"Entry {entry}: unexpected block structure")
        number, number_anchor = _paragraph(block[0], entry, numbered=False)
        number_match = re.fullmatch(r"(\d+)\s*-", number)
        if not number_match or int(number_match[1]) != entry:
            raise ValueError(f"Entry {entry}: invalid or out-of-order heading")
        text, question_anchor = _paragraph(block[1], entry, numbered=True)
        anchors = (number_anchor, question_anchor)
        if entry <= PAIR_COUNT:
            answer, answer_anchor = _paragraph(block[2], entry, numbered=False)
            anchors = (number_anchor, question_anchor, answer_anchor)
            question = _remove_rubric(
                text, QUESTION_RUBRICS.get(entry, "سؤال:"), entry
            )
            answer = _remove_rubric(answer, ANSWER_RUBRIC, entry)
            pairs.append(QuestionPair(entry, question, answer, anchors))
        elif not text or text.startswith(("سؤال", "و دیگر سؤال", ANSWER_RUBRIC)):
            raise ValueError(f"Entry {entry}: expected an unpaired supplement")
        if any(ids[anchor] != 1 for anchor in anchors):
            raise ValueError(f"Entry {entry}: duplicate source anchor")
    return tuple(pairs)
