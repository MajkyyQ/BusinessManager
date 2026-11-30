"""Doplní nezlomitelnou mezeru (~) za jednopísmenné předložky a spojky
(k, s, v, z, o, u, a, i) v .tex souborech. Přeskakuje komentáře a prostředí
s kódem nebo kresbami (lstlisting, verbatim, tikzpicture)."""
import re, sys
SKIP = ('lstlisting', 'verbatim', 'tikzpicture')
PAT = re.compile(r'(?<![\w\\~{])([kKsSvVzZoOuUaAiI]) +(?=[^\s&}%$\\]|\\(?!\\))')
def fix_line(line):
    # oddělit komentář (neescapované %)
    m = re.search(r'(?<!\\)%', line)
    code, com = (line[:m.start()], line[m.start():]) if m else (line, '')
    return PAT.sub(r'\1~', code) + com
total = 0
for f in sys.argv[1:]:
    out, depth = [], 0
    lines = open(f, encoding='utf-8').read().split('\n')
    for ln in lines:
        if any(f'\\begin{{{e}}}' in ln for e in SKIP): depth += 1
        new = ln if depth else fix_line(ln)
        if any(f'\\end{{{e}}}' in ln for e in SKIP): depth -= 1
        total += (new != ln) * len(re.findall(r'~', new)) - (new != ln) * len(re.findall(r'~', ln))
        out.append(new)
    open(f, 'w', encoding='utf-8').write('\n'.join(out))
print('doplněno vlnovek:', total)
