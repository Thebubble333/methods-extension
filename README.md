# Year 12 Mathematical Methods — Extension

Extension booklets for Year 12 VCE Mathematical Methods, aimed at the hard VCAA exam questions.
Each chapter comes as an interactive web reader (for students) and as printable PDFs.

**Student site:** served by GitHub Pages from the `docs/` folder.

## Build

You need Python 3 and a TeX distribution with `pdflatex` (MacTeX or TeX Live).
Redrawing graphs also needs `pdftocairo` (`brew install poppler`).

```
python3 scripts/build.py ch01
```

This writes:

- `chapters/ch01/pdf/` — the student and worked-solutions PDFs
- `docs/ch01/index.html` — the interactive reader, plus a copy of the student PDF

Commit these outputs and push. GitHub Pages republishes the site in about a minute.

See `CLAUDE.md` for the project layout, the house style and how to add a chapter.
