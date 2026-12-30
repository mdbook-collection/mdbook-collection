"""Prepare the independent mdBook edition from upstream's mdgen output."""
import argparse
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source/lean4-metaprogramming-book-source"
BOOK = ROOT / "books/metaprogramming-in-lean4"
sys.path.insert(0, str(ROOT / "converters/sphinx2mdbook/python"))
from sphinx2mdbook.pages import _lines, split, write_pages

# The upstream Overview uses centered GitHub attachments without alt text.
FIGURES = {
    "78867009-2624-46a3-a1f4-f488fd25d494": ("compilation", "Stages of the Lean compiler"),
    "9b83f06c-49c4-4d93-9d42-72e0499ae6c8": ("commands", "Lean commands and their syntax sugars"),
    "adc1284f-3c0a-441d-91b8-7d87b6035688": ("help", "Syntax, macro and elaborator for #help"),
    "b403e650-dab4-4843-be8c-8fb812695a3a": ("conversions", "Conversions between Syntax, Expr and executable code"),
}


def markdown(path, title):
    if not path.is_file():
        raise FileNotFoundError(f"Missing {path}. Run 'lake run mdbuild' in {SOURCE} first.")
    solutions = path.parent.name == "solutions"
    lines = [f"# {title}: Solutions", ""] if solutions else []
    for line, code in _lines(path.read_text(encoding="utf-8").splitlines()):
        if code:
            lines.append(line)
            continue
        if solutions:
            # mdgen puts imports before the title and omits the Tactics title.
            if line == "# Solutions" or (line.startswith("## ") and line.endswith(": Solutions")):
                continue
            line = re.sub(r"^### (\d+\.)", r"## \1", line)
        line = re.sub(r"^(#+) +", r"\1 ", line.rstrip())
        if line in ('<p align="center">', '</p>'):
            continue
        image = re.fullmatch(r'<img [^>]*src="https://github.com/[^"]+/assets/\d+/([\w-]+)"\s*/>', line)
        if image:
            name, alt = FIGURES[image[1]]
            if not (BOOK / "src/figures" / f"{name}.png").is_file():
                raise FileNotFoundError(f"Missing local figure: {name}.png")
            line = f"![{alt}](figures/{name}.png)"
        lines.append(line)
    return "\n".join(lines).strip("\n") + "\n"


def export(output):
    meta = tomllib.loads((SOURCE / "book.toml").read_text(encoding="utf-8"))["book"]
    authors = [a.strip() for group in meta["authors"] for a in group.split(",")]
    title = meta["title"]
    intro = f"# {title}\n\n" + ", ".join(authors) + "\n"
    pages = split("index.md", title, intro, 1)
    parts = {}
    part = None
    for line in (SOURCE / "md/SUMMARY.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("# ") and line != "# Summary":
            part = line[2:]
        elif match := re.fullmatch(r"- \[(.+)\]\(\./((main|extra|solutions)/\d+_(.+)\.md)\)", line):
            label, relative, group, name = match.groups()
            prefix = "" if group == "main" else group + "-"
            document = prefix + name.replace("_", "-") + ".md"
            if part:
                parts[document] = part
                part = None
            body = markdown(SOURCE / "md" / relative, label)
            # Each solution set shares its imports across numbered answers.
            chapter = split(document, label, body, 1 if group == "solutions" else 2)
            for page in chapter:
                # mdgen links to implicit mdBook heading IDs in other sections.
                for heading, code in _lines(page.lines):
                    if not code and (h := re.fullmatch(r"#+ (.+)", heading)):
                        page.anchors.append(re.sub(r"[^\w -]", "", h[1].lower()).replace(" ", "-"))
            pages.extend(chapter)
        elif line.strip() and not line.startswith(("<!--", "# Summary")):
            raise ValueError(f"Unexpected upstream navigation entry: {line}")

    src = output / "src"
    extra = {p.relative_to(src).as_posix() for p in src.rglob("*.md")} - {
        "SUMMARY.md", *(p.path for p in pages)
    }
    if extra:
        raise ValueError(f"Use a fresh destination. Unrelated pages found: {sorted(extra)}")
    write_pages(src, pages, parts)
    settings = {"title": title, "authors": authors, "language": meta["language"], "src": "src"}
    config = ["[book]", *(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in settings.items()),
              "", "[build]", "create-missing = false", ""]
    (output / "book.toml").write_text("\n".join(config), encoding="utf-8")
    shutil.copyfile(SOURCE / "LICENSE", output / "LICENSE")
    # The checked-in PNGs are the original attachments. Reuse them offline.
    if output.resolve() != BOOK.resolve():
        shutil.copytree(BOOK / "src/figures", src / "figures", dirs_exist_ok=True)
    print(f"Exported {len(pages)} pages to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, default=BOOK)
    export(parser.parse_args().output)
