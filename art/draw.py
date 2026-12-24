# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.60.1", "brotli==1.1.0", "uharfbuzz==0.51.1"]
# ///
"""Draws the pictures and writes readme.md:  uv run art/draw.py

art/online.json says which new versions people can open: write "online" and run this again.
La Cuadra never had an address, so write its https address there. Then it gets a sheet.
uv run art/draw.py --all-online --to <folder>  shows the page of the day after publishing.
"""
import argparse
import json
import math
import random
import shutil
from html import escape
from pathlib import Path

from paper import Face, sheet

HERE = Path(__file__).parent
DISPLAY = Face(HERE / "fonts/display.woff2")
BOLD = Face(HERE / "fonts/text.woff2", wght=700)
PLAIN = Face(HERE / "fonts/text.woff2", wght=450)

CREAM, INK = "#f6eedc", "#1f1a15"
CIELO, MARINO, HUESO, SALVIA, OCRE, NOCHE, TEJA = (
    "#b9d0d3", "#1b3a50", "#efe5cf", "#2c4f49", "#d79f42", "#20303d", "#983f25")
THEMES = {
    "light": {"ground": "#d8bd93", "ink": INK, "fibre": "#f7eeda"},
    "dark": {"ground": "#1c2c38", "ink": "#f3e9d5", "fibre": "#cfc4ab"},
}
PORTFOLIO = "https://lguillermoangaritag.github.io/portfolio/"
EMAIL = "guillermo.angarita.gutierrez@gmail.com"  # the address that the portfolio already shows


def rect(x, y, w, h, fill):
    return f'<path fill="{fill}" d="M{x:.1f} {y:.1f}h{w:.1f}v{h:.1f}h{-w:.1f}z"/>'


def dot(x, y, r, fill):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}"/>'


# The scenes. Each one fills any box, so the same scene is a sheet, or a strip in the pile.

def street(x, y, w, h):
    """La Cuadra: 24 real rents near Cedritos, in millions of pesos. One home of 4.8 is over the fair range."""
    rents = [3.2, 2.7, 3.5, 2.6, 3.6, 3.05, 2.9, 3.5, 3.2, 3.9, 2.85, 3.4,
             1.9, 2.2, 2.65, 2.75, 4.5, 2.65, 3.1, 3.5, 2.95, 4.2, 3.05, 4.9]
    floor, unit = y + h * 0.9, h * 0.158
    wide = max(46, h * 0.15)
    red = wide * 1.9
    middle = x + w / 2
    out = [rect(x, y, w, h, CIELO), rect(x, floor - 3.91 * unit, w, (3.91 - 2.26) * unit, "#f4dc9b")]

    def house(left, rent, width, fill, glass):
        top = floor - rent * unit
        out.append(rect(left, top, width, floor - top + 2, fill))
        across = max(2, int((width - 8) / 19))
        gap = (width - across * 9) / (across + 1)
        rows = int((floor - top - 26) / 25)
        out.append(f'<path fill="{glass}" d="' + "".join(
            f"M{left + gap + c * (9 + gap):.1f} {top + 18 + r * 25:.1f}h9v12h-9z"
            for r in range(rows) for c in range(across)) + '"/>')

    count = math.ceil((w - red) / 2 / wide) + 1
    for i in range(count):
        for side, k in ((-1, i), (1, i + 12)):
            left = middle + side * red / 2 + (i * wide if side > 0 else -(i + 1) * wide)
            house(left, rents[k % 24], wide, ("#8a9ca3", "#73878d", "#98a8ac")[(i * 5 + side) % 3], "#566a71")
    left, top = middle - red / 2, floor - 4.8 * unit
    out.append(f'<path fill="#a83029" d="M{left:.1f} {top + 1:.1f}L{middle:.1f} {top - wide * .36:.1f}L{left + red:.1f} {top + 1:.1f}z"/>')
    house(left, 4.8, red, "#a83029", "#f4dc9b")
    out.append(rect(x, floor, w, y + h - floor, "#293845"))
    return "".join(out)


