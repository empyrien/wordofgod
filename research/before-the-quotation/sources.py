"""Read the five citing panels and both pinned scripture texts."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / name) for name in ("land-and-lord", "third-word")]
from passages import raw_rows  # noqa: E402
from turns import SUFFIXES as SUFFIXES, c  # noqa: E402


PANELS = ("BB", "BH", "AB", "SA", "SK")
QURAN_SHA = "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
BIBLE_SHA = "0087206217730faf6f835e022eaf4186ae2234a4c071dfe50af238a4c14f7c6d"
EXCLUDED_WORKS = {"BH00243", "BH00033", "BH00505", "BH01217"}


class Verse(NamedTuple):
    book: str
    chapter: int
    number: int
    words: tuple[str, ...]

    @property
    def label(self):
        return f"{self.book} {self.chapter}:{self.number}"


def tokens(text):
    normalized = c.inv.normalize(text.replace("ۥ", "").replace("ۦ", ""))
    words = []
    pending = ""
    for word in normalized.split():
        if word in {"و", "ف"}:
            pending += word
        else:
            words.append(sys.intern(pending + word))
            pending = ""
    if pending:
        words.append(sys.intern(pending))
    return tuple(words)


def bible(path):
    if sha256(path.read_bytes()).hexdigest() != BIBLE_SHA:
        raise ValueError("The Bible archive differs from the pinned Van Dyck USFM")
    verses = []
    chapters = set()
    books = set()
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".usfm"):
                continue
            book = None
            chapter = None
            for line in archive.read(name).decode("utf-8-sig").splitlines():
                if line.startswith("\\id "):
                    book = line.split()[1]
                    books.add(book)
                elif line.startswith("\\c "):
                    chapter = int(line.split()[1])
                    chapters.add((book, chapter))
                elif line.startswith("\\v "):
                    _, number, text = line.split(maxsplit=2)
                    if not book or not chapter or "\\" in text:
                        raise ValueError((name, chapter, number))
                    verses.append(Verse(book, chapter, int(number), tokens(text)))
                elif line.strip() and not line.startswith("\\"):
                    raise ValueError(f"Unexpected unmarked material in {name}")
    if (len(books), len(chapters), len(verses)) != (66, 1189, 31104):
        raise ValueError("Unexpected Van Dyck book, chapter or verse count")
    return verses


def quran(path):
    blob = path.read_bytes()
    if sha256(blob).hexdigest() != QURAN_SHA:
        raise ValueError("The Qur’an differs from the pinned JSON")
    verses = [
        Verse("Q", chapter["id"], verse["id"], tokens(verse["text"]))
        for chapter in json.loads(blob)
        for verse in chapter["verses"]
    ]
    assert len(verses) == 6236
    return verses


def works(collection, school):
    for pin, paragraphs in raw_rows(collection, school):
        assert pin[:2] in PANELS
        yield pin, [(paragraph, tokens(text)) for paragraph, text in paragraphs]


def excluded(pin, verse):
    if pin in EXCLUDED_WORKS:
        return "known_work"
    if verse.book == "ISA" and verse.chapter in {46, 52}:
        return "known_chapter"
    return ""
