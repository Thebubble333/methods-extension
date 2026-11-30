"""Parse a chapter's LaTeX sources into blocks for the interactive HTML reader.

Run from inside the chapter build folder (scripts/build.py does this): it reads every
*.tex file in the current folder, plus graphs.txt and svg/<name>.svg for the graphs.
"""
import re, base64, json, html, glob, os

SRC = {}
for path in glob.glob('*.tex'):
    SRC[os.path.splitext(path)[0]] = open(path).read()

# ---------------------------------------------------------------- graphs
GRAPH = {}    # name -> base64 SVG
CALLMAP = {}  # LaTeX call -> name, for graphs drawn by a macro with arguments (e.g. \GMPow{...})
for line in open('graphs.txt').read().splitlines():
    if not line.strip() or line.lstrip().startswith('#'):
        continue
    n, call = line.split(None, 1)
    GRAPH[n] = base64.b64encode(open('svg/%s.svg' % n, 'rb').read()).decode()
    if call.strip() != '\\' + n:
        CALLMAP[call.strip()] = n
GRAPH_RE = re.compile(r'\\(%s)(?![A-Za-z])(\[[^\]]*\])?' % '|'.join(sorted(map(re.escape, GRAPH), key=len, reverse=True)))
if not GRAPH:   # a chapter with no graphs: match nothing (an empty name list would match every '\ ')
    GRAPH_RE = re.compile(r'(?!)')

def img(name, cls='graph'):
    return '<img class="%s" alt="graph" src="data:image/svg+xml;base64,%s">' % (cls, GRAPH[name])

# ---------------------------------------------------------------- brace helpers
def read_group(s, i):
    """s[i] must be '{'. Return (content, index after closing brace)."""
    assert s[i] == '{', s[i:i+40]
    depth = 0
    for j in range(i, len(s)):
        c = s[j]
        if c == '\\':
            continue
        if c == '{' and s[j-1] != '\\':
            depth += 1
        elif c == '}' and s[j-1] != '\\':
            depth -= 1
            if depth == 0:
                return s[i+1:j], j+1
    raise ValueError('unbalanced')

def read_opt(s, i):
    if i < len(s) and s[i] == '[':
        depth = 0
        for j in range(i, len(s)):
            if s[j] == '[': depth += 1
            elif s[j] == ']':
                depth -= 1
                if depth == 0:
                    return s[i+1:j], j+1
    return None, i

def skip_ws(s, i):
    while i < len(s) and s[i] in ' \t\n':
        i += 1
    return i

def args(s, i, n, opt=False):
    o = None
    if opt:
        i = skip_ws(s, i)
        o, i = read_opt(s, i)
    out = []
    for _ in range(n):
        i = skip_ws(s, i)
        a, i = read_group(s, i)
        out.append(a)
    return o, out, i

# ---------------------------------------------------------------- inline text conversion
def fix_math(m):
    m = m.replace('&', '&amp;').replace('<', r'\lt ').replace('>', r'\gt ')
    return m

def strip_comments(s):
    return re.sub(r'(?<!\\)%.*', '', s)

def text(s):
    """Convert a run of LaTeX text (with maths) to HTML."""
    s = strip_comments(s)
    # graphs
    for k, v in sorted(CALLMAP.items(), key=lambda kv: -len(kv[0])):
        s = s.replace(k, '@@G:%s@@' % v)
    s = GRAPH_RE.sub(lambda m: '@@G:%s@@' % m.group(1), s)
    s = cmds(s)
    out = []
    i = 0
    # split maths
    pat = re.compile(r'(\\\[.*?\\\]|\$[^$]*\$)', re.S)
    pos = 0
    for m in pat.finditer(s):
        out.append(('t', s[pos:m.start()]))
        out.append(('m', m.group(0)))
        pos = m.end()
    out.append(('t', s[pos:]))
    res = []
    for kind, chunk in out:
        if kind == 'm':
            if chunk.startswith('\\['):
                res.append('<div class="dm">' + fix_math(chunk) + '</div>')
            else:
                res.append(fix_math(chunk))
        else:
            res.append(tmode(chunk))
    h = ''.join(res).strip()
    h = re.sub(r'^(\s*<br>)+', '', h)
    h = re.sub(r'(<br>\s*)+$', '', h)
    h = re.sub(r'@@G:([A-Za-z]+)@@', lambda m: img(m.group(1), 'sketch' if m.group(1).startswith('QEight') else 'graph'), h)
    return h

