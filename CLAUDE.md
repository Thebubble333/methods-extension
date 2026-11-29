# Year 12 Maths Methods extension booklets

Chapter-by-chapter extension work for Year 12 VCE Mathematical Methods (Units 3 & 4, VCAA study design 2023–2027).
The material targets the hard VCAA exam questions and follows the Jacaranda textbook chapters.

Students self-study. The teacher does not teach this material, so it has to make sense on its own.

Each chapter is published in two ways.

- **Interactive HTML reader:** the main version students use, hosted on GitHub Pages from `docs/`.
- **PDFs:** a student booklet and a worked-solutions booklet, built from the same LaTeX source.

## Layout

```
chapters/ch01/
  chapter.json        title, textbook, contents groups, cross-reference notes, file list
  src/preamble.tex    house "MCCC" guided-notes template + GraphMaker TikZ suite + layout macros
  src/macros.tex      booklet macros (\Question, \Part, \Sub, \VMCQ, \NeedSpace, \InfoBox) + chapter graphs
  src/b0.tex          cover and checklist
  src/b1.tex..b3.tex  Skills 1-9 with examples and Q1-Q14 (b1 \inputs skill1.tex; b2 \inputs u_table.tex)
  src/b4.tex          MCQs, hint ladder, summary table, final answers  ("back_file")
  src/graphs.txt      one line per graph: <name> <LaTeX call>; each becomes svg/<name>.svg
  svg/                generated graph SVGs (committed)
  pdf/                generated PDFs (committed)
scripts/
  build.py            the only command you need (see below)
  tohtml.py           LaTeX -> HTML block parser (brace-matching; knows the house macros)
  build_html.py       groups blocks into views (one skill per view, Learn / Practise tabs) and fills the template
  page_template.html  the reader: top bar, slide-out contents, hash routing, reveal buttons, ticks and notes
  landing_template.html  docs/index.html, the list of chapters
reference/            the teacher's own house files (GraphMaker macros, VCAA exam template) for reference
docs/                 GitHub Pages site (generated; commit it)
build/                scratch (git-ignored)
```

## Build

```
python3 scripts/build.py ch01            # PDFs + HTML (+ graphs if an SVG is missing)
python3 scripts/build.py ch01 --html     # HTML only (fast; no LaTeX run)
python3 scripts/build.py ch01 --pdf      # PDFs only
python3 scripts/build.py ch01 --graphs   # redraw all graph SVGs, then the HTML
python3 scripts/build.py --all
```

- **Engine:** pdflatex. The preamble has a LuaLaTeX branch (fontspec), but pdflatex with mathptmx and helvet is what is tested.
- **Teacher toggle:** `preamble.tex` must keep the line `\teacherfalse           % DEFAULT`. The build swaps it to make the solutions PDF.
- **Graphs:** drawn with the same preamble and macros as the PDF. Each `graphs.txt` line must produce exactly one tikzpicture. SVG conversion uses `pdftocairo` (poppler) or falls back to `dvisvgm`.
- **After editing any `.tex`,** rebuild both outputs (`build.py ch01`) and commit `docs/`, `chapters/*/pdf` and `chapters/*/svg` together, so the site and the PDFs never disagree.

## How the HTML is made

`tohtml.py` parses the LaTeX directly. When adding a new macro to the booklet, also teach `tohtml.py` how to render it, or it will leak into the page as raw LaTeX.

After building, grep `docs/<ch>/index.html` for stray `\\[a-zA-Z]` outside maths and for `{`/`}` debris.

- **Graph macros:** found by name from `graphs.txt` and embedded as base64 SVG data URIs. The page is one self-contained file apart from MathJax and the Google font.
- **Maths:** MathJax 3 (tex-svg) from jsdelivr.
- **Routing:** `#home`, `#skill-N`, `#skill-N-practise`, `#mcq`, `#summary`.
- **Storage:** ticks and notes live in localStorage under `chapter.json` → `storage_key`. Wrap every access in try/catch (already done).
- **Hints and answers** come from the hint ladder table and the "Final answers" section in the back file (`b4.tex`). Keep their formats (`\textbf{Qn} & {hint 1} & {hint 2}` and `\textbf{Qn.}`) or update `build_html.py`.

