# mdBook collection

The collection contains nine books and three converters. Seven books use
the same source layout. Each has a `book.toml`, a `src/SUMMARY.md`, and one
Markdown file per chapter directly under `src/`. Sections stay inside the
chapter. Keep referenced images and attribution with each book. The
metaprogramming book and Homotopy Type Theory use their own layouts.

## Check and preview

Install mdBook 0.5 and Python 3.9 or newer. For the metaprogramming book,
also install the tools described below. Run from the collection root.

```sh
git submodule sync --recursive
git submodule update --init --recursive
python3 scripts/check_books.py
```

The checker compares the chapter files with the summary, builds every book
in a temporary directory and verifies local links, anchors and images in
the eight HTML books. It checks the HoTT Markdown output against its
manuscript. Temporary output is removed after each check. Preview an individual book
with a separate output directory.

```sh
mdbook serve books/theorem-proving-in-lean4-zh --dest-dir "$(mktemp -d)"
```

### Metaprogramming in Lean 4

The [upstream repository](https://github.com/leanprover-community/lean4-metaprogramming-book)
tracks `md/SUMMARY.md` and generates the chapters from Lean. Install elan and
use the same mdBook 0.4.48 release as upstream. Its theme is incompatible
with mdBook 0.5. Cargo can install the older version locally.

```sh
cargo install --locked --root .tools/mdbook-0.4.48 --version 0.4.48 mdbook
(cd books/lean4-metaprogramming-book && lake run mdbuild)
```

The checker runs `lake run mdbuild` if any chapter is missing. The first run
can download dependencies. Rerun it after updating the upstream Lean sources.

### Homotopy Type Theory

The [HoTT submodule](books/homotopy-type-theory) contains the LaTeX sources,
its own converter and a [sectioned mdBook](books/homotopy-type-theory/mdbook).
It uses the Markdown backend. Run its own tests and manuscript checks with
the following command.

```sh
(cd books/homotopy-type-theory && make check-mdbook)
```

## Source mapping

[upstream.json](upstream.json) records the upstream repositories, local checkout
names under `upstream/`, converter paths and destinations. The upstream checkouts
are optional and ignored by Git.

| Books | Source | Conversion |
| --- | --- | --- |
| Functional Programming in Lean, English and Chinese | Verso | [verso2mdbook](converters/verso2mdbook) |
| Theorem Proving in Lean 4, English and Chinese | Verso | [verso2mdbook](converters/verso2mdbook) |
| The Lean Language Reference | Verso | [verso2mdbook](converters/verso2mdbook) |
| Mathematics in Lean, English and Chinese | Sphinx | [sphinx2mdbook](converters/sphinx2mdbook) |
| Metaprogramming in Lean 4 | Lean | Upstream mdBook with `lake run mdbuild` |
| Homotopy Type Theory | LaTeX | Built-in converter and `mdbook/` project |

[pdf2mdbook](converters/pdf2mdbook)
is a standalone tool for importing PDFs or extracted Markdown.

For a refresh, generate into a separate directory and compare it with the
checked-in book before replacing content. Keep the book's attribution, license
and local corrections. The two Chinese Verso editions include examples restored
from the translated sources. Upstream toolchains and saved-state formats vary.

- For the Verso books, pass the directory containing the book's Lake project,
  usually `book/`, or export from a cached state file.
- For both Mathematics in Lean repositories, run `python3 scripts/mkall.py`
  in a fresh upstream checkout with Python's `regex` package installed. Convert
  the generated `source/` directory. For Chinese, add
  `--language zh-CN --title 'Lean 4 形式化数学'`.

## Submodules

The nine books are submodules.
The three converter submodules are [sphinx2mdbook](https://github.com/mdbook-collection/sphinx2mdbook),
[verso2mdbook](https://github.com/mdbook-collection/verso2mdbook) and
[pdf2mdbook](https://github.com/mdbook-collection/pdf2mdbook).

Publish changes in each submodule before publishing the parent repository's
updated commit references.