def cmds(s):
    # commands with one argument
    def cmd1(name, fn):
        nonlocal s
        while True:
            k = s.find('\\' + name + '{')
            if k < 0: break
            a, e = read_group(s, k + len(name) + 1)
            s = s[:k] + fn(a) + s[e:]
    cmd1('textbf', lambda a: '<b>' + a + '</b>')
    cmd1('textit', lambda a: '<i>' + a + '</i>')
    cmd1('emph', lambda a: '<i>' + a + '</i>')
    cmd1('textsf', lambda a: a)
    cmd1('textnormal', lambda a: a)
    cmd1('label', lambda a: '')
    cmd1('vspace', lambda a: '')
    cmd1('hspace', lambda a: ' ')
    return s

def tmode(s):
    s = re.sub(r'\\setlength\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\\\\\[[^\]]*\]', '<br>', s)
    s = s.replace('\\\\', '<br>').replace('\\newline', '<br>')
    s = s.replace('\\par', '<br>')
    for c in ['\\noindent', '\\hfill', '\\centering', '\\null', '\\small', '\\footnotesize', '\\scriptsize', '\\rmfamily', '\\sffamily', '\\bfseries', '\\normalsize', '\\raggedright', '\\linedboxesfalse']:
        s = s.replace(c, '')
    s = s.replace('\\qquad', '&emsp;&emsp;').replace('\\quad', '&emsp;').replace('\\ ', ' ')
    s = s.replace('\\begin{center}', '<div class="ctr">').replace('\\end{center}', '</div>')
    s = re.sub(r'(?<!\\)[{}]', '', s)
    s = s.replace('\\&', '&amp;').replace('\\%', '%')
    s = s.replace('---', '&mdash;').replace('--', '&ndash;').replace('``', '&ldquo;').replace("''", '&rdquo;').replace('~', '&nbsp;')
    s = re.sub(r'(<br>\s*){2,}', '<br>', s)
    return s

def teacher_split(s):
    """Return (student_version, teacher_extra) for \\ifteacher A\\else B\\fi."""
    extra = []
    def rep(m):
        extra.append(m.group(1))
        return m.group(2)
    s2 = re.sub(r'\\ifteacher(.*?)\\else(.*?)\\fi', rep, s, flags=re.S)
    return s2, extra

# ---------------------------------------------------------------- structural conversion
def conv(s):
    """Convert a LaTeX fragment containing structural macros to HTML."""
    s = strip_comments(s)
    out = []
    i = 0
    buf = ''
    STRUCT = ['QPart', 'Sub', 'CaseWithGraph', 'GraphCap', 'QEightSolRow', 'begin{center}']
    while i < len(s):
        if s[i] == '\\':
            m = re.match(r'\\([A-Za-z]+)', s[i:])
            name = m.group(1) if m else ''
            if name == 'QPart':
                out.append(text(buf)); buf = ''
                _, a, i = args(s, i + 6, 2)
                out.append('<div class="qp"><span class="lab">%s</span><span>%s</span></div>' % (a[0], text(a[1])))
                continue
            if name == 'Sub':
                out.append(text(buf)); buf = ''
                _, a, i = args(s, i + 4, 2)
                out.append('<div class="qp sub"><span class="lab">%s</span><span>%s</span></div>' % (a[0], text(a[1])))
                continue
            if name == 'CaseWithGraph':
                out.append(text(buf)); buf = ''
                o, a, i = args(s, i + 14, 2, opt=True)
                out.append('<div class="cwg"><div>%s</div><div>%s</div></div>' % (conv(a[0]), text(a[1])))
                continue
            if name == 'GraphCap':
                out.append(text(buf)); buf = ''
                _, a, i = args(s, i + 9, 1)
                out.append('<div class="cap">%s</div>' % text(a[0]))
                continue
            if name == 'QEightSolRow':
                out.append(text(buf)); buf = ''
                _, a, i = args(s, i + 13, 2)
                out.append('<div class="cwg small"><div>%s</div><div>%s</div></div>' % (text(a[0]), text(a[1])))
                continue
        buf += s[i]
        i += 1
    out.append(text(buf))
    return ''.join(out)

def slug(t):
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

