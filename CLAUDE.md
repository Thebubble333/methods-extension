# Maths extension booklets (shared rules for every class)

Chapter-by-chapter extension work for the teacher's classes, published as one website with a section per class.

Each class has its own instructions file. Read the one for the class you are working on as well as this one:

- **Year 12 VCE Mathematical Methods:** `chapters/methods/CLAUDE.md`
- **Year 12 VCE Specialist Mathematics:** `chapters/specialist/CLAUDE.md`
- **Year 9 SEAL Mathematics:** `chapters/9seal/CLAUDE.md`

This file holds only what every class shares: layout, build, the reader, testing, house style and git.
Class-specific rules, methods and open questions live in the class file, so separate chats can work on different classes at the same time without editing the same file.

Students self-study. The teacher does not teach this material, so it has to make sense on its own.

Each chapter is published in two ways.

- **Interactive HTML reader:** the main version students use, hosted on GitHub Pages from `docs/`.
- **PDFs:** a student booklet and a worked-solutions booklet, built from the same LaTeX source.

## Ask before assuming what students know

If you are unsure what the class has been taught, which prerequisite skills they have, or which method the teacher wants, **ask the teacher before writing the material**.
Do not guess and build on the guess.
Examples: has the class met sum and product of roots, radians, the CAS command for X, proof by contradiction?
Check the class file first (it lists what is known about the class); ask about anything it doesn't settle, and record the answer there.

## Layout

```
chapters/<class>/CLAUDE.md   class-specific rules (see above)
chapters/<class>/<ch>/       e.g. chapters/methods/ch01, chapters/9seal/ch02
  chapter.json        class (course, course_title, course_order), title, textbook, contents groups, notes, file list
  src/preamble.tex    house "MCCC" guided-notes template + GraphMaker TikZ suite + layout macros
  src/macros.tex      booklet macros (\Question, \Part, \Sub, \VMCQ, \NeedSpace, \InfoBox) + chapter graphs
  src/b0.tex          cover and checklist
  src/b1.tex..b3.tex  skills, examples and questions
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
- **Diagrams:** geometry diagrams are plain TikZ macros in `macros.tex`; list each in `graphs.txt` so the reader gets an SVG.
- **After editing any `.tex`,** rebuild both outputs (`build.py <class>/<ch>`) and commit `docs/`, `chapters/*/pdf` and `chapters/*/svg` together, so the site and the PDFs never disagree.

## How the HTML is made

`tohtml.py` parses the LaTeX directly. When adding a new macro to the booklet, also teach `tohtml.py` how to render it, or it will leak into the page as raw LaTeX.

After building, grep `docs/<class>/<ch>/index.html` for stray `\\[a-zA-Z]` outside maths and for `{`/`}` debris.

- **Graph macros:** found by name from `graphs.txt` and embedded as base64 SVG data URIs. The page is one self-contained file apart from MathJax and the Google font.
- **Maths:** MathJax 3 (tex-svg) from jsdelivr.
- **Routing:** `#home`, `#skill-N`, `#skill-N-practise`, `#mcq`, `#summary`.
- **Storage:** ticks and notes live in localStorage under `chapter.json` → `storage_key`. Wrap every access in try/catch (already done).
- **Hints and answers** come from the hint ladder table and the "Final answers" section in the back file (`b4.tex`). Keep their formats (`\textbf{Qn} & {hint 1} & {hint 2}` and `\textbf{Qn.}`) or update `build_html.py`.

## Testing

- **Screenshots:** check with Playwright/Chromium at 1440, 1280 and 390 px wide. Check for no console errors.
- **What to exercise:** the contents drawer, the Learn/Practise tabs, Hint 1/Hint 2/Answer/Worked solution reveals, "Hide the working / Show next step", and MCQ feedback (Methods).
- **PDFs:** check visually by rasterising pages (`pdftoppm -r 80`) and looking at them. Watch for table edges, fills, near-empty pages and spill-over.
- **Maths:** verify every new example and answer, by hand and with sympy. Never ship an unchecked answer.

## House style (the teacher's standing preferences — follow these for every class)

**Language and layout**
- **Language:** plain student language, no jargon and not dense. Every sentence starts on a new line, with decent line spacing. Short paragraphs at most.
- **Names:** headings are **"Skill n: …"** (never "E1"), worked examples are **"Example n"** (never "Worked model"). Steps are numbered from 1; the numbers are for cross-referencing in tips and hints.
- **Worked examples:** use a two-column table with headers **STEPS | EXAMPLE n WORKING** (`MethodTable` / `\MethodHead` / `\MethodRow`). No text between the question box and the solution.
- **Callout boxes:** use the blue **Key idea** box (`\KeyIdea`) and the yellow **Watch out** box (`\WatchOut`). The teacher likes these.
- **Parts:** a., b., c. and sub-parts i., ii. are listed vertically.
- **Graphs:** use the teacher's GraphMaker TikZ macros (`\graphmakerbackground`, `\graphmakerforeground`, `\gmpoint`, `\gmasymptoteH`, …). See `reference/Tikz_Graph_Macros.tex`.
- **HTML reader:** keep it a clean reader. Home link and Contents menu at the top left, one skill per view, wide reading column, nothing cluttered. Students are the audience. Both PDFs (questions booklet and worked solutions) are linked from the home view and the contents drawer.

**Clear instructions**
- Say what every letter stands for. On diagrams, label with the letter and value (`$a = 8$`), not a bare number that could be read as a length.
- Give units for every length, and say which quantity is fixed and which one can change.
- Each part should make sense on its own: restate a changed condition, say which earlier part to use instead of "Hence", and explain any term students may not know.

**What counts as a skill**
- Every skill must be genuinely extension, not a standard textbook question. The worked example itself must carry the extension idea (usually a parameter $k$ and a trap), not just the practice questions.
- Students are assumed to already do the basic version from the textbook. Don't re-teach it; lead with the trap.
- Generic advice (e.g. "modelling: read the domain") is not a skill. Put a good context question under the skill whose idea it really tests.

## Adding a chapter

1. Copy an existing chapter of the same class (e.g. `chapters/9seal/ch02` to `chapters/9seal/ch03`). For a new class, make `chapters/<class>/` with its own `CLAUDE.md`, and set `course`, `course_title`, `course_blurb` and `course_order` in `chapter.json`.
2. Keep `preamble.tex`. Clear the chapter-specific graphs out of `macros.tex`, `graphs.txt` and `svg/`.
3. Write `b0.tex` (cover) and the skills files. Put MCQs, the hint ladder, the summary and final answers in the back file.
4. Edit `chapter.json`:
   - slug (`<class>/<ch>`), titles, `storage_key` (must be unique per chapter), `file_prefix` and PDF names
   - `latex_files`, `skills_files`, `back_file`
   - the contents `groups` (textbook section ranges)
   - `notes` for skills whose practice lives elsewhere
5. Run `python3 scripts/build.py <class>/<ch>`. The landing page picks the chapter up automatically, under its class.

## Git and publishing

- **Push to `main`.** GitHub Pages publishes from `main`, so that is the only branch that updates the live site. Do not leave work on a side branch.
- Several chats may be working at once (one per class). Before pushing, run `git pull --rebase origin main`. If `docs/index.html` (the landing page, shared by every class) conflicts, take either side and rebuild it with `python3 scripts/build.py <class>/<ch> --html`, then continue.
- Keep each chat's edits inside its own class folder (`chapters/<class>/`, `docs/<class>/`) where possible. Changes to `scripts/` or this file affect every class: mention them to the teacher.
- Commit sources, `docs/`, `pdf/` and `svg/` together.
