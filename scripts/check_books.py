"""Build the collection and check local links and generated chapters."""

import json
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Chapter(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.in_main = False
        self.ids = set()
        self.urls = set()
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if self.in_main and tag in {"a", "img"}:
            url = attrs.get("href" if tag == "a" else "src")
            if url:
                self.urls.add(url)

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False


def check(source, out):
    book = ROOT / source["output"]
    hott = source["id"] == "homotopy-type-theory"
    meta = source["id"] == "metaprogramming"
    src = book / ("md" if meta else "src")
    summary = (src / "SUMMARY.md").read_text(encoding="utf-8")
    chapters = [src / name for name in re.findall(r"\]\(([^)]+\.md)\)", summary)]
    if not chapters:
        raise ValueError(f"Empty summary in {book}")
    mdbook = "mdbook"
    if meta:
        # Upstream tracks the summary but generates the chapters from Lean.
        if any(not chapter.is_file() for chapter in chapters):
            subprocess.run(["lake", "run", "mdbuild"], cwd=book, check=True)
        local = ROOT / ".tools/mdbook-0.4.48/bin/mdbook"
        if local.is_file():
            mdbook = str(local)
        elif "v0.4." not in subprocess.check_output([mdbook, "--version"], text=True):
            raise RuntimeError("Install mdBook 0.4.48 for the upstream theme as described in README.md")
    elif hott:
        # Compare the independent book checkout against its LaTeX source.
        manuscript = (ROOT / source["converter"]).parent
        subprocess.run([sys.executable, "-m", "converter", "--output", str(book), "--check"],
                       cwd=manuscript, check=True)
    else:
        expected = set(chapters) | {src / "SUMMARY.md"}
        actual = set(src.rglob("*.md"))
        if len(expected) != len(chapters) + 1:
            raise ValueError(f"Duplicate chapter in {book}")
        parents = []
        for indent, name in re.findall(r"(?m)^( *)- \[.*\]\(([^)]+\.md)\)", summary):
            page = src / name
            level = len(indent) // 2
            if level >= source.get("depth", 2):
                raise ValueError(f"Page exceeds configured split depth in {book}: {name}")
            if len(indent) % 2 or level > len(parents) or ".." in Path(name).parts:
                raise ValueError(f"Invalid summary entry in {book}: {name}")
            folder = parents[level - 1].parent if level else src
            if level and parents[level - 1].name != "index.md":
                raise ValueError(f"Expected index.md for parent of {name}")
            if (page.parent.parent if page.name == "index.md" else page.parent) != folder:
                raise ValueError(f"Page path disagrees with summary depth in {book}: {name}")
            parents[level:] = [page]
        if actual != expected:
            raise ValueError(f"Files and summary disagree in {book}: {actual ^ expected}")
        for chapter in chapters:
            if re.search(r"(?m)^\s*{{#include ", chapter.read_text(encoding="utf-8")):
                raise ValueError(f"Unexpected include in {chapter}")
    # mdBook may create missing source files, so check first.
    for chapter in chapters:
        if not chapter.is_file():
            raise FileNotFoundError(chapter)
    subprocess.run([mdbook, "build", str(book), "--dest-dir", str(out)], check=True)
    if hott:
        for chapter in chapters:
            path = out / chapter.relative_to(src)
            if path.name == "README.md":
                path = path.with_name("index.md")
            if not path.is_file():
                raise FileNotFoundError(path)
        return len(chapters)
    pages = {}
    for chapter in chapters:
        path = out / chapter.relative_to(src).with_suffix(".html")
        pages[path] = Chapter(path)
    for path, page in pages.items():
        for url in page.urls:
            parts = urlsplit(url)
            if parts.netloc or parts.scheme:
                continue
            target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            if not target.is_file() or (
                parts.fragment and target in pages and unquote(parts.fragment) not in pages[target].ids
            ):
                raise ValueError(f"Broken link in {book.name}/{path.relative_to(out)} → {url}")
    return len(pages)


def main():
    sources = json.loads((ROOT / "upstream.json").read_text(encoding="utf-8"))["sources"]
    total = 0
    for source in sources:
        if source["converter"] and not (ROOT / source["converter"]).is_dir():
            raise FileNotFoundError(source["converter"])
        with tempfile.TemporaryDirectory(prefix="mdbook-check-") as tmp:
            total += check(source, Path(tmp).resolve())
    print(f"Checked {len(sources)} books and {total} pages.")


if __name__ == "__main__":
    main()