def letter(x, y, w, h):
    """Dictaria: what people said goes into an envelope as notes."""
    size = min(w * 1.3, h * 1.05) if h > w * 1.4 else min(w * 0.86, h * 0.94, 430)
    cx, top = x + w / 2, y + h * 0.5 - size * 0.42
    paper, back, front = size * 0.8, size * 0.36, size * 0.52
    foot = top + back + front
    left = cx - size / 2
    out = [rect(x, y, w, h, MARINO), rect(left, top + back, size, front, "#1d3f9e")]
    out.append(f'<g transform="rotate(-1.4 {cx:.1f} {top + back:.1f})">')
    out.append(rect(cx - paper / 2, top, paper, back + front * 0.7, "#fbf6ea"))
    for i, length in enumerate((0.42, 0.74, 0.6, 0.7)):
        line = top + size * (0.07 + i * 0.1)
        if i:
            out.append(rect(cx - paper * 0.4, line - size * 0.014, size * 0.05, size * 0.05, SALVIA if i < 3 else TEJA))
        out.append(rect(cx - paper * (0.4 if not i else 0.29), line, paper * length, size * (0.03 if not i else 0.022), INK if not i else "#8d8778"))
    out.append("</g>")
    out.append(f'<path fill="#2b54c8" d="M{left:.1f} {top + back:.1f}L{cx:.1f} {top + back + front * .58:.1f}L{left + size:.1f} {top + back:.1f}V{foot:.1f}H{left:.1f}z"/>')
    out.append(f'<path fill="#2448b4" d="M{left:.1f} {foot:.1f}L{cx - size * .09:.1f} {top + back + front * .5:.1f}L{cx:.1f} {top + back + front * .58:.1f}L{cx + size * .09:.1f} {top + back + front * .5:.1f}L{left + size:.1f} {foot:.1f}z"/>')
    return "".join(out)


def lines(x, y, w, h):
    """Flow Atelier: one line splits into two, joins again and stops at a person."""
    tall = h > w * 1.4
    long, across = (h, w) if tall else (w, h)

    def at(u, v):
        return (x + across * (0.5 + v), y + long * u) if tall else (x + long * u, y + across * (0.5 + v))

    def path(*points):
        return "M" + " ".join(("C" if i == 1 else "") + f"{px:.1f} {py:.1f}" for i, (px, py) in enumerate(points))

    fat = max(9, across * 0.04)
    line = f'fill="none" stroke-width="{fat:.1f}" stroke-linecap="butt"'
    out = [rect(x, y, w, h, NOCHE)]
    spread = 0.25
    rest = f'<path {line} stroke="#5d7180" d="{path(at(.78, 0), at(.85, 0), at(.95, 0), at(1.02, 0))}"/>'
    out.append(rest)
    ways = [at(-0.02, 0), at(.16, 0)]
    out.append(f'<path {line} stroke="{CREAM}" d="M{ways[0][0]:.1f} {ways[0][1]:.1f}L{ways[1][0]:.1f} {ways[1][1]:.1f}"/>')
    for v in (-spread, 0, spread):
        a = path(at(.155, 0), at(.27, 0), at(.24, v), at(.36, v))
        b = path(at(.54, v), at(.66, v), at(.63, 0), at(.78, 0))
        out.append(f'<path {line} stroke="{CREAM}" d="{a}L{at(.545, v)[0]:.1f} {at(.545, v)[1]:.1f}{b}"/>')
        out.append(dot(*at(.45, v), fat * 1.55, CREAM) + dot(*at(.45, v), fat * 0.85, SALVIA))
    out.append(dot(*at(.16, 0), fat * 1.55, CREAM) + dot(*at(.16, 0), fat * 0.85, SALVIA))
    out.append(dot(*at(.79, 0), fat * 2.9, OCRE))
    px, py = at(.79, 0)
    out.append(rect(px - fat * 1.05, py - fat * 1.1, fat * 0.75, fat * 2.2, NOCHE) + rect(px + fat * 0.3, py - fat * 1.1, fat * 0.75, fat * 2.2, NOCHE))
    return "".join(out)


