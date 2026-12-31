"""Read the exercises in SRC/NN.txt, compute the {{R expression|digits}} values,
and write (1) the questions into the chapters of the book, (2) solutions.qmd."""
import re, sys, glob, os, subprocess, tempfile
SRC, BOOK, OUT = sys.argv[1:4]
PH = re.compile(r'\{\{(?!\{)(.+?)\|(\d)(c?)\}\}')
MINUS = '\u2212'

def parse(path):
    out = []
    for block in re.split(r'(?m)^@', open(path).read())[1:]:
        head, body = block.split('\n', 1)
        q, s = re.split(r'(?m)^=\n', body, maxsplit=1)
        out.append(dict(cls=head.strip(), q=q.strip('\n'), s=s.strip('\n')))
    return out

files = sorted(glob.glob(f'{SRC}/[0-9]*.txt'))
data = {os.path.basename(f)[:-4]: parse(f) for f in files}

# evaluate
r, keys = ['.v <- function(x) cat(sprintf("%.15g\\n", as.numeric(x)[1]))'], []
for name, exs in data.items():
    r.append('.e <- new.env()')
    for k, ex in enumerate(exs):
        for part in 'qs':
            for line in ex[part].split('\n'):
                if line.startswith('% '):
                    r.append(f'evalq({{{line[2:]}}}, .e)')
        for part in 'qs':
            for m in PH.finditer(ex[part]):
                r.append(f'.v(evalq({m[1]}, .e))'); keys.append((name, k + 1, m[1]))
with tempfile.NamedTemporaryFile('w', suffix='.R', delete=False) as t:
    t.write('\n'.join(r))
p = subprocess.run(['Rscript', t.name], capture_output=True, text=True)
if p.returncode: sys.exit(p.stderr)
vals = iter([float(v) for v in p.stdout.split()])
assert len(p.stdout.split()) == len(keys)

def fill(text):
    out, pos = '', 0
    for m in PH.finditer(text):
        out += text[pos:m.start()]; pos = m.end()
        v, d = next(vals), int(m[2])
        s = f'{abs(v) + 1e-10:,.{d}f}' if m[3] else f'{abs(v) + 1e-10:.{d}f}'
        neg = v < 0 and float(s.replace(',', '')) != 0
        maths = out.split('\n\n')[-1].count('$') % 2 == 1
        if maths: s = s.replace(',', '{,}')
        out += ('-' if maths else MINUS) * neg + s
    return out + text[pos:]

def tidy(text):
    """Drop setup lines, and put blank lines around lists of parts."""
    out, code, prev = [], False, None
    for line in text.split('\n'):
        if line.startswith('% '): continue
        if line.startswith('```'): code = not code
        kind = 'part' if re.match(r'\([a-h]\) ', line) and not code else 'text'
        if not code and out and out[-1] != '' and line:
            fence = line.startswith('```')
            same = kind == prev
            para = kind == 'text' and not re.match(r'[|>\-]|\d+\. |ucb', line) and not re.match(r'[|>]', out[-1])
            if para and same: print('new paragraph:', line[:70])
            if (not same) or para or fence or out[-1] == '```': 
                if not (fence and not code and prev == 'code'): out.append('')
        out.append(line)
        prev = 'code' if code else kind
        if line.startswith('```') and not code: prev = 'fence'
    return '\n'.join(out)

for exs in data.values():
    for ex in exs:
        ex['q'], ex['s'] = tidy(fill(ex['q'])), tidy(fill(ex['s']))

titles = {}
for f in sorted(glob.glob(f'{BOOK}/[0-9][0-9]-*.qmd')):
    ch = os.path.basename(f)[:2]
    text = open(f).read()
    titles[ch] = re.search(r'(?m)^# (.+)$|^title: "?(.+?)"?$', text)
    text = re.sub(r'\n## Exercises \{.*?<!-- end of exercises -->\n', '', text, flags=re.S)
    text = re.sub(r'\n### Exercises \{.*?<!-- end of exercises -->\n', '', text, flags=re.S)
    def section(exs, level, cls):
        s = f'\n{level} Exercises {{.unnumbered{cls}}}\n\n'
        for ex in exs:
            c = f'{{.exercise .{ex["cls"]}}}' if ex['cls'] else 'exercise'
            s += f'::: {c}\n{ex["q"]}\n:::\n\n'
        return s + '<!-- end of exercises -->\n'
    main = section(data[ch], '##', '')
    if '\n## Appendix' in text:
        i = text.index('\n## Appendix')
        text = text[:i].rstrip('\n') + '\n' + main + text[i:].rstrip('\n') + '\n' + section(data[ch + 'a'], '###', ' .calculus')
    else:
        text = text.rstrip('\n') + '\n' + main
    open(f, 'w').write(text)

head = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'head.qmd')).read()
body = ''
for ch, m in titles.items():
    title = next(g for g in m.groups() if g)
    body += f'\n# Chapter {int(ch)}: {re.sub(r" *{.*}", "", title)}\n'
    exs = data[ch] + data.get(ch + 'a', [])
    for k, ex in enumerate(exs, 1):
        if ch + 'a' in data and k == len(data[ch]) + 1: body += '\n## Appendix: the line in matrices {.appendix}\n'
        mark = {'calculus': ' (calculus)', 'computing': ' (R)'}.get(ex['cls'], '')
        body += f'\n## Exercise {int(ch)}.{k}{mark}\n\n::: question\n{ex["q"]}\n:::\n\n```{{=typst}}\n#block(sticky: true, above: 1.1em)[*Solution.*]\n```\n\n{ex["s"]}\n'
open(OUT, 'w').write(head + body)
print({k: len(v) for k, v in data.items()}, sum(map(len, data.values())))
