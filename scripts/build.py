#!/usr/bin/env python3
"""Build one chapter (or all chapters) of the extension booklets.

    python3 scripts/build.py ch01            # PDFs + HTML reader (+ graphs if any SVG is missing)
    python3 scripts/build.py ch01 --pdf      # only the two PDFs
    python3 scripts/build.py ch01 --html     # only the HTML reader
    python3 scripts/build.py ch01 --graphs   # redraw every graph SVG, then rebuild the HTML
    python3 scripts/build.py --all           # every chapter in chapters/

Inputs  : chapters/<ch>/chapter.json, chapters/<ch>/src/*.tex, chapters/<ch>/src/graphs.txt
Outputs : chapters/<ch>/pdf/<prefix>_Notes.pdf and _Worked_Solutions.pdf
          chapters/<ch>/svg/<graph>.svg        (committed, so the site can be rebuilt without LaTeX graphs)
          docs/<ch>/index.html + both PDFs (this is what GitHub Pages serves)
          docs/index.html                      (the list of chapters)
Scratch : build/<ch>/                          (ignored by git; LaTeX logs live here)

Needs pdflatex (TeX Live or MacTeX). Redrawing graphs also needs pdftocairo (poppler)
or, failing that, dvisvgm.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'scripts')
TOGGLE = '\\teacherfalse           % DEFAULT'


# Fixed timestamps make rebuilt PDFs byte-identical when nothing changed, so git only shows real edits.
ENV = dict(os.environ, SOURCE_DATE_EPOCH='1767225600', FORCE_SOURCE_DATE='1')


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, env=ENV, capture_output=True, text=True, errors='ignore')


def latex_errors(cwd, stem):
    log = open(os.path.join(cwd, stem + '.log'), errors='ignore').read()
    errs = [l for l in log.splitlines() if l.startswith('!')]
    pages = re.findall(r'Output written on .*\((\d+) pages?', log)
    return errs, (pages[-1] if pages else '0')


def pdflatex(cwd, stem, passes=2):
    for _ in range(passes):
        run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', stem + '.tex'], cwd)
    errs, pages = latex_errors(cwd, stem)
    if errs:
        sys.exit('LaTeX error in %s.tex (see build/.../%s.log):\n  %s' % (stem, stem, '\n  '.join(errs[:5])))
    return pages


def inline_inputs(body, src):
    return re.sub(r'\\input\{([^}]+)\}', lambda m: open(os.path.join(src, m.group(1))).read(), body)


def graph_list(src):
    out = []
    for line in open(os.path.join(src, 'graphs.txt')).read().splitlines():
        if line.strip() and not line.lstrip().startswith('#'):
            name, call = line.split(None, 1)
            out.append((name, call.strip()))
    return out


def prepare(ch):
    """Fresh scratch folder with the chapter sources and the HTML scripts."""
    chdir = os.path.join(ROOT, 'chapters', ch)
    work = os.path.join(ROOT, 'build', ch)
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(os.path.join(chdir, 'src'), work)
    shutil.copy(os.path.join(chdir, 'chapter.json'), work)
    for f in ('tohtml.py', 'build_html.py', 'page_template.html'):
        shutil.copy(os.path.join(SCRIPTS, f), work)
    return chdir, work, json.load(open(os.path.join(chdir, 'chapter.json')))


def build_pdfs(chdir, work, cfg):
    pre = open(os.path.join(work, 'preamble.tex')).read()
    mac = open(os.path.join(work, 'macros.tex')).read()
    if TOGGLE not in pre:
        sys.exit('preamble.tex must contain the line "%s"' % TOGGLE)
    body = '\n'.join(open(os.path.join(work, p + '.tex')).read() for p in cfg['latex_files'])
    body = inline_inputs(body, work)
    os.makedirs(os.path.join(chdir, 'pdf'), exist_ok=True)
    for toggle, stem, target in (('\\teacherfalse', 'student', cfg['pdf_student']),
                                 ('\\teachertrue', 'solutions', cfg['pdf_solutions'])):
        doc = pre.replace(TOGGLE, toggle + '           % DEFAULT', 1) + mac + '\n\\begin{document}\n' + body + '\n\\end{document}\n'
        open(os.path.join(work, stem + '.tex'), 'w').write(doc)
        pages = pdflatex(work, stem)
        shutil.copy(os.path.join(work, stem + '.pdf'), os.path.join(chdir, 'pdf', target))
        print('  %-10s %3s pages -> chapters/%s/pdf/%s' % (stem, pages, cfg['slug'], target))


def build_graphs(chdir, work):
    """One standalone page per graph, using the same preamble and macros as the booklet."""
    graphs = graph_list(work)
    pre = open(os.path.join(work, 'preamble.tex')).read().split('\n\\begin{document}\n')[0]
    pre = re.sub(r'\\documentclass(\[[^\]]*\])?\{[^}]*\}', r'\\documentclass[tikz,border=3pt]{standalone}', pre, count=1)
    # The A4 page layout would shift every picture off its cropped page, so drop it here.
    pre = pre.replace('\\usepackage{geometry}', '\\providecommand{\\geometry}[1]{}')
    pre = re.sub(r'\\pagestyle\{[^}]*\}', '', pre)
    mac = open(os.path.join(work, 'macros.tex')).read()
    doc = pre + '\n' + mac + '\n\\begin{document}\n' + '\n'.join(c for _, c in graphs) + '\n\\end{document}\n'
    open(os.path.join(work, 'graphs.tex'), 'w').write(doc)
    pages = int(pdflatex(work, 'graphs', passes=1))
    if pages != len(graphs):
        sys.exit('graphs.tex made %d pages but graphs.txt lists %d graphs. '
                 'Each line must draw exactly one tikzpicture.' % (pages, len(graphs)))
    svgdir = os.path.join(chdir, 'svg')
    os.makedirs(svgdir, exist_ok=True)
    tool = shutil.which('pdftocairo') and 'pdftocairo' or shutil.which('dvisvgm') and 'dvisvgm'
    if not tool:
        sys.exit('Need pdftocairo (brew install poppler / apt install poppler-utils) or dvisvgm to draw graphs.')
    for i, (name, _) in enumerate(graphs, 1):
        out = os.path.join(svgdir, name + '.svg')
        if tool == 'pdftocairo':
            r = run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), 'graphs.pdf', out], work)
        else:
            r = run(['dvisvgm', '--pdf', '--page=%d' % i, '--no-fonts', '-o', out, 'graphs.pdf'], work)
        if r.returncode or not os.path.exists(out):
            sys.exit('Could not draw %s:\n%s' % (name, r.stderr))
    print('  graphs     %3d drawn  -> chapters/%s/svg/' % (len(graphs), os.path.basename(chdir)))


def build_html(chdir, work, cfg):
    shutil.rmtree(os.path.join(work, 'svg'), ignore_errors=True)
    shutil.copytree(os.path.join(chdir, 'svg'), os.path.join(work, 'svg'))
    r = run([sys.executable, 'build_html.py'], work)
    if r.returncode:
        sys.exit('HTML build failed:\n' + r.stderr)
    site = os.path.join(ROOT, 'docs', cfg['slug'])
    os.makedirs(site, exist_ok=True)
    shutil.copy(os.path.join(work, 'index.html'), os.path.join(site, 'index.html'))
    for name in (cfg['pdf_student'], cfg['pdf_solutions']):
        pdf = os.path.join(chdir, 'pdf', name)
        if os.path.exists(pdf):
            shutil.copy(pdf, os.path.join(site, name))
    print('  html       %s -> docs/%s/index.html' % (r.stdout.strip().split(' [')[0], cfg['slug']))


def build_landing():
    """docs/index.html: a plain list of every chapter that has been built."""
    cards = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'chapters', '*', 'chapter.json'))):
        c = json.load(open(path))
        if os.path.exists(os.path.join(ROOT, 'docs', c['slug'], 'index.html')):
            cards.append('<li><a href="%s/"><b>%s</b><span>%s</span></a>'
                         '<a class="pdf" href="%s/%s">Questions PDF</a><a class="pdf" href="%s/%s">Solutions PDF</a></li>'
                         % (c['slug'], c['heading'], c['subtitle'], c['slug'], c['pdf_student'], c['slug'], c['pdf_solutions']))
    tpl = open(os.path.join(SCRIPTS, 'landing_template.html')).read()
    open(os.path.join(ROOT, 'docs', 'index.html'), 'w').write(tpl.replace('%%CHAPTERS%%', '\n'.join(cards)))
    open(os.path.join(ROOT, 'docs', '.nojekyll'), 'w').write('')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('chapter', nargs='?', help='chapter folder name, e.g. ch01')
    ap.add_argument('--all', action='store_true', help='build every chapter')
    ap.add_argument('--pdf', action='store_true', help='only build the PDFs')
    ap.add_argument('--html', action='store_true', help='only build the HTML reader')
    ap.add_argument('--graphs', action='store_true', help='redraw all graph SVGs (then rebuild the HTML)')
    a = ap.parse_args()
    chapters = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, 'chapters', '*', 'chapter.json'))) if a.all else [a.chapter]
    if not chapters or chapters == [None]:
        ap.error('name a chapter (e.g. ch01) or use --all')
    only = a.pdf or a.html or a.graphs
    for ch in chapters:
        print(ch)
        chdir, work, cfg = prepare(ch)
        missing = any(not os.path.exists(os.path.join(chdir, 'svg', n + '.svg')) for n, _ in graph_list(work))
        if a.graphs or (missing and not a.pdf):
            build_graphs(chdir, work)
        if a.pdf or not only:
            build_pdfs(chdir, work, cfg)
        if a.html or a.graphs or not only:
            build_html(chdir, work, cfg)
    build_landing()


if __name__ == '__main__':
    main()