def neck(x, y, w, h):
    """Chord Changes: the neck of a guitar with a G chord."""
    tall = h > w * 1.4
    out = [rect(x, y, w, h, "#4a281e")]
    fret = w / 4.2 if tall else max(118, w / 4.1)
    nut = 14 if tall else 26
    first = x + nut
    for i in range(1, int(w / fret) + 2):
        out.append(rect(first + i * fret, y, 5, h, "#b79d85"))
    out.append(rect(x, y, nut, h, CREAM))
    y, h = y + h * 0.04, h * 0.92
    gap = h / 6
    for i in range(6):
        thick = 3 + i * 1.1
        out.append(rect(x, y + gap * (i + 0.5) - thick / 2, w, thick, "#efe0c8"))
    r = min(gap * 0.36, fret * 0.36)
    for string, place in ((0, 3), (4, 2), (5, 3)):
        out.append(dot(first + fret * (place - 0.48), y + gap * (string + 0.5), r, "#e5b454"))
    return "".join(out)


def farm(x, y, w, h):
    """Day Conductor: a guayacan in flower for the finished task, small plants for the others."""
    r = random.Random(12)
    out = [rect(x, y, w, h, CIELO)]
    for level, high, fill, seed in ((0.42, 0.10, "#86a9a6", 1), (0.53, 0.08, "#5b877b", 2), (0.66, 0.05, "#4c7a4d", 3)):
        s = random.Random(seed)
        a, b = s.uniform(0, 6), s.uniform(0, 6)
        points = []
        for i in range(61):
            u = i / 60 * max(1, w / h) * 2.2
            up = math.sin(u * 1.7 + a) * 0.6 + math.sin(u * 3.9 + b) * 0.3 + s.uniform(-.05, .05)
            points.append(f"{x + w * i / 60:.1f} {y + h * (level - high * up):.1f}")
        out.append(f'<path fill="{fill}" d="M{x} {y + h}L' + "L".join(points) + f'V{y + h}z"/>')

    def blob(cx, cy, size, fill):
        turn = r.uniform(0, 6)
        points = []
        for k in range(18):
            far = size * r.uniform(0.86, 1.08)
            points.append(f"{cx + math.cos(turn + k * math.tau / 18) * far:.1f} {cy + math.sin(turn + k * math.tau / 18) * far * .86:.1f}")
        out.append(f'<path fill="{fill}" d="M' + "L".join(points) + 'z"/>')

    tree = min(h * 0.3, w * 0.36)
    tx, ground = x + w * (0.5 if w < h * 1.3 else 0.36), y + h * 0.87
    out.append(f'<ellipse cx="{tx:.1f}" cy="{ground:.1f}" rx="{tree * 1.05:.1f}" ry="{tree * .1:.1f}" fill="#3c6440"/>')
    mid = ground - tree * 1.35
    out.append(f'<path fill="#5a3826" d="M{tx - tree * .13:.1f} {ground:.1f}L{tx - tree * .07:.1f} {ground - tree * .7:.1f}L{tx - tree * .6:.1f} {mid:.1f}L{tx - tree * .48:.1f} {mid - tree * .06:.1f}L{tx:.1f} {ground - tree * .85:.1f}L{tx + tree * .5:.1f} {mid - tree * .1:.1f}L{tx + tree * .62:.1f} {mid:.1f}L{tx + tree * .08:.1f} {ground - tree * .66:.1f}L{tx + tree * .14:.1f} {ground:.1f}z"/>')
    for u, v, size, fill in ((-.62, .02, .4, "#c98a1f"), (.62, .04, .4, "#c98a1f"), (0, .1, .46, "#c98a1f"), (-.36, -.34, .46, "#e0a52c"),
                             (.4, -.32, .47, "#e0a52c"), (.02, -.6, .42, "#e0a52c"), (-.7, -.12, .27, "#f0c24b"), (-.2, -.48, .3, "#f0c24b"),
                             (.22, -.16, .27, "#f0c24b"), (.62, -.34, .22, "#f0c24b"), (.1, -.82, .16, "#f0c24b")):
        blob(tx + u * tree, mid + v * tree, size * tree, fill)
    for u, v in ((-.95, .03), (-.5, .09), (.5, .08), (.85, .02), (.15, .1)):
        blob(tx + u * tree, ground + v * tree, tree * .045, "#f0c24b")
    if w >= h * 1.3:
        for px, bloom in ((0.66, "#8f6bb0"), (0.8, "#d77f94"), (0.93, "#e9dcc0")):
            s = tree * 0.34
            cx = x + w * px
            out.append(f'<path fill="#2f5636" d="M{cx - 3:.1f} {ground:.1f}V{ground - s:.1f}h6V{ground:.1f}zM{cx:.1f} {ground - s * .3:.1f}q{-s * .7:.1f} {-s * .1:.1f} {-s * .75:.1f} {-s * .55:.1f}q{s * .65:.1f} 0 {s * .75:.1f} {s * .55:.1f}zM{cx:.1f} {ground - s * .45:.1f}q{s * .7:.1f} {-s * .1:.1f} {s * .75:.1f} {-s * .55:.1f}q{-s * .65:.1f} 0 {-s * .75:.1f} {s * .55:.1f}z"/>')
            blob(cx, ground - s * 1.1, s * .2, bloom)
    return "".join(out)


