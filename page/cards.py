"""Two small pictures from the same data: social.png, 1200 by 630, for a link that is shared, and list.svg, 343 wide, for a list of works."""
import subprocess
import words as W
from draw import square
from kit.figures.canvas import Canvas
from kit.source import tool


def social(D):
    N, c, M = D["numbers"], Canvas(1200, "print"), 56; c.h = 630
    c.rect(0, 0, 1200, 630, "surface"); c.text(M, 108, W.TITLE, 66, 600)
    n = c.text(M, 236, str(N["A"]), 104, 600, "alert")
    c.text(M + n + 22, 188, f'of {N["n"]} hand-picked “safe save” functions said “saved”', 32, 600); c.text(M + n + 22, 230, "and left a damaged file when space ran short (Linux, tmpfs)", 32, 600)
    kinds = [g for g in "ABCD" for _ in range(N[g])]; per = 23; gap = 8; s = (1200 - 2 * M - gap * (per - 1)) / per
    for i, k in enumerate(kinds): square(c, M + i % per * (s + gap), 276 + i // per * (s + gap), s, k)
    y = 276 + 3 * (s + gap) + 34; x = M
    for k, t in (("A", "“saved”, file damaged"), ("B", "error, file damaged"), ("C", "“saved”, data dropped"), ("D", "file kept, error")):
        square(c, x, y - 20, 23, k); x += 31; x += c.text(x, y, f"{N[k]} {t}", 21.5, 500) + 20
    c.text(M, 594, W.STATE, 24, 500, "muted"); c.text(1200 - M, 594, "gallowforge.dev", 24, 500, "muted", "end")
    return c


def small(D):
    N, c = D["numbers"], Canvas(343, "web")
    c.text(0, 11, f'{N["n"]} “safe save” functions, picked by hand', 12, color="muted"); y = 20
    kinds = [g for g in "ABCD" for _ in range(N[g])]; per, gap = 23, 3; s = (343 - gap * (per - 1)) / per
    for i, k in enumerate(kinds): square(c, i % per * (s + gap), y + i // per * (s + gap), s, k)
    y += 3 * (s + gap) + 6
    for k, t in (("A", "said “saved” over a damaged file"), ("B", "reported the error, too late"), ("C", "said “saved”, dropped the new data"), ("D", "kept the old file, reported the error")):
        c.line(0, y, 343, y, "line"); w = c.text(0, y + 19, str(N[k]), "big", 600, "alert" if k in "AB" else "ink"); c.text(w + 7, y + 18.4, t, 12, 600); y += 27
    c.line(0, y, 343, y, "line"); c.h = y + 1
    return c


def write(out, work, D, kit):
    s, n = social(D), small(D); assert not s.problems() + n.problems(), s.problems() + n.problems()
    (work / "social.svg").write_text(s.svg()); (work / "social.typ").write_text('#set page(width: 1200pt, height: 630pt, margin: 0pt)\n#image("social.svg", width: 1200pt)')
    subprocess.run([tool("typst"), "compile", "--ignore-system-fonts", "--font-path", str(kit / "fonts/print"), "--ppi", "72", str(work / "social.typ"), str(out / "social.png")], check=True)
    (out / "list.svg").write_text(n.svg(' class="n"') + "\n")
