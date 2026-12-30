# mdBook collection

The collection contains nine books and three converters. Eight books follow
the section layout below. Homotopy Type Theory keeps its own Markdown layout.

## Markdown layout

Keep `book.toml`, `src/SUMMARY.md`, the Markdown pages, referenced assets
and attribution in each book repository. Generate HTML in a temporary
directory for checks. Keep source manuscripts and build output outside
the converted books.

| Source level | Default output with `--depth 2` |
| --- | --- |
| Part, when present | A group heading in `SUMMARY.md`. It adds no page or directory level. |
| Chapter | `chapter/index.md` holds the introduction. A chapter with no sections stays in `chapter.md`. |
| Section | `chapter/section.md` starts with its own `#` heading. |
| Subsection | A `##` heading in the section file. |
| Subsubsection | A `###` heading in the section file. |

Use two spaces per nesting level in `SUMMARY.md`. The book title page
is unnumbered. A parent without an introduction links to its children.
For example, [Functional Programming in Lean](books/functional-programming-in-lean/src/SUMMARY.md)
contains these entries.

```markdown
[Functional Programming in Lean](index.md)

- [Getting to Know Lean](getting-to-know/index.md)
  - [Evaluating Expressions](getting-to-know/evaluating.md)
  - [Types](getting-to-know/getting-to-know-types.md)
  - [Functions and Definitions](getting-to-know/functions-and-definitions.md)
```

All three converters accept `--depth`. Use `1` for a file per chapter,
`2` for a file per section (the default), or `3` for a file per subsection.
At depth 3, a section with children becomes `chapter/section/index.md`.
The [Lean Language Reference](books/lean-reference-manual/src/SUMMARY.md)
uses depth 3. Pass the `depth` value from [upstream.json](upstream.json)
when regenerating it. Generate into a fresh directory when changing depth
so obsolete paths cannot remain in the book.

Keep heading IDs stable and make links and image paths relative to the
page containing them. Retain fenced examples verbatim. A line starting
with `#` inside a code block does not start a new page.

## Check and preview

Install mdBook 0.5 and Python 3.9 or newer. Run from the collection root.

```sh
git submodule sync --recursive
git submodule update --init --recursive
python3 scripts/check_books.py
```

The checker verifies the paths and nesting in the summary, builds every book
in a temporary directory and verifies local links, anchors and images in
the eight HTML books. It checks the HoTT Markdown output against its
manuscript. Temporary output is removed after each check. Preview an
individual book with a separate output directory.

```sh
mdbook serve books/theorem-proving-in-lean4-zh --dest-dir "$(mktemp -d)"
```

### Metaprogramming in Lean 4

The [Markdown edition](books/metaprogramming-in-lean4) builds directly with
mdBook 0.5. Its chapters, solutions and four diagrams are checked in.
Lean and Lake are only needed to regenerate Markdown from the [upstream
sources](source/lean4-metaprogramming-book-source).

To refresh the book, use elan and Python 3.11 or newer from the collection
root. The first command runs the upstream `mdgen` tool. The second splits
the pages using the Markdown utilities from `sphinx2mdbook` and rewrites
cross-references and image paths.

```sh
(cd source/lean4-metaprogramming-book-source && lake run mdbuild)
python3 scripts/export_metaprogramming.py
python3 scripts/check_books.py
```

Use `--output PATH` with the export script to generate a separate copy.
It reuses the PNGs in `books/metaprogramming-in-lean4/src/figures/`.
When upstream changes an attachment, update the PNG and its mapping in
the export script. The collection uses the default mdBook theme. The
upstream theme's interactive Lean editor buttons are not included.

### Homotopy Type Theory

The [LaTeX manuscript and converter](source/homotopy-type-theory-source)
and the [generated Markdown edition](books/homotopy-type-theory) are separate
submodules. The book uses the Markdown backend with one file per section
and a `README.md` for each chapter introduction. The converter writes
`book.toml`, `labels.json` and `src/` directly into the book checkout.

Run these commands from the collection root to regenerate and verify the
book. Run only the second command to check existing files without editing them.

```sh
make -C source/homotopy-type-theory-source convert
make -C source/homotopy-type-theory-source check-mdbook
```

## Source mapping

[upstream.json](upstream.json) records the upstream repositories, local checkout
names under `upstream/`, converter paths and destinations. The upstream checkouts
are optional and ignored by Git. The sources for HoTT and Metaprogramming in
Lean 4 are tracked as submodules under `source/`.

| Books | Source | Conversion |
| --- | --- | --- |
| Functional Programming in Lean, English and Chinese | Verso | [verso2mdbook](converters/verso2mdbook) |
| Theorem Proving in Lean 4, English and Chinese | Verso | [verso2mdbook](converters/verso2mdbook) |
| The Lean Language Reference | Verso | [verso2mdbook](converters/verso2mdbook) |
| Mathematics in Lean, English and Chinese | Sphinx | [sphinx2mdbook](converters/sphinx2mdbook) |
| Metaprogramming in Lean 4 | Lean | `mdgen` and [section export](scripts/export_metaprogramming.py) → [Markdown edition](books/metaprogramming-in-lean4) |
| Homotopy Type Theory | LaTeX | [HoTT converter](source/homotopy-type-theory-source/converter) → [Markdown edition](books/homotopy-type-theory) |

[pdf2mdbook](converters/pdf2mdbook) imports PDFs using Marker and splits
pages using its heading metadata. It also accepts existing Markdown files.

For a refresh, generate into a separate directory and compare it with the
checked-in book before replacing content. Keep the book's attribution, license
and local corrections. The two Chinese Verso editions include examples restored
from the translated sources. Upstream toolchains and saved-state formats vary.

- For the Verso books, pass the directory containing the book's Lake project,
  usually `book/`, or export from a cached state file. Use `--depth 3` for
  the reference manual.
- For both Mathematics in Lean repositories, run `python3 scripts/mkall.py`
  in a fresh upstream checkout with Python's `regex` package installed. Convert
  the generated `source/` directory. For Chinese, add
  `--language zh-CN --title 'Lean 4 形式化数学'`.

## Submodules

Nine book submodules live in `books/`, including the Markdown editions of
[Metaprogramming in Lean 4](https://github.com/mdbook-collection/metaprogramming-in-lean4)
and [Homotopy Type Theory](https://github.com/mdbook-collection/homotopy-type-theory).
The `source/` directory contains the [HoTT sources](source/homotopy-type-theory-source)
and the [Metaprogramming in Lean 4 sources](source/lean4-metaprogramming-book-source).

The three converter submodules are [sphinx2mdbook](https://github.com/mdbook-collection/sphinx2mdbook),
[verso2mdbook](https://github.com/mdbook-collection/verso2mdbook) and
[pdf2mdbook](https://github.com/mdbook-collection/pdf2mdbook).

Publish changes in each submodule before publishing the parent repository's
updated commit references.