def labels(x, y, w, h):
    """AnnoLabel: things on a table. An agent drew the outlines and the numbers."""
    tall = h > w * 1.4
    out = [rect(x, y, w, h, "#ece0c6")]
    size = min(w * 0.3, h * 0.125) if tall else min(h * 0.24, w * 0.122)
    spots = [(.5, .17), (.5, .5), (.5, .83)] if tall else [(.21, .32), (.52, .67), (.81, .33)]
    red = "#b3392b"
    for i, (u, v) in enumerate(spots):
        cx, cy = x + w * u, y + h * v
        if i == 0:
            shape = f"M{cx - size:.1f} {cy + size * .55:.1f}C{cx - size * .9:.1f} {cy - size * .7:.1f} {cx + size * .3:.1f} {cy - size * .9:.1f} {cx + size:.1f} {cy - size * .6:.1f}C{cx + size * .9:.1f} {cy + size * .4:.1f} {cx:.1f} {cy + size:.1f} {cx - size:.1f} {cy + size * .55:.1f}z"
            out.append(f'<path fill="#5b8a57" d="{shape}"/><path stroke="#2f5636" stroke-width="{size * .05:.1f}" fill="none" d="M{cx - size:.1f} {cy + size * .55:.1f}Q{cx:.1f} {cy + size * .1:.1f} {cx + size * .8:.1f} {cy - size * .5:.1f}"/>')
        elif i == 1:
            points = [(-1, .15), (-.7, -.5), (-.05, -.72), (.65, -.5), (1, .05), (.72, .6), (-.1, .74), (-.75, .58)]
            shape = "M" + "L".join(f"{cx + a * size:.1f} {cy + b * size:.1f}" for a, b in points) + "z"
            out.append(f'<path fill="#8a9ca3" d="{shape}"/><path fill="#a3b2b6" d="M{cx - size * .7:.1f} {cy - size * .5:.1f}L{cx - size * .05:.1f} {cy - size * .72:.1f}L{cx + size * .65:.1f} {cy - size * .5:.1f}L{cx - size * .1:.1f} {cy - size * .2:.1f}z"/>')
        else:
            out.append(dot(cx, cy, size * .72, "#983f25") + dot(cx - size * .2, cy - size * .24, size * .16, "#c96a4c"))
        high = size * (.95 if i != 2 else .88)
        wide = size * (1.18 if i != 2 else .88)
        out.append(f'<rect x="{cx - wide:.1f}" y="{cy - high:.1f}" width="{wide * 2:.1f}" height="{high * 2:.1f}" fill="none" stroke="{red}" stroke-width="{max(3, size * .05):.1f}"/>')
        out.append(rect(cx - wide - 1.5, cy - high - 1.5, size * .46, size * .52, red))
        out.append(BOLD.draw(str(i + 1), cx - wide + size * .215, cy - high + size * .38, size * .4, "#fff8ea", "middle"))
    return "".join(out)


