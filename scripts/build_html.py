"""Build the interactive reader (index.html) for one chapter.

Run from inside the chapter build folder (scripts/build.py does this). Needs chapter.json,
the chapter's .tex files, graphs.txt, svg/ and page_template.html in the current folder.
"""
import re, html, json
import tohtml as T

CH = json.load(open('chapter.json'))
S = T.SRC
blocks = []
for f in CH['skills_files']:
    blocks += T.parse_body(S[f])
b4 = S[CH['back_file']]
blocks += T.parse_body(b4[:b4.index('% HINT LADDER AND SUMMARY')])

# ---------------------------------------------------------------- hints, answers, summary
HINTS = {}
for m in re.finditer(r'\\textbf\{Q(\d+)\} &', b4):
    i = T.skip_ws(b4, m.end())
    g1, i = T.read_group(b4, i)
    i = T.skip_ws(b4, i); i = T.skip_ws(b4, i + 1)
    g2, i = T.read_group(b4, i)
    HINTS[m.group(1)] = (T.text(g1), T.text(g2))

ans_src = b4[b4.index('\\label{answers}\n'):]
ans_src = re.sub(r'\{\\sffamily\\bfseries [^}]*\}\\par', '', ans_src)
ANSWERS = {}
parts = re.split(r'\\textbf\{Q(\d+)\.\}', ans_src)
for k in range(1, len(parts), 2):
    body = re.split(r'\\end\{minipage\}|\{\\sffamily|\\par\\vspace\{2mm\}', parts[k + 1])[0]
    ANSWERS[parts[k]] = T.text(body)

summ = b4[b4.index('\\NotesSubHeading{Summary'):]
SUMMARY = T.tabular_html(summ[summ.index('\\begin{tabular}'):summ.index('\\end{tabular}')])

# ---------------------------------------------------------------- block renderer
def render(b):
    kind = b[0]
    if kind == 'h3':
        return '' if b[1] == 'Questions' else '<h3>%s</h3>' % b[1]
    if kind == 'box':
        return '<div class="box %s"><div class="bt">%s</div><div class="bb">%s</div></div>' % (b[1], b[2], b[3])
    if kind == 'example':
        return '<div class="example"><div class="et">%s</div><div class="eb">%s</div></div>' % (b[1], b[2])
    if kind == 'table':
        rows = []
        for n, title, method, work in b[2]:
            rows.append('<div class="row"><div class="meth"><div class="st"><span class="badge">%s</span><span>%s</span></div><div class="mt">%s</div></div>'
                        '<div class="work"><div class="wt">%s</div><div class="cover">Step %s is hidden. Try it, then press Show next step.</div></div></div>' % (n, title, method, work, n))
        return ('<div class="steps"><div class="tools"><button class="hide">Hide the working</button><button class="next">Show next step</button><button class="all">Show all</button></div>'
                '<div class="head"><div>Steps</div><div>%s</div></div>%s</div>' % (b[1].capitalize(), ''.join(rows)))
    if kind == 'graphrow':
        return '<div class="grow">' + ''.join('<figure>%s</figure>' % c for c in b[1]) + '</div>'
    if kind == 'step':
        return '<div class="pstep"><div class="st"><span class="badge">%s</span><span>%s</span></div><div class="mt">%s</div></div>' % (b[1], b[2], b[3])
    if kind == 'tabular':
        return T.tabular_html('\\begin' + b[1])
    if kind == 'question':
        qn, marks, tag, stem, qparts, extra = b[1], b[2], b[3], b[4], b[5], b[6]
        extra_html = ''.join(T.text(e) for e in extra)
        ph = []
        for lab, txt, mk, sol, pextra in qparts:
            if not mk and not T.text(sol):
                ph.append('<p class="lead">%s</p>' % txt)
                continue
            solh = sol + ''.join('<div class="ctr">%s</div>' % e for e in pextra)
            if lab.strip() == 'b.' and extra_html:
                solh += '<div class="ctr">%s</div>' % extra_html
            ph.append('<div class="part"><div class="ph"><span class="lab">%s</span><div class="ptxt">%s</div><span class="mk">%s</span></div>'
                      '<div class="acts"><button class="rev">Worked solution</button></div><div class="ans solbox" hidden>%s</div></div>' % (lab, txt, mk, solh))
        h1, h2 = HINTS.get(qn, ('', ''))
        nid = 'q%s-notes' % qn
        return ('<article class="q" id="q%s"><header><span class="qn">Question %s</span><span class="mk">%s</span><span class="tag">%s</span></header>'
                '<div class="stem">%s</div>%s'
                '<footer><div class="acts"><button class="rev">Hint 1</button><button class="rev">Hint 2</button><button class="rev">Final answers</button><button class="rev">My notes</button></div>'
                '<div class="ans hint" hidden><b>Hint 1: a nudge.</b> %s</div><div class="ans hint" hidden><b>Hint 2: the key step.</b> %s</div>'
                '<div class="ans final" hidden>%s</div>'
                '<div class="ans notes" hidden><label for="%s">Which trap caught you? Notes are saved in this browser only.</label><textarea id="%s" rows="3"></textarea></div></footer></article>'
                % (qn, qn, marks, tag, stem, ''.join(ph), h1, h2, ANSWERS.get(qn, ''), nid, nid))
    if kind == 'mcq':
        qn, stem, opts, expl = b[1], b[2], b[3], b[4]
        correct = re.search(r'Answer: ([A-E])', expl).group(1)
        ob = ''.join('<button class="opt" data-l="%s"><span class="ol">%s</span><span>%s</span></button>' % (L, L, o) for L, o in zip('ABCDE', opts))
        return ('<article class="q mcq" data-correct="%s"><header><span class="qn">MCQ %s</span><span class="mk">1 mark</span></header>'
                '<div class="stem">%s</div><div class="opts">%s</div><div class="ans fb" hidden></div><div class="ans solbox expl" hidden>%s</div></article>' % (correct, qn, stem, ob, expl))
    return ''

