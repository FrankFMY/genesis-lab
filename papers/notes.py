"""Build the English notes from the study sources. Python 3.10+, Pandoc 3, XeLaTeX."""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HOME = Path(__file__).resolve().parent
BASE = HOME.parent
REV = '3f9e1425878e04929136d669f84f45f6163f815d'
REPO = 'https://github.com/FrankFMY/genesis-lab'
TITLES = [
    'What an observer can recover from a finite world',
    'Return probes with one adversarial error',
    'Finding hidden memory with a finite query budget',
    'Allocating a scarce measurement under model uncertainty',
    'When periodic prediction displaces observation',
    'Unique fixed points under local interventions',
    'Separating prediction from control by intervention',
    'Stopping rules for repeated readings of a shared trace',
    'Random access under a finite memory constraint',
    'Persistent records in a binary ring and a branching threshold',
    'Local prediction and signal storage in cellular automata',
    'Feedback and memory repair in finite systems',
    'Changes in recovery after a disturbance',
    'State complexity of finite clocks',
    'Parity as a proxy for the number of available actions',
    'First passage and the size of a future action set',
    'Choice bias from reciprocal memory',
    'When does a controller test its own influence?',
    'Revising decisions after unexpected observations',
    'Which uncertainties can a finite observer resolve?',
    'Learning to request information for later use',
    'Rehearsal and the preservation of a learned rule',
    'Source dependence and corroboration without labels',
]
# Typography for notation in the early plain-text manuscripts.
DISPLAYS = {
    'w = Σ_{i=0}^{B−1} u_i F^(B−1−i) e_0 .': r'w = \sum_{i=0}^{B-1} u_i F^{B-1-i}e_0.',
    'B_K(v) = 1 − (1 − Qv)^K .': r'B_K(v) = 1-(1-Qv)^K.',
    '559286695754969 / 655360000000000': r'\frac{559286695754969}{655360000000000}',
    '559286732640212 / 655360000000000': r'\frac{559286732640212}{655360000000000}',
    '(S − u_i) D^K ≥ S (D − a)^K .': r'(S-u_i)D^K\ge S(D-a)^K.',
    'f(x, f(a,b,c), g(b,c,d)) = x + a + d': r'f(x, f(a,b,c), g(b,c,d)) = x+a+d',
    'P = F^(2h) = I + S^(2h) + S^(4h)': r'P = F^{2h} = I+S^{2h}+S^{4h}',
    'P^2 = P': r'P^2=P',
    'F^h P = P': r'F^hP=P',
}


# Render the mathematical notation of the early text editions as inline TeX.
INLINE = {
    '(10001)^k': r'(10001)^k', '(01010)^k':r'(01010)^k',
    'c(L−7)p(1−p)^(L−1)': r'c(L-7)p(1-p)^{L-1}',
    '(p/6)(1−p)^9': r'(p/6)(1-p)^9',
    'T = floor(p^(-3/2))':r'T=\lfloor p^{-3/2}\rfloor',
    '(p/12)^7': r'(p/12)^7', '5^n':r'5^n',
    'Σ floor(n_i/2)': r'\sum_i\lfloor n_i/2\rfloor',
    '2 binom(m,r)': r'2\binom{m}{r}', 'binom(m−1,r−1)':r'\binom{m-1}{r-1}',
    '2^(m+1)': r'2^{m+1}', 'binom(2m,m)':r'\binom{2m}{m}',
    'T_0=2, T_1=p and T_n=pT_(n−1)+q²T_(n−2)': r'T_0=2,\ T_1=p,\ T_n=pT_{n-1}+q^2T_{n-2}',
    'T_n−(−1)^n q^n':r'T_n-(-1)^n q^n', '(L_n−(−1)^n)/2^n':r'(L_n-(-1)^n)/2^n',
    'T_(2m)=T_m²+2q^(2m)':r'T_{2m}=T_m^2+2q^{2m}',
    'T_m(1−T_m)+q^m(1−q^m)>0':r'T_m(1-T_m)+q^m(1-q^m)>0',
    '(1−2^(1−t))^(2m)':r'(1-2^{1-t})^{2m}', '1−m^(−h)/2':r'1-m^{-h}/2',
}


