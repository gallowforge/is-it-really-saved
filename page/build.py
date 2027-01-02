"""The page, from data/chart.json: page/build [--data FILE] [--out FOLDER]. One sheet for print and one web page. The counts come from chart.json; the sizes in bytes and the 10 separate faults are typed in words.py."""
import argparse, json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; KIT = Path(os.environ["PAPER_KIT"]); sys.path[:0] = [str(KIT), str(HERE)]
import cards, web, words as W
from draw import draw, legend
from kit.source import tool
ap = argparse.ArgumentParser(); ap.add_argument("--data", default=str(HERE.parent / "data/chart.json")); ap.add_argument("--out", default=str(HERE / "public")); a = ap.parse_args()
OUT = Path(a.out); OUT.mkdir(parents=True, exist_ok=True); work = HERE / "work"; work.mkdir(exist_ok=True)
D = json.loads(Path(a.data).read_text()); N = D["numbers"]
assert N["damaged_by_kill_A"] == 0 and N["tested_once"] == N["tested_once_kept"] and N["recipes"] == N["recipes_kept"] + 1 and N["C"] == 1, "the words no longer fit"
word = {2: "two", 3: "three", 7: "seven", 8: "eight", 6: "six"}; V = {k: f"{v:,}" if isinstance(v, int) else v for k, v in N.items()} | {"faults": W.FAULTS, "held_D": word[N["held_by"]["D"]], "held_A": N["held_by"]["A"], "named_A": word[N["A"] - N["held_by"]["A"]].capitalize(), "large": word[N["needs_a_larger_write"]].capitalize(), "most": N["A"] - N["damaged_with_nothing_free"],
     "recipes_kept": word[N["recipes_kept"]], "damaged_by_kill": word[N["damaged_by_kill"]], "tested_once": word[N["tested_once"]].capitalize()}
def fill(t): return re.sub(r"\x01(.*?)\x02", r"{{\1}}", t.replace("{{", "\x01").replace("}}", "\x02").format(**V))
SUB, ABOUT, CREDIT, NOTES = fill(W.SUB), fill(W.ABOUT), (W.CREDIT[0], fill(W.CREDIT[1])), [(h, fill(t)) for h, t in W.NOTES]
bare = lambda t: re.sub(r"\{\{\w+\|(.*?)\}\}", r"\1", t); plainly = " ".join([W.TITLE, SUB, *(f"{h} {bare(t)}" for h, t in [CREDIT, *NOTES])]); count = len(plainly.split()); print(count, "words"); assert count <= W.LIMIT, count
(work / "words.txt").write_text(plainly + "\n")
def typ(t):
    code = []; t = re.sub(r"`([^`]+)`", lambda m: code.append(m[1]) or f"\x03{len(code) - 1}\x04", t)
    t = re.sub(r"([#$@<>\\*_])", r"\\\1", t); t = re.sub("\x03(\\d+)\x04", lambda m: f'#text(font: "JetBrains Mono", size: .88em, fill: rgb("#0b0e13"), {json.dumps(code[int(m[1])])})', t)
    return re.sub(r"\{\{(\w+)\|(.*?)\}\}", lambda m: f'#link("{W.LINKS[m[1]]}")[#underline(offset: 1.5pt, stroke: .4pt)[{m[2]}]]', t).replace("]];", "]]\\;")
c = draw(D, True, "print"); (work / "chart.svg").write_text(c.svg()); alt = ABOUT if ABOUT.startswith(SUB) else SUB
alt = fill(W.ABOUT) + fill(" {C} dropped the new data without a word.")
keys = []
for i, (q, words) in enumerate(legend("print")): (work / f"key{i}.svg").write_text(q.svg()); keys.append(f'#box(baseline: 1.5pt, image("key{i}.svg", height: 8.4pt)) #h(1pt) {words}')
block = lambda n: f'#block(breakable: false, below: 5.6pt)[#text(weight: 600, fill: rgb("#0b0e13"))[{n[0]}.] {typ(n[1])}]'
head = [h.replace("\n", " ") for h in web.HEAD]; lines = web.table(D); cells = ", ".join(f"[#text(weight: {600 if i == 0 or r[0] == 'All' else 400}, fill: rgb(\"#0b0e13\"))[{v}]]" for r in lines for i, v in enumerate(r))
M, PW = 30, 595.28; y, m, d = map(int, W.DATE.split("-"))
(work / "sheet.typ").write_text(f'''#set document(title: {json.dumps(W.TITLE)}, author: "Ali Husain", description: {json.dumps(alt)}, date: datetime(year: {y}, month: {m}, day: {d}))
#set page(paper: "a4", margin: (x: {M}pt, top: 18pt, bottom: 16pt))
#set text(font: "Geist", size: 7.5pt, fill: rgb("#36404d"), lang: "en", hyphenate: false)
#set par(leading: 3.2pt, spacing: 4.6pt, justify: false)
#show link: set text(fill: rgb("#0b0e13"))
#block(below: 8pt, {{text(size: 22pt, weight: 600, fill: rgb("#0b0e13"), tracking: -0.028em)[#title[#text(size: 22pt, weight: 600)[{W.TITLE}]]]}})
#block(below: 7pt, text(size: 11pt, weight: 500, fill: rgb("#0b0e13"))[{typ(SUB)}])
#block(below: 9pt)[{typ(CREDIT[1])}]
#image("chart.svg", width: 100%, alt: {json.dumps(alt)})
#v(1pt)
#block(below: 3.5pt)[{" #h(9pt) ".join(keys)}]
#block(below: 7pt)[{typ(W.READ)}]
#block(below: 6.5pt, grid(columns: (2fr, 1fr), column-gutter: 15pt, table(columns: (2.35fr, .85fr, 1.15fr, 1.35fr, 1.05fr, 1.15fr), column-gutter: 7pt, stroke: (x, y) => (top: if y < 2 {{ .5pt + rgb("#0b0e13") }} else {{ .3pt + rgb("#d5dae1") }}), inset: (x: 0pt, y: 2pt), align: (x, y) => if x == 0 {{ left }} else {{ right }}, table.header({", ".join(f"[{h}]" for h in head)}), {cells}), [{" ".join(block(NOTES[i]) for i in W.BESIDE)}]))
#grid(columns: (1fr, 1fr, 1fr), column-gutter: 15pt, {", ".join("[" + " ".join(block(NOTES[i]) for i in col) + "]" for col in W.COLUMNS)})
#place(bottom, text(size: 7.2pt, fill: rgb("#5a6370"))[Ali Husain · gallowforge.dev · {W.DATE_LONG} · {W.STATE} · {W.VERSION}])
''')
pdf = OUT / f"{W.SLUG}.pdf"
subprocess.run([tool("typst"), "compile", "--ignore-system-fonts", "--font-path", str(KIT / "fonts/print"), "--creation-timestamp", "1798502400", str(work / "sheet.typ"), str(pdf)], check=True)
from pypdf import PdfReader
pages = len(PdfReader(pdf).pages); print("pages", pages, "chart height", round(c.h * (PW - 2 * M) / c.w), "pt")
cards.write(OUT, work, D, KIT); web.write(OUT, D, SUB, ABOUT, CREDIT, NOTES, KIT, alt); assert pages == 1, "the sheet is longer than one page"