# ---------------------------------------------------------------- group blocks into views
views = []   # dicts: id, key, name, sections, learn[], practise[]
cur = None
for b in blocks:
    if b[0] == 'h2':
        title = re.sub(r'\s+', ' ', b[1]).strip()
        m = re.match(r'Skill (\d+): (.*?)(?:\s*\(([^()]*)\))?\s*$', title)   # the (section) is optional
        if m:
            cur = {'id': 'skill-' + m.group(1), 'key': 'Skill ' + m.group(1), 'name': m.group(2), 'sec': m.group(3) or '', 'learn': [], 'practise': []}
        else:
            cur = {'id': 'mcq', 'key': 'Exam practice', 'name': 'Multiple-choice questions', 'sec': 'Exam 2 Section A', 'learn': [], 'practise': []}
        views.append(cur)
        continue
    target = 'practise' if b[0] in ('question', 'mcq') else 'learn'
    if cur['id'] == 'mcq':
        target = 'learn'
    cur[target].append(render(b))

NOTE = {k: tuple(v) for k, v in CH.get('notes', {}).items()}

GROUPS = [(g['name'], g['sections'], g['views']) for g in CH['groups']]

views.append({'id': 'summary', 'key': 'Summary', 'name': 'What to picture and what to check', 'sec': 'All skills', 'learn': [SUMMARY], 'practise': []})
order = [v['id'] for v in views]
byid = {v['id']: v for v in views}

def qcount(v):
    n = sum(1 for p in v['practise'] if 'class="q"' in p or 'class="q mcq"' in p)
    return n

secs = []
for idx, v in enumerate(views):
    n = qcount(v)
    tabs = ''
    if n:
        tabs = ('<div class="tabs" role="tablist"><button role="tab" data-tab="learn" aria-selected="true">Learn</button>'
                '<button role="tab" data-tab="practise" aria-selected="false">Practise &middot; %d question%s</button></div>' % (n, '' if n == 1 else 's'))
    note = ''
    if v['id'] in NOTE:
        note = '<p class="note">%s <a href="#%s">Go there</a></p>' % NOTE[v['id']]
    prev_v = views[idx - 1] if idx > 0 else None
    next_v = views[idx + 1] if idx + 1 < len(views) else None
    pn = '<nav class="pn">'
    pn += ('<a class="pv" href="#%s"><span>Previous</span>%s</a>' % (prev_v['id'], prev_v['key'])) if prev_v else '<a class="pv" href="#home"><span>Back to</span>Contents</a>'
    pn += ('<a class="nx" href="#%s"><span>Next</span>%s</a>' % (next_v['id'], next_v['key'])) if next_v else '<a class="nx" href="#home"><span>Back to</span>Contents</a>'
    pn += '</nav>'
    secs.append('<section class="view" id="%s" data-key="%s" data-name="%s" hidden><header class="vh"><p class="eyebrow">%s%s</p><h2>%s</h2>%s</header>'
                '<div class="panel" data-panel="learn">%s%s</div><div class="panel" data-panel="practise" hidden>%s</div>%s</section>'
                % (v['id'], v['key'], html.escape(re.sub('<[^>]+>', '', v['name'])), v['key'], ((' &middot; ' + CH['textbook'] + ' ' + v['sec']) if v['id'].startswith('skill') else (' &middot; ' + v['sec'])) if v['sec'] else '', v['name'], tabs, ''.join(v['learn']), note, ''.join(v['practise']), pn))

# contents list
toc = []
for gname, gsec, ids in GROUPS:
    items = []
    for i in ids:
        v = byid[i]
        n = qcount(v)
        meta = ('%d question%s' % (n, '' if n == 1 else 's')) if n else ('reference' if i == 'summary' else 'notes and example')
        items.append('<li><a href="#%s"><span class="tk">%s</span><span class="tn">%s</span><span class="tm">%s</span></a>'
                     '<label class="dl"><input type="checkbox" class="done" data-k="%s"><span class="sr">Mark %s done</span></label></li>' % (i, v['key'], v['name'], meta, i, v['key']))
    toc.append('<div class="grp"><div class="gh"><span>%s</span><span>%s</span></div><ol>%s</ol></div>' % (gname, gsec, ''.join(items)))
TOC = ''.join(toc)

tpl = open('page_template.html').read()
page = (tpl.replace('%%TOC%%', TOC).replace('%%VIEWS%%', ''.join(secs))
           .replace('%%SHORT%%', CH['short_title']).replace('%%H1%%', CH['heading'])
           .replace('%%SUB%%', CH['subtitle']).replace('%%KEY%%', CH['storage_key'])
           .replace('%%PDFSOL%%', CH['pdf_solutions']).replace('%%PDF%%', CH['pdf_student']).replace('%%TEXTBOOK%%', CH['textbook']))
open('index.html', 'w').write(page)
print('written', len(page), [v['id'] for v in views])