def format_source(n, text):
    lines = []
    in_display = False
    for line in text.splitlines():
        if line.startswith('# ') or re.match(r'^(\*\*)?Genesis( Lab)? \d+(\.0)? · ', line):
            continue
        if n in (10, 11, 12, 15) and line.startswith(('Research note, 31', 'This is exploratory computational research without external peer review', 'A finite computational study of feedback', 'This is an exploratory computational note.')):
            continue
        if line.startswith('    ') and line.strip() in DISPLAYS:
            line = '\n$$' + DISPLAYS[line.strip()] + '$$\n'
        line = re.sub(r'^## (?:[A-Z]\. |\d+[. ·]+)', '## ', line)
        line = re.sub(r'^(##+) ', lambda m: m[1][1:] + ' ', line)
        if line.strip() == '$$':
            in_display = not in_display
        if not in_display and 10 <= n <= 15 and '$' not in line and 'http' not in line:
            for plain, formula in INLINE.items():
                line = line.replace(plain,'$'+formula+'$')
            def render(part):
                part = re.sub(r'([A-Za-z0-9])\^\(([^)]+)\)',r'$\1^{\2}$',part)
                part = re.sub(r'([A-Za-z0-9])\^(−?\d+|[A-Za-z])',r'$\1^{\2}$',part)
                part = re.sub(r'\b([a-zA-Z])_(\w)\b',r'$\1_{\2}$',part)
                part = part.replace('S⁻¹', '$S^{-1}$').replace('Σ floor(n_i/2)',r'$\sum_i\lfloor n_i/2\rfloor$')
                return part
            line = '$'.join(v if i%2 else render(v) for i,v in enumerate(line.split('$')))
        lines.append(line)
    return '\n'.join(lines).strip()


def latex(n, text):
    def pandoc(source, *opts):
        return subprocess.check_output(['pandoc', *opts], input=source, text=True)
    data = json.loads(pandoc(text, '-f', 'markdown-superscript-subscript-smart', '-t', 'json'))

    def adjust(obj):
        if isinstance(obj, list):
            for x in obj:
                adjust(x)
        elif isinstance(obj, dict):
            if obj.get('t') == 'Link':
                link = obj['c'][2]
                if not re.match(r'^[a-z]+:|^#', link[0]):
                    p = (BASE/'studies'/str(n).zfill(2)/link[0].split('#')[0]).resolve()
                    if not p.exists():
                        raise FileNotFoundError(p)
                    kind = 'tree' if p.is_dir() else 'blob'
                    suffix = '#' + link[0].split('#',1)[1] if '#' in link[0] else ''
                    link[0] = f'{REPO}/{kind}/{REV}/{p.relative_to(BASE)}' + suffix
            if obj.get('t') == 'Table':
                t = obj['c']
                spec = t[2]
                rows = [t[3][1][0]] + t[4][0][3]
                def length(cell):
                    return len(' '.join(re.findall(r'"c": "([^"]+)"',json.dumps(cell[4],ensure_ascii=False))))
                widths = []
                for i in range(len(spec)):
                    sizes = [length(row[1][i]) for row in rows]
                    widths.append(max(10, sizes[0] * .55, max(sizes[1:]) * .85 + 2)**.82)
                for col, w in zip(spec, widths):
                    col[1] = dict(t='ColWidth', c=.997*w/sum(widths))
            adjust(obj.get('c'))
    adjust(data['blocks'])
    raw = pandoc(json.dumps(data), '-f','json','-t','latex','--wrap=none')
    raw = raw.replace(r'\begin{longtable}',r'\begingroup\footnotesize\sffamily\setlength{\tabcolsep}{3.5pt}\renewcommand{\arraystretch}{1.13}\begin{longtable}')
    raw = raw.replace(r'\end{longtable}',r'\end{longtable}\endgroup')
    raw = raw.replace(r'\begin{minipage}[b]{\linewidth}',r'\begin{minipage}[b]{\linewidth}\bfseries\color{teal}')
    math_symbols = {'≤':'le','≥':'ge','−':'mathord{-}','Σ':'Sigma','→':'to','∎':'mdlgblksquare','₂':'_2','⁻':'^{-}','¹':'^1'}
    for char, command in math_symbols.items():
        cmd = ('\\' if command[0].isalpha() else '') + command
        raw = raw.replace(char,r'\ensuremath{'+cmd+'}')
    raw = raw.replace('(7,1,1,1,1,1,1,7)/20', '(7,1,1,1,'+r'\allowbreak 1,1,1,7)/20')
    return raw