## Testing

- **Screenshots:** check with Playwright/Chromium at 1440, 1280 and 390 px wide. Check for no console errors.
- **What to exercise:** the contents drawer, the Learn/Practise tabs, Hint 1/Hint 2/Answer/Worked solution reveals, "Hide the working / Show next step", and MCQ feedback.
- **PDFs:** check visually by rasterising pages (`pdftoppm -r 80`) and looking at them. Watch for table edges, fills, near-empty pages and spill-over.
- **Maths:** verify every new example and answer, by hand and with sympy. Never ship an unchecked answer.

## House style (the teacher's standing preferences — follow these)

**Method choices**
- **Linear systems:** rearrange both lines to y = mx + c, equate gradients and check y-intercepts. Always start with **"Step 1: check for vertical lines"** (the coefficient of y is zero). Do **not** use the cross-multiplying / determinant technique.
- **Three-variable systems:** use the CAS (solve, read the denominators). Geometric interpretation is only required for two equations in two variables (study design dot point).

**Language and layout**
- **Language:** plain student language, no jargon and not dense. Every sentence starts on a new line, with decent line spacing. Short paragraphs at most.
- **Names:** headings are **"Skill n: …"** (never "E1"), worked examples are **"Example n"** (never "Worked model"). Steps are numbered from 1; the numbers are for cross-referencing in tips and hints.
- **Worked examples:** use a two-column table with headers **STEPS | EXAMPLE n WORKING** (`MethodTable` / `\MethodHead` / `\MethodRow`). No text between the question box and the solution.
- **Callout boxes:** use the blue **Key idea** box (`\KeyIdea`) and the yellow **Watch out** box (`\WatchOut`). The teacher likes these.
- **VCAA exam layout:**
  - Simultaneous equations are displayed vertically and aligned.
  - Parts a., b., c. and sub-parts i., ii. are listed vertically.
  - Marks go on the right.
  - MCQ options are listed vertically, A–E (`\VMCQ`).
- **Graphs:** use the teacher's GraphMaker TikZ macros (`\graphmakerbackground`, `\graphmakerforeground`, `\gmpoint`, `\gmasymptoteH`, …). See `reference/Tikz_Graph_Macros.tex`.
- **HTML reader:** keep it a clean reader. Contents open from a menu, one skill per view, nothing cluttered. Students are the audience. Both PDFs (questions booklet and worked solutions) are linked from the home view and the contents drawer.

**What counts as a skill**
- Every skill must be genuinely extension, not a standard textbook question. The worked example itself must carry the extension idea (usually a parameter $k$ and a trap), not just the practice questions.
- Students are assumed to already do the basic version from the textbook. Don't re-teach it; lead with the trap.
- Generic advice (e.g. "modelling: read the domain") is not a skill. Put a good context question under the skill whose idea it really tests.

## Adding a chapter

1. Copy `chapters/ch01` to `chapters/ch02`.
2. Keep `preamble.tex`. Clear the chapter-specific graphs out of `macros.tex`, `graphs.txt` and `svg/`.
3. Write `b0.tex` (cover) and the skills files. Put MCQs, the hint ladder, the summary and final answers in the back file.
4. Edit `chapter.json`:
   - slug, titles, `storage_key` (must be unique per chapter), `file_prefix` and PDF names
   - `latex_files`, `skills_files`, `back_file`
   - the contents `groups` (Jacaranda section ranges)
   - `notes` for skills whose practice lives elsewhere
5. Run `python3 scripts/build.py ch02`. The landing page picks the chapter up automatically.

## Open questions from the teacher (not yet answered)

- **Sum and product of roots:** have students been taught this? Skill 5 keeps it, with a short derivation.
- **Two methods to confirm:** the "two graphs" method for a common point of a family (Skill 3, also used in Skill 6), and the CAS approach for three-variable systems (Skill 2). Both were implemented as written.
- **Known PDF layout nits:** some near-empty pages where long questions spill over (e.g. Q1e, Q4c).