# The products with a sheet. The first four that people can open are on the page, AI and ML first.
SHEETS = [
    {"id": "flow-atelier", "name": "Flow Atelier", "scene": lines, "back": NOCHE, "paper": NOCHE, "ink": CREAM,
     "wide": ["Agents run in", "your order, and wait", "for your yes."], "narrow": ["Agents run in", "your order, and wait", "for your yes."],
     "url": "https://github.com/Andesprit/flow-atelier",
     "alt": "One line splits into three, joins again and stops at a yellow pause sign.",
     "line": "Async engine for reproducible agent workflows, with human review gates. Python, Apache-2.0."},
    {"id": "la-cuadra", "name": "La Cuadra", "scene": street, "back": CIELO, "paper": CIELO, "ink": "#16262f", "needs": True,
     "wide": ["Is this rent fair?", "Your home is", "the red building."], "narrow": ["Is this rent fair?", "Your home is", "the red building."],
     "url": "https://github.com/LGuillermoAngaritaG/scraping_listings",
     "alt": "A street of grey buildings, one for each real listing. The red one stands above the band of fair prices.",
     "line": "Real rental listings from Bogotá, and a range for your home, not one number. Python, machine learning."},
    {"id": "annolabel", "name": "AnnoLabel", "scene": labels, "back": "#ece0c6", "paper": OCRE, "ink": "#2a1b14",
     "wide": ["Your agent labels", "the photos.", "You check them."], "narrow": ["Your agent labels", "the photos.", "You check them."],
     "url": "https://annolabel.andesprit.com/",
     "alt": "A leaf, a stone and a red berry, each in a numbered box.",
     "line": "Validate and review image annotations, then export to COCO. Python, MIT, [on PyPI](https://pypi.org/project/annolabel/)."},
    {"id": "dictaria", "app": True, "name": "Dictaria", "scene": letter, "back": MARINO, "paper": MARINO, "ink": CREAM,
     "wide": ["Private meeting", "notes, made on", "your computer."], "narrow": ["Private meeting", "notes, made on", "your computer."],
     "url": "https://dictaria.andesprit.com/",
     "alt": "A sheet of meeting notes comes out of a blue envelope.",
     "line": "Meeting coach with live transcription and notes. Local, unless you choose the cloud. Web, macOS, Windows preview."},
    {"id": "chord-changes", "app": True, "name": "Chord Changes", "scene": neck, "back": "#4a281e", "paper": TEJA, "ink": "#f9efdc",
     "wide": ["Guitar practice", "that listens", "to you."], "narrow": ["Guitar practice", "that listens to you."],
     "url": "https://chord-changes.andesprit.com/",
     "alt": "The neck of a guitar with three yellow dots: a G chord.",
     "line": "Play your own guitar or ukulele, and the app hears which notes were right. In the browser."},
]

