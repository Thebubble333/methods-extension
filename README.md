# Maths extension

Extension booklets for Year 12 VCE Mathematical Methods and Year 9 SEAL Mathematics.
Each chapter comes as an interactive web reader (for students) and as printable PDFs.

**Student site:** served by GitHub Pages from the `docs/` folder.

## Build

You need Python 3 and a TeX distribution with `pdflatex` (MacTeX or TeX Live).
Redrawing graphs also needs `pdftocairo` (`brew install poppler`).

```
python3 scripts/build.py methods/ch01     # or 9seal/ch02, or --all
```

This writes:

- `chapters/<class>/<ch>/pdf/` — the student and worked-solutions PDFs
- `docs/<class>/<ch>/index.html` — the interactive reader, plus copies of both PDFs

Commit these outputs and push. GitHub Pages republishes the site in about a minute.

See `CLAUDE.md` for the project layout, the house style and how to add a chapter.
