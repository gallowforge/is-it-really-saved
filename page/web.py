"""The web page: the same chart, drawn in the colours of the page, the table by language, and a record for every function that has a name here. Nothing is fetched."""
import base64, html, re
from urllib.parse import quote
import words as W
from draw import SHORT, draw, legend, square
from kit import render
from kit.figures import theme as T
from kit.figures.canvas import Canvas
esc = lambda s: html.escape(s, quote=False)
HEAD = ("Language", "Functions", "“Saved” over a\ndamaged file", "Error, old\nfile damaged", "“Saved”, new\ndata dropped", "Old file kept,\nerror reported")
def table(D): return [[l["name"], *(str(l[k]) for k in ("n", "A", "B", "C", "D"))] for l in D["languages"]] + [["All", *(str(D["numbers"][k]) for k in ("n", "A", "B", "C", "D"))]]
CSS = """
.post-head { padding-bottom: 26px; } .post-head h1 { margin-top: 18px; }
.sub { margin-top: 14px; color: var(--ink); font-size: clamp(19px, 2vw, 25px); font-weight: 500; line-height: 1.35; max-width: 36em; text-wrap: balance; }
.dated { margin-top: 18px; color: var(--muted); font-size: 14px; } .credit { margin-top: 14px; max-width: 76ch; }
.credit a, .notes a, .rec a { color: var(--ink); text-decoration: underline; text-underline-offset: 3px; text-decoration-color: var(--line-3); }
.sheet { padding-top: 22px; } .sheet svg { display: block; width: 100%; height: auto; } .sheet > svg.n { display: none; }
.keys { display: flex; flex-wrap: wrap; gap: 6px 22px; margin: 18px 0 0; padding: 0; list-style: none; color: var(--ink); font-size: 14px; } .keys li { display: flex; align-items: center; gap: 8px; } .keys svg { flex: none; width: auto; height: 14px; }
.how { margin-top: 10px; font-size: 14px; max-width: 86ch; }
.notes { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 26px 40px; padding-top: 40px; font-size: 15.5px; } .notes h2 { font-size: 15.5px; font-weight: 600; color: var(--ink); margin: 0 0 6px; letter-spacing: 0; } .notes a { overflow-wrap: anywhere; }
.recs { padding-top: 54px; } .recs h2 { font-size: 22px; font-weight: 600; letter-spacing: -.015em; color: var(--ink); margin: 0 0 6px; } .recs h2 + p { margin-bottom: 18px; font-size: 15px; max-width: 76ch; } .recs h2 ~ h2 { margin-top: 44px; }
.r { border-top: 1px solid var(--line-2); } .r:last-of-type { border-bottom: 1px solid var(--line-2); }
.r summary { list-style: none; cursor: pointer; padding: 9px 0; display: grid; grid-template-columns: 14px minmax(250px, 1.1fr) minmax(0, 2fr); column-gap: 14px; align-items: center; } .r summary::-webkit-details-marker { display: none; }
.r summary:hover, .r[open] summary { background: var(--tint); box-shadow: -12px 0 0 var(--tint), 12px 0 0 var(--tint); }
.r summary svg { width: 14px; height: 14px; } .r summary b { color: var(--ink); font-weight: 600; font-size: 15px; } .r summary small { color: var(--muted); font-size: 13.5px; margin-left: 7px; }
.lang { padding-top: 44px; } .lang h2 { font-size: 22px; font-weight: 600; letter-spacing: -.015em; color: var(--ink); margin: 0 0 14px; } .lang table { width: 100%; border-collapse: collapse; font-size: 15px; color: var(--ink); font-variant-numeric: tabular-nums; }
.lang th, .lang td { padding: 9px 0 9px 14px; text-align: right; border-bottom: 1px solid var(--line-2); vertical-align: bottom; } .lang th:first-child { text-align: left; padding-left: 0; } .lang thead th { color: var(--muted); font-weight: 500; font-size: 14px; } .lang tbody th { font-weight: 600; color: var(--ink); } .lang thead svg { display: none; } .lang tr:last-child > * { font-weight: 600; border-bottom: 0; border-top: 1px solid var(--ink); }
.notes code { font: 400 13px/1.5 var(--mono); font-feature-settings: "calt" 0; color: var(--ink); overflow-wrap: anywhere; }
.r code { font: 400 13px/1.5 var(--mono); font-feature-settings: "calt" 0; color: var(--ink); overflow-wrap: anywhere; } .r summary code + code { margin-left: 14px; }
.rec { padding: 6px 0 22px 28px; font-size: 14px; } .rec table { width: 100%; border-collapse: collapse; } .rec th { text-align: left; font-weight: 500; color: var(--muted); }
.rec th, .rec td { padding: 7px 16px 7px 0; border-bottom: 1px solid var(--line); vertical-align: top; } .rec td { color: var(--ink); } .rec td.hot { color: var(--k-alert); font-weight: 600; } .rec p { margin-top: 12px; }
.top nav a.cta { white-space: nowrap; }
@media (max-width: 860px) { .sheet > svg.w { display: none; } .sheet > svg.n { display: block; max-width: 520px; margin: 0 auto; } .r summary { grid-template-columns: 14px minmax(0, 1fr); row-gap: 3px; } .r summary > span:last-child { grid-column: 2; } .r summary code { display: block; } .r summary code + code { margin-left: 0; } }
@media (max-width: 620px) { .lang table { font-size: 14px; } .lang th, .lang td { padding-left: 8px; } .lang thead svg { display: inline-block; width: 15px; height: 15px; } .lang thead span { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); } .brand-role { display: none; } .rec { padding-left: 0; } .rec thead { display: none; } .rec tr { display: block; padding: 9px 0; border-bottom: 1px solid var(--line); } .rec td { display: block; padding: 1px 0; border: 0; } }
"""
def link(t): return re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\{\{(\w+)\|(.*?)\}\}", lambda m: f'<a href="{W.LINKS[m[1]]}">{m[2]}</a>', esc(t)))
AFTER = {"old": "old file whole", "new": "new file whole", "cut": "file cut", "empty": "file empty"}; COND = {"room": "Enough room", **{k: v[0] for k, v in W.CONDITIONS.items()}}