# The rest: name, address, what people can use today, and the sentence for the new version.
CODE = [
    ("self-hosted-research", "On-Premise Deep Researcher", "https://github.com/LGuillermoAngaritaG/on_premise_deep_researcher", "Planner, researcher and writer agents. FastAPI, pydantic-ai, MCP, Postgres.", "Reports where every sentence shows its source, on your own computer. Python, pydantic-ai."),
    ("quire-writer", "Quire Writer", "https://quire-writer.andesprit.com/", "Write in Typst, LaTeX, Quarto or Markdown. Every agent edit waits for your review. TypeScript, GPL-3.0.", "Your agent corrects the text in red, like an editor. You decide. TypeScript, GPL-3.0."),
    ("simple-backtest", "Simple Backtest", "https://github.com/Andesprit/simple-backtest", "Simulate and compare trading strategies. Python, time series, MIT.", "It tells you when your profit is probably luck. Python, time series, MIT."),
    ("audio-whisperer", "Audio Whisperer", "https://audio-whisperer.andesprit.com/", "Text to speech that runs in your browser. GPL-3.0.", "A novel becomes an audiobook, in your browser. GPL-3.0."),
    ("dog-potty", "orangepi-dog-potty", "https://github.com/LGuillermoAngaritaG/orangepi-dog-potty", "Computer vision on an Orange Pi 5 NPU, with Frigate and Home Assistant. Python, MIT.", None),
]
RESEARCH = [
    ("Building Deep Research Agents with Nvidia GPUs", "https://career.softserveinc.com/apply/ai-week/", "AI Week talk, 25 Sep 2025"),
    ("Improve Asset Management with LLM Evaluation Pipelines", "https://info.softserveinc.com/summarization-tasks-for-llm-white-paper", "SoftServe white paper, 2025"),
    ("Agentic AI in Databricks", "", "lecture, EIA University"),
    ("Vortex Rope Characterization Using Images", "https://ojs.unipamplona.edu.co/index.php/rcta/article/view/158", "journal paper, computer vision and fluid mechanics"),
    ("Pumps Working as Turbines", "", "literature review, hydraulic engineering"),
]
APPS = [
    ("smart-nutrition", "Smart Nutrition", "https://smart-nutrition.andesprit.com/", "food-label analysis and comparisons", "write what you ate, and your day becomes a picture"),
    ("study-buddy", "Study Buddy", "https://study-buddy.andesprit.com/", "study material becomes practice questions", "cards of ink that fade as you forget them"),
    ("book-advisor", "Book Advisor", "https://book-advisor.andesprit.com/", "book suggestions from a shelf photo", None),
    ("web-editor", "Web Editor", "https://webeditor.andesprit.com/", "record, cut and export video in the browser", "press stop, and a first cut is ready"),
    ("chord-changes", "Chord Changes", "https://chord-changes.andesprit.com/", "guitar practice that listens to you", None),
    ("day-conductor", "Day Conductor", "https://dayconductor.andesprit.com/", "finish a task and a tree grows on your farm", None),
    ("fairsplit", "FairSplit", "https://fair-split.andesprit.com/", "bills shared by income", "when the water is level, nobody owes anybody"),
    ("smart-pomodoro", "Smart Pomodoro", "https://smart-pomodoro.andesprit.com/", "a break that grows with your work", "time drawn to scale, and a break that grows with your work"),
    ("jetbreak", "JETBREAK", "https://jetbreak.andesprit.com/", "multiplayer 2D action game, in playtesting", None),
]
MORE = [
    ("claude-plugins", "claude-plugins", "https://github.com/LGuillermoAngaritaG/claude-plugins", "Claude Code plugins for Python workflows, diagrams and writing checks", None),
    ("la-cuadra", "scraping_listings", "https://github.com/LGuillermoAngaritaG/scraping_listings", "Scrapy and Playwright scrapers, configured in YAML", None),
    ("open-portfolio", "Open Portfolio", "https://github.com/Andesprit/open-portfolio", "a portfolio site from one text file, MIT", "one text file becomes a whole site, in four designs, MIT"),
    ("mi-novena", "Mi Novena", "https://lguillermoangaritag.github.io/novena-de-aguinaldos/", "the Colombian Christmas novena", "the Colombian Christmas novena, with a nativity scene that fills up every night"),
]


def svg(width, height, title, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">'
            f"<title>{escape(title)}</title>{f'<style>{style}</style>' if style else ''}{body}</svg>\n")


def clipped(key, shape, body):
    return f'<clipPath id="{key}"><path d="{shape}"/></clipPath><g clip-path="url(#{key})">{body}</g>'


def tag(name, x, y, size, ink, paper):
    wide = BOLD.width(name, size)
    pad = size * 0.55
    return (f'<g transform="rotate(-1.3 {x} {y})">' + rect(x, y - size * 1.22, wide + pad * 2, size * 1.72, ink)
            + BOLD.draw(name, x + pad, y, size, paper) + "</g>")


