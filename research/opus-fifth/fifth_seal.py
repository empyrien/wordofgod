"""Sealed stages.

A stage writes into a hidden folder and is renamed when it is complete, so there is never half an output.
Its seal lists every file with its SHA-256 and names the seal before it. Every stage first checks the whole
chain, so none can be skipped, repeated or changed afterwards. What a stage has to say is printed only after
its seal is written, so no result can be seen and then thrown away.

If a stage fails, failed/NAME-1.txt gives the reason without any folder names of this computer, and
failed/NAME-1/ keeps what had been written, with everything it was going to say. Every seal, failure and reply
is a line in log.txt, and every seal holds the SHA-256 of the log before it.

The seals cannot show that somebody made another run in another folder. Publish the digest that `freeze` prints
before `census` is started, and report every run folder.

Folders inside a stage:
  index    numbers, catalogue numbers and places, no running text. These can be published.
  held     results of a stage that must not be looked at before a later one has run.
  local    text from the collection. Not for publication.
  prompts  what a reader sees, one file for each session.
  key      what the codes in the prompts stand for. Never to be given to a reader.
"""
from contextlib import contextmanager
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import sys
import time
import traceback

from fifth_texts import HERE, RESEARCH, Stop

ORDER = ("debug", "freeze", "census", "places", "plant", "lines", "score", "sets", "lookup", "third",
         "sources", "items", "compare", "stories", "evaluate", "report")
FOLDERS = ("index", "held", "local", "prompts", "key")
OUTSIDE_FILES = ("all-records/inclusion.py", "partial-inventory/inventory.py", "partial-inventory/snapshot.json",
                 "partial-inventory/coverage.csv", "blind/predict.py", "text-families/components.csv",
                 "order-clues/commentary.py", "order-clues/stage.py")


def file_digest(path):
    h = sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def program():
    """SHA-256 of everything that decides the result: the plan, the notes, the programs and the loaders."""
    own = {"opus-fifth/" + p.name: file_digest(p) for p in sorted(HERE.glob("*.py"))}
    for name in ("plan.md", "methods.md"):
        if not (HERE / name).is_file():
            raise Stop("{} is missing.".format(name))
        own["opus-fifth/" + name] = file_digest(HERE / name)
    own.update((name, file_digest(RESEARCH / name)) for name in OUTSIDE_FILES)
    return own


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def without_paths(words):
    """A message without the folder names of this computer, so that it can be published."""
    return re.sub(r"(?<![\w.])/[^\s'\"]*", "<path>", str(words))


def peak_memory():
    """Highest memory of this process in megabytes, or None where the system does not tell."""
    try:
        import resource
    except ImportError:
        return None
    used = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return used // (1 << 20 if sys.platform == "darwin" else 1 << 10)