def write(out, D, sub, about, credit, notes, kit, alt):
    N = D["numbers"]
    def tile(g): q = Canvas(14, "web"); q.h = 14; square(q, 0, 0, 14, g); return q.svg(' aria-hidden="true"')
    def rec(f):
        ways = list(dict.fromkeys(r["way"] for r in f["runs"])); rows = ""
        for w in ways:
            for c in COND:
                g = [[r for r in f["runs"] if (r["way"], r["condition"], r["tests"]) == (w, c, t)] for t in (1, 2)]; a = {(r["after"], r["said"]) for x in g for r in x}; assert len(a) == 1, (f["name"], w, c, a); after, said = a.pop()
                rows += f'<tr><td>{esc(COND[c])}{f", {esc(w)}" if w else ""}</td><td{" class=hot" if after in ("cut", "empty") else ""}>{AFTER[after]}</td><td>{esc({"success": "“saved”", "error": "error"}.get(said, said))}</td><td>{sum(r["n"] for r in g[0])} + {sum(r["n"] for r in g[1])} runs</td></tr>'
        own = f["reported"] == W.OWN_REPORT
        note = "" if not f["reported"] else f'<p>The author reported this: <a href="{W.OWN_REPORT}">pull request {W.OWN_REPORT.rsplit("/", 1)[1]}</a>.</p>' if own else f'<p>The project has a <a href="{f["reported"]}">public report</a> of this.</p>'
        return (f'<details class="r"><summary>{tile(f["group"])}<span><b>{esc(f["name"])}</b><small>{esc(f["version"])}</small></span><span>{esc(f["language"])}</span></summary>'
                f'<div class="rec"><table><thead><tr><th scope="col">Condition</th><th scope="col">The file afterwards</th><th scope="col">What the call said</th><th scope="col">First + second tests</th></tr></thead><tbody>{rows}</tbody></table>{note}</div></details>')
    keys = "".join(f'<li>{q.svg(" aria-hidden=\"true\"")}{esc(w)}</li>' for q, w in legend())
    lines = "".join(f'<tr><th scope="row">{esc(r[0])}</th>' + "".join(f'<td>{v}</td>' for v in r[1:]) + "</tr>" for r in table(D))
    lang = f'<section class="wrap lang" aria-label="By language"><h2>By language</h2><table><thead><tr>{"".join(f"<th scope=col>{esc(h).replace(chr(10), "<br>")}</th>" for h in HEAD[:2])}{"".join(f"<th scope=col>{tile(g)}<span>{esc(h).replace(chr(10), "<br>")}</span></th>" for g, h in zip("ABCD", HEAD[2:]))}</tr></thead><tbody>{lines}</tbody></table></section>'
    body = (f'<header class="wrap post-head"><p class="sect-no">Reference chart</p><h1>{W.TITLE}</h1><p class="sub">{esc(sub)}</p><p class="dated"><time datetime="{W.DATE}">{W.DATE_LONG}</time> · {W.VERSION}</p><p class="credit">{link(credit[1])}</p></header>'
            f'<section class="wrap" aria-label="The chart"><div class="sheet" role="img" aria-label="{html.escape(alt)} The functions are listed below.">{draw(D, True).svg(" class=\"w\"")}{draw(D, False).svg(" class=\"n\"")}</div><ul class="keys">{keys}</ul><p class="how">{esc(W.READ)}</p></section>{lang}'
            f'<section class="wrap notes" aria-label="Notes">' + "".join(f"<div><h2>{h}</h2><p>{link(t)}</p></div>" for h, t in notes) + "</section>"
            f'<section class="wrap recs" aria-label="The records"><h2>The {N["named"]} functions with a name here</h2><p>Open a row for every condition and the number of runs. The other {N["held"]} are not named yet.</p>{"".join(rec(f) for f in D["functions"])}</section>')
    t = (kit / "templates/paper.html").read_text(); top, rest = t.split('<main id="main">'); page = top + '<main id="main">' + body + "</main>" + rest.split("</main>")[1]
    face = lambda f: base64.b64encode((kit / "fonts/web" / f).read_bytes()).decode()
    fonts = "".join(f'@font-face{{font-family:"{n}";font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{face(f)}) format("woff2")}}' for n, w, f in (("Geist", "100 900", "geist.woff2"), ("JetBrains Mono", "400 500", "jetbrains-mono.woff2")))
    light = re.search(r'light = \((.*?)\+ T\.css_tokens\(T\.WEB_LIGHT\)\)', (kit / "kit/render.py").read_text(), re.S)[1]; light = "".join(re.findall(r'"([^"]*)"', light)) + T.css_tokens(T.WEB_LIGHT)
    css = (kit / "templates/paper.css").read_text().replace("/*DARK*/", T.css_tokens(T.DARK)).replace("/*LIGHTPAGE*/", light) + CSS
    js = (kit / "templates/paper.js").read_text().split("  // A small label beside a mark")[0] + "})();"
    keep = {"TITLE": W.TITLE, "AUTHOR": "Ali Husain", "LEDE": esc(about), "HOME": "https://gallowforge.dev/", "ROLE": "Software engineer and product designer", "ROBOTS": "", "SOCIAL": "", "FAVICON": quote(render.FAVICON), "FONTS": fonts, "CSS": css,
            "STATUS": f'<div class="status"><p class="wrap" role="note"><i aria-hidden="true"></i><b>{W.STATE}</b></p></div>', "PDF": W.SLUG + ".pdf", "FOOT": f"Ali Husain · Gallowforge · {W.DATE_LONG}", "JS": js}
    page = re.sub(r"\$([A-Z]+)\$", lambda k: keep[k[1]], page).replace('<div class="read" aria-hidden="true"><i></i></div>', "")
    (out / "index.html").write_text(page)