def parse_body(s):
    """Walk a body file; return list of HTML blocks."""
    s = strip_comments(s)
    blocks = []
    i = 0
    pending_label = None
    table = None
    while i < len(s):
        if s[i] != '\\':
            i += 1
            continue
        m = re.match(r'\\([A-Za-z]+)', s[i:])
        if not m:
            i += 1; continue
        name = m.group(1)
        j = i + 1 + len(name)
        if name == 'label':
            _, a, i = args(s, j, 1)
            pending_label = a[0]
            continue
        if name == 'input':
            _, a, i = args(s, j, 1)
            blocks += parse_body(SRC[a[0].replace('.tex', '')])
            continue
        if name == 'NotesSectionHeading':
            _, a, i = args(s, j, 1)
            t = a[0]
            if '(continued)' in t:
                continue
            mm = re.match(r'Skills? ([\d ]+(?:and \d+)?): (.*)', t)
            if mm and ('Question' in mm.group(2)):
                blocks.append(('h3', 'Questions', None))
            else:
                blocks.append(('h2', text(t), pending_label))
            pending_label = None
            continue
        if name == 'NotesSubHeading':
            _, a, i = args(s, j, 1, opt=True)
            blocks.append(('h3', text(a[0]), None))
            continue
        if name == 'KeyIdea':
            _, a, i = args(s, j, 1)
            blocks.append(('box', 'key', 'Key idea', conv(a[0])))
            continue
        if name == 'InfoBox':
            _, a, i = args(s, j, 2)
            blocks.append(('box', 'key', text(a[0]), conv(a[1])))
            continue
        if name == 'WatchOut':
            o, a, i = args(s, j, 1, opt=True)
            blocks.append(('box', 'watch', text(o or 'Watch out'), conv(a[0])))
            continue
        if name == 'WorkedModelBox':
            _, a, i = args(s, j, 2)
            blocks.append(('example', text(a[0]), conv(a[1])))
            continue
        if name == 'begin' and s[j:].startswith('{MethodTable}'):
            i = j + len('{MethodTable}')
            if blocks and blocks[-1][0] == 'table':
                table = blocks[-1]
            else:
                table = ['table', None, []]
                blocks.append(table)
            continue
        if name == 'MethodHead':
            _, a, i = args(s, j, 2)
            if table[1] is None:
                table[1] = text(a[1].replace(' (CONTINUED)', ''))
            continue
        if name == 'MethodRow':
            _, a, i = args(s, j, 4)
            table[2].append((a[0], text(a[1]), conv(a[2]), conv(a[3])))
            continue
        if name == 'StepBlock':
            _, a, i = args(s, j, 3)
            blocks.append(('step', a[0], text(a[1]), conv(a[2])))
            continue
        if name == 'Question':
            _, a, i = args(s, j, 4)
            st, extra = teacher_split(a[3])
            blocks.append(['question', a[0], a[1], a[2], conv(st), [], extra])
            continue
        if name == 'Part':
            _, a, i = args(s, j, 5)
            st, extra = teacher_split(a[1])
            sol = a[4]
            q = [b for b in blocks if b[0] == 'question'][-1]
            q[5].append((a[0], conv(st), a[2], conv(sol), [text(e) for e in extra]))
            continue
        if name == 'VMCQ':
            _, a, i = args(s, j, 8)
            blocks.append(('mcq', a[0], conv(a[1]), [text(x) for x in a[2:7]], conv(a[7])))
            continue
        if name == 'begin' and s[j:].startswith('{tabular}'):
            e = s.index('\\end{tabular}', j)
            blocks.append(('tabular', s[j:e]))
            i = e + 13
            continue
        if name == 'begin' and s[j:].startswith('{minipage}[t]{58mm}'):
            cells = []
            k = i
            while True:
                mm = re.compile(r'\\begin\{minipage\}\[t\]\{58mm\}\\centering(.*?)\\end\{minipage\}', re.S).match(s, k)
                if not mm: break
                cells.append(conv(mm.group(1)))
                k = mm.end()
                k2 = skip_ws(s, k)
                if s.startswith('\\hfill', k2):
                    k = skip_ws(s, k2 + 6)
                else:
                    break
            blocks.append(('graphrow', cells))
            i = k
            continue
        i = j
    return blocks

def tabular_html(t):
    t = strip_comments(t)
    t = t[t.index('}', t.index('}') + 1) + 1:] if False else t
    # drop the column spec
    k = t.index('{tabular}') + len('{tabular}')
    _, k2 = read_group(t, k)
    body = t[k2:]
    rows = [r for r in body.split('\\\\') if r.strip().replace('\\hline', '').strip()]
    html_rows = []
    for n, r in enumerate(rows):
        r = r.replace('\\hline', '')
        cells = [text(c.strip()) for c in r.split('&')]
        tag = 'th' if n == 0 else 'td'
        html_rows.append('<tr>' + ''.join('<%s>%s</%s>' % (tag, c, tag) for c in cells) + '</tr>')
    return '<div class="scroll"><table>' + ''.join(html_rows) + '</table></div>'
