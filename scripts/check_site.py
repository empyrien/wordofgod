"""Check the deployed URL structure and contribution links without network access."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote, parse_qs
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "public" / "wordofgod"
ORIGIN = "https://www.empyrien.com/wordofgod/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        rel = path.relative_to(SITE).as_posix()
        self.base = urljoin(ORIGIN, rel[:-10] if rel.endswith("index.html") else rel)
        self.ids = set()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "base":
            self.base = urljoin(self.base, attrs["href"])
        elif tag in ("a", "link") and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag in ("img", "script") and attrs.get("src"):
            self.links.append(attrs["src"])


def check():
    pages = {path: Page(path) for path in SITE.rglob("*.html")}
    # The custom domain canonicalizes HTML URLs to directories with trailing
    # slashes. GitHub Pages must also be able to serve that exact directory.
    assert all(path.name == "index.html" for path in pages), "Use directory indexes for HTML pages"
    forms = set()
    for path, page in pages.items():
        for ref in page.links:
            url = urlsplit(urljoin(page.base, ref))
            if url.hostname == "github.com" and url.path == "/empyrien/wordofgod/issues/new":
                form = parse_qs(url.query).get("template", [""])[0]
                assert (ROOT / ".github/ISSUE_TEMPLATE" / form).is_file(), (path, ref)
                forms.add(form)
            if url.hostname not in ("empyrien.com", "www.empyrien.com"):
                continue
            if not url.path.startswith("/wordofgod/"):
                continue
            assert not url.path.endswith(".html"), f"{path}: use the canonical directory URL for {ref}"
            target = SITE / unquote(url.path.removeprefix("/wordofgod/"))
            if target.is_dir():
                target = target / "index.html"
            assert target.is_file(), f"{path}: missing {ref}"
            if url.fragment and target in pages:
                assert unquote(url.fragment) in pages[target].ids, f"{path}: missing anchor {ref}"
    assert forms == {"reading.yml", "hypothesis.yml", "replication.yml", "correction.yml"}
    for name in ("index.html", "report/index.html", "contribute/index.html"):
        assert SITE / name in pages
    index = json.loads((SITE / "records/index.json").read_text())
    assert index, "Empty research index"
    with zipfile.ZipFile(SITE / "research.zip") as archive:
        assert archive.testzip() is None
    print(f"Verified local links in {len(pages)} pages, {len(forms)} issue forms and the research download.")


if __name__ == "__main__":
    check()