def hero(shape, theme, scenes):
    c = THEMES[theme]
    wide = shape == "wide"
    w, h = (1280, 560) if wide else (640, 900)
    paper, _ = sheet(0, 0, w, h, c["ground"], c["fibre"], 3, "trbl")
    out = [paper]
    if wide:
        name, x, y, gap = 154, 58, 168, 136
        out += [DISPLAY.draw(t, x, y + i * gap, name, c["ink"]) for i, t in enumerate(("Guillermo", "Angarita"))]
        out += [BOLD.draw("AI engineer and data scientist.", x, 404, 32, c["ink"]),
                PLAIN.draw("I build LLM agents, ML systems", x, 450, 32, c["ink"]),
                PLAIN.draw("and the products around them.", x, 491, 32, c["ink"])]
        left, top, right, bottom = 636, 0, w, h
    else:
        name, x, y, gap = 146, 42, 164, 128
        out += [DISPLAY.draw(t, x, y + i * gap, name, c["ink"]) for i, t in enumerate(("Guillermo", "Angarita"))]
        out += [BOLD.draw("AI engineer and data scientist.", x, 392, 34, c["ink"]),
                PLAIN.draw("I build LLM agents, ML systems", x, 440, 34, c["ink"]),
                PLAIN.draw("and the products around them.", x, 484, 34, c["ink"])]
        left, top, right, bottom = 14, 520, w - 2, h - 6
    # The pile: each strip lies on the one at its right, and shows a piece of its product.
    step = (right - left) / len(scenes)
    turns = (-1.5, 1.2, -1.0, 1.3) if wide else (-1.7, 1.4, -1.2, 1.5)
    for i in reversed(range(len(scenes))):
        last = i == len(scenes) - 1
        x0, x1 = left + step * i - (44 if i else 0), left + step * (i + 1) + (-22 if last else 16)
        y0, y1 = top + (26 if i % 2 else 14), bottom - (14 if i % 2 else 26)
        paper, edge = sheet(x0, y0, x1, y1, scenes[i]["back"], c["fibre"], 20 + i * 3, rim=9)
        seen = left + step * i + (0 if i else 10)
        scene = scenes[i]["scene"](seen, y0, x1 - seen, y1 - y0)
        under = rect(x0, y0, x1 - x0, y1 - y0, scenes[i]["back"])
        out.append(f'<g class="s" style="animation-delay:{(len(scenes) - 1 - i) * .09:.2f}s">'
                   f'<g transform="rotate({turns[i]} {(x0 + x1) / 2:.0f} {(y0 + y1) / 2:.0f})">{paper}{clipped(f"p{i}", edge, under + scene)}</g></g>')
    # One quiet movement: the pile is laid down once, and then it stays still.
    style = ("@media (prefers-reduced-motion:no-preference){.s{animation:lay .7s cubic-bezier(.22,.8,.3,1) both}"
             "@keyframes lay{from{transform:translateX(34px)}}}")
    title = "Guillermo Angarita. AI engineer and data scientist. I build LLM agents, ML systems and the products around them."
    return svg(w, h, title, "".join(out), style)


def product(shape, theme, p, seed):
    c = THEMES[theme]
    wide = shape == "wide"
    w, h = (1280, 400) if wide else (640, 650)
    ink, paper = p["ink"], p["paper"]
    base, edge = sheet(0, 0, w, h, paper, c["fibre"], seed)
    out = [base]
    if wide:
        box = (610, 0, w - 610, h)
        out.append(tag(p["name"], 56, 76, 32, ink, paper))
        size = min(86, *(86 * 520 / DISPLAY.width(t, 86) for t in p["wide"]))
        out += [DISPLAY.draw(t, 55, 180 + i * size * 0.95, size, ink) for i, t in enumerate(p["wide"])]
        inner, cut = sheet(box[0], -30, w + 30, h + 30, p["back"], c["fibre"], seed + 50, "l")
    else:
        lines_ = p["narrow"]
        size = min(92, *(92 * 556 / DISPLAY.width(t, 92) for t in lines_))
        text = 178 + (len(lines_) - 1) * size * 0.98
        box = (0, text + 30, w, h - text - 30)
        out.append(tag(p["name"], 42, 80, 34, ink, paper))
        out += [DISPLAY.draw(t, 41, 178 + i * size * 0.98, size, ink) for i, t in enumerate(lines_)]
        inner, cut = sheet(-30, box[1], w + 30, h + 30, p["back"], c["fibre"], seed + 50, "t")
    out.append(clipped("e", edge, inner + clipped("c", cut, p["scene"](*box))))
    return svg(w, h, f"{p['name']}. {' '.join(p['wide'])}", "".join(out))


def goodbye(shape, theme):
    c = THEMES[theme]
    wide = shape == "wide"
    w, h = (1280, 230) if wide else (640, 330)
    base, _ = sheet(0, 0, w, h, TEJA, c["fibre"], 91)
    out = [base]
    if wide:
        out.append(DISPLAY.draw("Write to me.", 55, 150, 118, "#f9efdc"))
        out.append(PLAIN.draw("In English or Spanish.", w - 60, 128, 32, "#f9efdc", "end"))
    else:
        out.append(DISPLAY.draw("Write to me.", 41, 172, 112, "#f9efdc"))
        out.append(PLAIN.draw("In English or Spanish.", 43, 246, 36, "#f9efdc"))
    return svg(w, h, "Write to me. In English or Spanish.", "".join(out))