class Stage:
    def __init__(self, folder):
        self.folder = folder

    def raw(self, name, content):
        path = self.folder / name
        if path.parts[len(self.folder.parts)] not in FOLDERS:
            raise ValueError("not a folder of a stage: " + name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(content)
        return sha256(content).hexdigest()

    def text(self, name, content):
        return self.raw(name, content.encode("utf-8"))

    def json(self, name, data):
        return self.text(name, dump(data))

    def csv(self, name, header, rows):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
        return self.text(name, out.getvalue())


class Run:
    def __init__(self, folder, quiet=False):
        self.folder, self.quiet, self.waiting = Path(folder), quiet, None

    def say(self, *words):
        """Print, or inside a stage wait until it is sealed."""
        text = " ".join(str(w) for w in words)
        if self.waiting is not None:
            self.waiting.append(text)
        elif not self.quiet:
            print(text, flush=True)

    def path(self, name):
        return self.folder / "{:02d}-{}".format(ORDER.index(name) + 1, name)

    def sealed(self, name):
        return (self.path(name) / "seal.json").is_file()

    def verify(self, name):
        """Check one sealed stage file by file and return (its seal, the SHA-256 of the seal)."""
        folder = self.path(name)
        if not self.sealed(name):
            raise Stop("Stage '{}' has not been sealed. The stages run in this order: {}.".format(
                name, ", ".join(ORDER)))
        seal = json.loads((folder / "seal.json").read_text(encoding="utf-8"))
        there = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - {"seal.json"}
        listed = set(seal["files"])
        if there != listed:
            raise Stop("Stage '{}' has files added or missing: {}".format(name, " ".join(sorted(there ^ listed))))
        for path, digest in sorted(seal["files"].items()):
            if file_digest(folder / path) != digest:
                raise Stop("Stage '{}': {} was changed after it was sealed.".format(name, path))
        log = self._log_bytes()[:seal["log"]["bytes"]]
        if len(log) != seal["log"]["bytes"] or sha256(log).hexdigest() != seal["log"]["sha256"]:
            raise Stop("log.txt was changed after stage '{}' was sealed.".format(name))
        return seal, file_digest(folder / "seal.json")

    def chain(self, name):
        """Check every stage before this one. Returns the SHA-256 of the last seal, or None for the first."""
        last = None
        for earlier in ORDER[:ORDER.index(name)]:
            seal, digest = self.verify(earlier)
            if seal["after"] != last:
                raise Stop("Stage '{}' does not follow the seal that stands before it.".format(earlier))
            last = digest
        return last

    def load(self, stage, name):
        return json.loads((self.path(stage) / name).read_text(encoding="utf-8"))

    def same_texts(self, source):
        if self.load("debug", "index/source.json") != source.identity:
            raise Stop("These are not the texts that the run began with.")

    def _same_program(self, name):
        frozen = self.load("freeze" if name != "freeze" else "debug", "index/program.json")
        now = program()
        if frozen != now:
            changed = sorted(k for k in set(frozen) | set(now) if frozen.get(k) != now.get(k))
            raise Stop("These files are not the ones that were {}: {}".format(
                "debugged" if name == "freeze" else "frozen", " ".join(changed)))

    @contextmanager
    def stage(self, name, source=None):
        """Open a stage. `source` must be the texts that were frozen, or None if the stage reads no texts."""
        start, temporary, made = time.time(), self.folder / (".part-" + name), False
        self.waiting = []
        try:
            if name == "debug" and self.sealed("debug") and not self.sealed("freeze"):
                self._put_aside()
            if self.path(name).exists():
                raise Stop("Stage '{}' is already sealed. It runs once. A replay needs a new folder.".format(name))
            after = self.chain(name)
            if name != "debug":
                self._same_program(name)
                if source is not None:
                    self.same_texts(source)
            self.folder.mkdir(parents=True, exist_ok=True)
            try:
                temporary.mkdir()
            except FileExistsError:
                raise Stop("{} is left from a run that did not end. Move it to failed/ and start again.".format(temporary.name))
            made = True
            stage = Stage(temporary)
            if name == "debug" and RESEARCH.parent in self.folder.resolve().parents:
                self.say("Note: this run lies inside the repository. Only the index folders may be committed.")
            if name == "debug":
                stage.json("index/program.json", program())
                stage.json("index/source.json", source.identity)
            yield stage
            files = {p.relative_to(temporary).as_posix(): file_digest(p)
                     for p in sorted(temporary.rglob("*")) if p.is_file()}
            log = self._log_bytes()
            (temporary / "seal.json").write_text(
                dump({"stage": name, "after": after, "files": files,
                      "log": {"bytes": len(log), "sha256": sha256(log).hexdigest()}}), encoding="utf-8")
            os.rename(temporary, self.path(name))
        except BaseException as error:
            words, self.waiting = self.waiting, None
            self._fail(name, error, start, temporary if made else None, words)
            raise
        words, self.waiting = self.waiting, None
        self.log("{} sealed {}".format(name, file_digest(self.path(name) / "seal.json")), start)
        for text in words:
            self.say(text)

    def _put_aside(self):
        n = 1
        while (self.folder / "01-debug.old-{}".format(n)).exists():
            n += 1
        os.rename(self.path("debug"), self.folder / "01-debug.old-{}".format(n))

    def _log_bytes(self):
        path = self.folder / "log.txt"
        return path.read_bytes() if path.is_file() else b""

    def log(self, words, start=None):
        with (self.folder / "log.txt").open("a", encoding="utf-8") as f:
            f.write("{} {}{}\n".format(
                time.strftime("%Y-%m-%d %H:%M:%S"), words, "" if start is None else " | Python {} | {:.0f} s | {} MB".format(
                    sys.version.split()[0], time.time() - start, peak_memory())))

    def _fail(self, name, error, start, partial, words):
        """Keep what there was. The .txt file names no folder of this computer and can be published."""
        if not self.folder.exists():
            return
        folder = self.folder / "failed"
        folder.mkdir(exist_ok=True)
        n = 1
        while (folder / "{}-{}.txt".format(name, n)).exists():
            n += 1
        where = ["  {} line {} in {}".format(Path(f.filename).name, f.lineno, f.name)
                 for f in traceback.extract_tb(error.__traceback__)]
        (folder / "{}-{}.txt".format(name, n)).write_text(
            "{}: {}\n{}\n".format(type(error).__name__, without_paths(error), "\n".join(where)), encoding="utf-8")
        if partial is not None and partial.exists():
            if words:
                (partial / "not_shown.txt").write_text("\n".join(words) + "\n", encoding="utf-8")
            os.rename(partial, folder / "{}-{}".format(name, n))
        self.log("{} failed, see failed/{}-{}.txt".format(name, name, n), start)

    # Replies are kept as they came, before anything is checked

    def keep_reply(self, stage, session, data):
        """Store a reply once. The same bytes again are no new attempt."""
        folder = self.folder / "replies" / stage
        folder.mkdir(parents=True, exist_ok=True)
        held = self.replies(stage, session)
        if all(data != old for _, old in held):
            n = len(held) + 1
            (folder / "{}.{}.json".format(session, n)).write_bytes(data)
            self.log("reply {} attempt {} for '{}' {}".format(session, n, stage, sha256(data).hexdigest()))

    def replies(self, stage, session):
        """[(number, bytes)] of the attempts of one session, in the order they came."""
        out, folder = [], self.folder / "replies" / stage
        while (folder / "{}.{}.json".format(session, len(out) + 1)).is_file():
            out.append((len(out) + 1, (folder / "{}.{}.json".format(session, len(out) + 1)).read_bytes()))
        return out
