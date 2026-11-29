# Maths extension booklets (Year 12 Methods and Year 9 SEAL)

Chapter-by-chapter extension work for the teacher's classes, published as one website with a section per class.

- **Year 12 VCE Mathematical Methods** (`chapters/methods/`): Units 3 & 4, VCAA study design 2023–2027. Targets the hard VCAA exam questions and follows the Jacaranda textbook chapters.
- **Year 9 SEAL Mathematics** (`chapters/9seal/`): an accelerated Year 9 class. Chapter numbers and section letters (2A–2N) follow the class's own textbook and core notes ("9MAS" booklets). The class has learnt trigonometry. Same reader and house style, but no marks, no MCQs, and question tags are "Calculator" / "No calculator". Skills are parameter investigations: what happens as one quantity changes, where does the answer switch, when is it biggest.

Students self-study. The teacher does not teach this material, so it has to make sense on its own.

Each chapter is published in two ways.

- **Interactive HTML reader:** the main version students use, hosted on GitHub Pages from `docs/`.
- **PDFs:** a student booklet and a worked-solutions booklet, built from the same LaTeX source.

## Layout

```
chapters/<class>/<ch>/   e.g. chapters/methods/ch01, chapters/9seal/ch02
  chapter.json        class (course, course_title, course_order), title, textbook, contents groups, notes, file list
  src/preamble.tex    house "MCCC" guided-notes template + GraphMaker TikZ suite + layout macros
  src/macros.tex      booklet macros (\Question, \Part, \Sub, \VMCQ, \NeedSpace, \InfoBox) + chapter graphs
  src/b0.tex          cover and checklist
  src/b1.tex..b3.tex  skills, examples and questions (methods/ch01: Skills 1-9, Q1-Q14; 9seal/ch02: Skills 1-8, Q1-Q12)
  src/b4.tex          optional MCQs, then "% HINT LADDER AND SUMMARY", hint ladder, summary table, final answers ("back_file")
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
docs/                 GitHub Pages site (generated; commit it): docs/index.html lists classes,
                      docs/<class>/<ch>/ holds each reader + PDFs. docs/ch01/ only redirects (old link).
build/                scratch (git-ignored)
```

## Build

```
python3 scripts/build.py methods/ch01            # PDFs + HTML (+ graphs if an SVG is missing)
python3 scripts/build.py methods/ch01 --html     # HTML only (fast; no LaTeX run)
python3 scripts/build.py 9seal/ch02 --pdf        # PDFs only
python3 scripts/build.py 9seal/ch02 --graphs     # redraw all graph/diagram SVGs, then the HTML
python3 scripts/build.py --all
```

- **Engine:** pdflatex. The preamble has a LuaLaTeX branch (fontspec), but pdflatex with mathptmx and helvet is what is tested.
- **Teacher toggle:** `preamble.tex` must keep the line `\teacherfalse           % DEFAULT`. The build swaps it to make the solutions PDF.
- **Graphs:** drawn with the same preamble and macros as the PDF. Each `graphs.txt` line must produce exactly one tikzpicture. SVG conversion uses `pdftocairo` (poppler) or falls back to `dvisvgm`.
- **Diagrams:** geometry diagrams are plain TikZ macros in `macros.tex` (9seal uses `\GS...` names); list each in `graphs.txt` so the reader gets an SVG.
- **After editing any `.tex`,** rebuild both outputs (`build.py <class>/<ch>`) and commit `docs/`, `chapters/*/pdf` and `chapters/*/svg` together, so the site and the PDFs never disagree.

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

**Clear instructions (especially Year 9 SEAL)**
- Say what every letter stands for, e.g. "$a$, $b$ and $c$ are the **number of sides** (not the side lengths)". On diagrams, label with the letter and value (`$a = 8$`), not a bare number that could be read as a length.
- Give units for every length, and say which quantity is fixed and which one can change.
- Each part should make sense on its own: restate a changed condition ("Now $DE$ is $2$ km again, but…"), say which earlier part to use instead of "Hence", and explain any term students may not know (minor/major arc, SSA).

**What counts as a skill**
- Every skill must be genuinely extension, not a standard textbook question. The worked example itself must carry the extension idea (usually a parameter $k$ and a trap), not just the practice questions.
- Students are assumed to already do the basic version from the textbook. Don't re-teach it; lead with the trap.
- Generic advice (e.g. "modelling: read the domain") is not a skill. Put a good context question under the skill whose idea it really tests.

## Adding a chapter

1. Copy an existing chapter of the same class (e.g. `chapters/9seal/ch02` to `chapters/9seal/ch03`). For a new class, make `chapters/<class>/` and set `course`, `course_title`, `course_blurb` and `course_order` in `chapter.json`.
2. Keep `preamble.tex`. Clear the chapter-specific graphs out of `macros.tex`, `graphs.txt` and `svg/`.
3. Write `b0.tex` (cover) and the skills files. Put MCQs, the hint ladder, the summary and final answers in the back file.
4. Edit `chapter.json`:
   - slug (`<class>/<ch>`), titles, `storage_key` (must be unique per chapter), `file_prefix` and PDF names
   - `latex_files`, `skills_files`, `back_file`
   - the contents `groups` (Jacaranda section ranges)
   - `notes` for skills whose practice lives elsewhere
5. Run `python3 scripts/build.py <class>/<ch>`. The landing page picks the chapter up automatically, under its class.

## Open questions from the teacher (not yet answered)

- **9SEAL Chapter 2:** rebuilt from the teacher's 11 investigation tasks into 8 skills (the parallelogram-area task was dropped as routine; Task 1d's missing k = 1/2 was fixed). New material the teacher hasn't reviewed: the crossing-chords proof (Skill 4), crossed poles (Q5), K(3,3) non-planarity (Q11), "three polygons at a point" (Q2).

- **Sum and product of roots:** have students been taught this? Skill 5 keeps it, with a short derivation.
- **Two methods to confirm:** the "two graphs" method for a common point of a family (Skill 3, also used in Skill 6), and the CAS approach for three-variable systems (Skill 2). Both were implemented as written.
- **Known PDF layout nits:** some near-empty pages where long questions spill over (e.g. Q1e, Q4c).