def picture(name, alt, link):
    """Computers get the wide picture. Everything else, also an app that ignores the rules, gets the narrow one."""
    f = f"art/pictures/{name}"
    return (f'<a href="{link}"><picture>\n'
            f'  <source media="(min-width: 1012px) and (prefers-color-scheme: dark)" srcset="{f}-wide-dark.svg">\n'
            f'  <source media="(min-width: 1012px)" srcset="{f}-wide-light.svg">\n'
            f'  <source media="(prefers-color-scheme: dark)" srcset="{f}-narrow-dark.svg">\n'
            f'  <img src="{f}-narrow-light.svg" width="100%" alt="{escape(alt)}">\n'
            f"</picture></a>\n")


def page(sheets, online):
    shown = {p["id"] for p in sheets}
    cv = PORTFOLIO + ("cv/" if online["portfolio"] == "online" else "CV.pdf")
    text = [picture("hello", "Guillermo Angarita. AI engineer and data scientist. I build LLM agents, ML systems and the products around them.", PORTFOLIO),
            "- **Now:** building multi-agent and RAG systems on AWS Bedrock at SoftServe.\n"
            "- **Research:** PhD candidate in Engineering.\n"
            "- **Studio:** I run [Andesprit](https://github.com/Andesprit), where I ship open-source tools and apps.\n"
            "- **So far:** 6+ years in industry, and 50+ applications with language models for clients.\n",
            f"**[See my portfolio]({PORTFOLIO})** · [CV]({cv}) · [LinkedIn](https://www.linkedin.com/in/guillermo-angarita/) · [Email](mailto:{EMAIL})\n"]

    def papers(app):
        return [part for p in sheets if p.get("app", False) == app for part in (
            picture(p["id"], f"{p['name']}: {' '.join(p['wide'])} {p['alt']}", p["url"]), f"**[{p['name']}]({p['url']})** · {p['line']}\n")]

    def pick(now, new, key):
        return new if new and online.get(key) == "online" else now

    def rows(items):
        return "\n".join(f"- [{name}]({url}): {pick(now, new, key)}" for key, name, url, now, new in items if key not in shown) + "\n"

    text += ["## Open-source AI and ML\n", *papers(False),
             "\n".join(f"- **[{name}]({url})** · {pick(now, new, key)}" for key, name, url, now, new in CODE) + "\n",
             "## Research, talks and writing\n",
             "\n".join(f"- {f'[{name}]({url})' if url else name}: {say}" for name, url, say in RESEARCH) + "\n",
             "## Products\n", "Apps I build and run under Andesprit. The source is private. Each link opens the live app.\n", *papers(True), rows(APPS),
             "## Experiments\n", rows(MORE),
             picture("write", "Write to me. In English or Spanish.", f"mailto:{EMAIL}"),
             f"[{EMAIL}](mailto:{EMAIL})\n"]
    return "\n".join(text)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--all-online", action="store_true")
    ask.add_argument("--to", type=Path, default=HERE.parent)
    ask = ask.parse_args()
    online = json.loads((HERE / "online.json").read_text())
    if ask.all_online:
        online = {key: "online" for key in online}
    sheets = [p for p in SHEETS if not p.get("needs") or online[p["id"]] != "next"][:4]
    for p in sheets:
        address = online.get(p["id"], "")
        p["url"] = address if address.startswith("https://") else p["url"]
    folder = ask.to / "art/pictures"
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    for shape in ("wide", "narrow"):
        for theme in THEMES:
            (folder / f"hello-{shape}-{theme}.svg").write_text(hero(shape, theme, sheets))
            (folder / f"write-{shape}-{theme}.svg").write_text(goodbye(shape, theme))
            for i, p in enumerate(sheets):
                (folder / f"{p['id']}-{shape}-{theme}.svg").write_text(product(shape, theme, p, 100 + i * 7))
    (ask.to / "readme.md").write_text(page(sheets, online))


main()