def compose(n):
    ident = f'{n:02}'
    source = HOME/'briefs'/f'{ident}.md' if n<10 else BASE/'studies'/ident/'REVIEW.md'
    body = latex(n,format_source(n, source.read_text(encoding='utf-8')))
    paper = ('Genesis-Report.md' if n==1 else f'Genesis-{n}-Report.md' if n<=7 else
             'Genesis-8-Final.pdf' if n==8 else f'Genesis-{n}-Report.pdf')
    url = f'{REPO}/blob/{REV}/studies/{ident}/'
    title = TITLES[n-1]
    kind = 'RESEARCH BRIEF' if n<10 else 'TECHNICAL NOTE'
    scope = 'Selected result from the longer report' if n<10 else 'Methods and results'
    spacing = {13: '1.17', 16: '1.125', 17:'1.105', 18:'1.115', 22:'1.115', 12:'1.13'}.get(n,'1.08')
    compact = r'\fontsize{10.5}{12.55}\selectfont\setlength{\parskip}{4pt}' if n < 10 else ''
    return fr"""\input{{layout.tex}}
\newcommand{{\seriesname}}{{GENESIS LAB\quad / \quad STUDY {ident}}}
\newcommand{{\doctype}}{{{kind}}}
\newcommand{{\sourcefoot}}{{\href{{{url}README.md}}{{Study {ident} · Source and data}}\qquad\href{{{REPO}/blob/main/studies/{ident}/{paper}}}{{Russian report}}\qquad\href{{{REPO}/tree/{REV}}}{{{REV[:7]}}}}}
\linespread{{{spacing}}}\selectfont
\begin{{document}}\opening{compact}
\opentitle{{{title}}}{{Genesis Lab, study {ident}. {scope}.}}
{body}
\record{{\textbf{{Research record.}} {scope}. Internal checks only. \href{{{REPO}/blob/main/README.md\#method-and-tools}}{{Method and tools}} · \href{{{REPO}/blob/main/studies/{ident}/README.md}}{{Study files}} · \href{{{REPO}/blob/main/README.md\#reproduce}}{{Reproduction instructions}} · \href{{https://creativecommons.org/licenses/by/4.0/}}{{CC BY 4.0}}.}}
\end{{document}}
"""


def compile_pdf(name, source, output):
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        shutil.copy(HOME/'layout.tex', d)
        (d/(name+'.tex')).write_text(source, encoding='utf-8')
        for _ in range(2):
            proc = subprocess.run(['xelatex','-halt-on-error','-interaction=nonstopmode','-no-shell-escape',name+'.tex'],
                                  cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if proc.returncode:
                raise RuntimeError(name + '\n' + proc.stdout[-1250:])
        for line in proc.stdout.splitlines():
            if 'Overfull' in line or 'Missing character' in line or 'LaTeX Warning' in line:
                print(name, line,flush=True)
        output.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(d/(name+'.pdf'),output/(name+'.pdf'))
        print(name, 'built',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('studies',nargs='*',type=int,metavar='N')
    parser.add_argument('--out',type=Path,default=HOME)
    parser.add_argument('--jobs',type=int,default=2)
    args = parser.parse_args()
    if any(n<1 or n>23 for n in args.studies):
        parser.error('Study numbers must be in 1–23')
    os.environ.setdefault('SOURCE_DATE_EPOCH','1798761600')
    os.environ.setdefault('FORCE_SOURCE_DATE','1')
    def task(n):
        compile_pdf(f'Genesis-{n:02}',compose(n),args.out)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(task,args.studies or range(1,24)))


if __name__ == '__main__':
    main()
