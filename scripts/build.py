"""Builds every profile drawing into assets/. Standard library only.

  python scripts/build.py          all drawings
  python scripts/build.py drill    drill log only, from live contributions (needs GH_TOKEN)
"""
import base64
import json
import math
import os
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

from plotter import plot

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "scripts" / "contributions.json"
FONT = base64.b64encode((ROOT / "scripts/fonts/geist-latin-wght-normal.woff2").read_bytes()).decode()
THEMES = {
    "dark": dict(bg="#0F2E3D", panel="#183F50", line="#4E7B8C", ink="#EAF2F3", mute="#A9C3CB", sig="#FF8F45", ok="#86D6CB",
                 strata=["#3B6375", "#4F7B8C", "#7BA9B7", "#B9DCE3"]),
    "light": dict(bg="#E6EEF0", panel="#FFFFFF", line="#87A3AD", ink="#0F2E3D", mute="#45616C", sig="#B5470A", ok="#0B6B62",
                  strata=["#A9C0C8", "#8BA8B2", "#6C8E9B", "#4F7585"]),
}


def text(x, y, s, size, color, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" {extra}>{escape(s)}</text>'


def lines(x, y, rows, size, color, weight=400, lead=1.4):
    return "".join(text(x, round(y + i * size * lead, 1), r, size, color, weight) for i, r in enumerate(rows))


def path(d, color, width=1.6, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def rect(x, y, w, h, fill="none", stroke="none", r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6" {extra}/>'


class Loop:
    """One looping scene. Elements enter at a time and hold; the unanimated state is the finished picture."""

    def __init__(self, seconds):
        self.t, self.css, self.n = seconds, [], 0

    def _add(self, body, inner, prop="", origin=""):
        self.n += 1
        name = f"k{self.n}"
        self.css.append(f"@keyframes {name}{{{body}}}.{name}{{animation:{name} {self.t}s linear infinite;{prop}}}")
        return f'<g class="{name}">{inner}</g>'

    def p(self, sec):
        return f"{100 * sec / self.t:.2f}%"

    def show(self, at, inner, dur=0.35):
        end = self.t - 0.5
        return self._add(f"0%,{self.p(at)}{{opacity:0}}{self.p(at + dur)},{self.p(end)}{{opacity:1}}100%{{opacity:0}}", inner)

    def draw(self, at, dur, inner):
        """Strokes inside must carry pathLength=1."""
        end = self.t - 0.5
        return self._add(f"0%{{stroke-dashoffset:1;opacity:0}}{self.p(at)}{{stroke-dashoffset:1;opacity:0}}{self.p(at + .02)}{{opacity:1}}"
                         f"{self.p(at + dur)},{self.p(end)}{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}",
                         inner, "stroke-dasharray:1 2")

    def wipe(self, at, dur, inner, steps=0):
        end = self.t - 0.5
        ease = f"animation-timing-function:steps({steps});" if steps else ""
        return self._add(f"0%{{clip-path:inset(-20% 100% -20% 0);opacity:1}}{self.p(at)}{{clip-path:inset(-20% 100% -20% 0);{ease}}}"
                         f"{self.p(at + dur)},{self.p(end)}{{clip-path:inset(-20% -2% -20% 0);opacity:1}}100%{{clip-path:inset(-20% -2% -20% 0);opacity:0}}", inner)

    def move(self, stops, inner):
        """stops: [(sec, dx, dy)]"""
        body = "".join(f"{self.p(s)}{{transform:translate({x}px,{y}px)}}" for s, x, y in stops)
        return self._add(body, inner)


def svg(w, h, c, title, desc, body, css="", gap=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc><style>'
            f"@font-face{{font-family:G;src:url(data:font/woff2;base64,{FONT}) format('woff2');font-weight:100 900}}"
            f"text{{font-family:G,'Segoe UI',Helvetica,Arial,sans-serif}}"
            f".pen{{stroke-dasharray:1 2;animation:pen .32s ease-out both}}@keyframes pen{{from{{stroke-dashoffset:1;opacity:0}}1%{{opacity:1}}to{{stroke-dashoffset:0}}}}"
            f"{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
            f'<rect width="{w}" height="{h - gap}" rx="6" fill="{c["bg"]}"/>{body}</svg>')


# ---------------------------------------------------------------- hero

EVIDENCE = ["Rig Maintenance Copilot", "Document Extractor", "SAP Master Data Tool", "Website Assistant", "Data Importer"]
CLAIMS = [  # (sentence rows wide, sentence rows narrow, cited evidence)
    (["Question answering that cites every sentence."], ["Question answering that cites", "every sentence."], [1]),
    (["Vision pipelines that turn PDF manuals into", "clean parts lists."], ["Vision pipelines that turn PDF", "manuals into clean parts lists."], [2]),
    (["Approval workflows that keep people in charge", "of what AI writes."], ["Approval workflows that keep people", "in charge of what AI writes."], [3]),
    (["Company data tools that fail safely."], ["Company data tools that fail safely."], [4, 5]),
]


def tick(x, y, color):
    return path(f"M{x} {y - 5}l4.5 5l8 -11", color, 2.4)


def hero(c, narrow):
    lp = Loop(40)  # about 14s of story, then the finished answer holds
    w, h = (420, 790) if narrow else (880, 580)
    m = 26 if narrow else 44
    size = 18 if narrow else 19
    b = [plot("Areez Muhammed", m, 72 if narrow else 92, 2.05 if narrow else 3.5, c["ink"], 3 if narrow else 4.2, draw=(0.1, 0.09)),
         text(m, 106 if narrow else 134, "AI engineer. I build systems that show their evidence.", 15.5 if narrow else 21, c["mute"])]
    qy = 172 if narrow else 208
    b.append(lp.wipe(0.8, 1.7, text(m, qy, "What can Areez build?", 28 if narrow else 32, c["sig"], 600), steps=21))
    # evidence list
    ex = m if narrow else 628
    cite_y = [596 + i * 28 for i in range(5)] if narrow else [262, 304, 373, 419, 463]  # level with the claims they support
    for i, name in enumerate(EVIDENCE):
        y = cite_y[i]
        b.append(lp.show(2.9 + i * 0.22, text(ex, y, str(i + 1), 16, c["sig"], 700) + text(ex + 20, y, name, 16, c["ink"], 500)
                         + ("" if narrow else path(f"M{ex} {y + 12}H{w - m}", c["line"], 1))))
    # answer
    y, at = (222 if narrow else 262), 4.6
    for wide, slim, cites in CLAIMS:
        rows = slim if narrow else wide
        lead = 1.38
        last_y = y + (len(rows) - 1) * size * lead
        b.append(lp.wipe(at, 0.8, lines(m + 28, y, rows, size, c["ink"])))
        b.append(lp.show(at + 0.9, tick(m, y, c["ok"])))
        if narrow:
            est = {0: 128, 1: 242, 2: 220, 3: 288}[CLAIMS.index((wide, slim, cites))]
            b.append(lp.show(at + 0.8, "".join(text(m + 34 + est + k * 15, round(last_y, 1), str(n), 13, c["sig"], 700) for k, n in enumerate(cites))))
        else:
            for k, n in enumerate(cites):
                ly, bend = round(y - 6, 1), 590
                b.append(lp.draw(at + 0.7, 0.6, path(f"M{[484, 458, 491, 390, 390][n - 1]} {ly}H{bend}V{cite_y[n - 1] - 6}H{ex - 10}", c["sig"], 1.6, 'pathLength="1"')))
        y += len(rows) * size * lead + (20 if narrow else 16)
        at += 1.25
    # the claim that fails
    y += 4 if narrow else 12
    fake = "UK has the best weather in the world."
    b.append(lp.wipe(at, 0.7, text(m + 28, round(y, 1), fake, size, c["mute"])))
    fw = 306 if narrow else 324
    b.append(lp.draw(at + 1.5, 0.35, path(f"M{m + 24} {round(y - 6, 1)}H{m + 32 + fw}", c["sig"], 2.6, 'pathLength="1"')))
    sx, sy = (m + 28, round(y + 14, 1)) if narrow else (m + 28 + fw + 22, round(y - 24, 1))
    b.append(lp.show(at + 1.1, f'<g transform="rotate(-3 {sx + 62} {sy + 16})">' + rect(sx, sy, 124, 32, c["bg"], c["sig"], 3)
                     + text(sx + 62, sy + 22, "No evidence", 17, c["sig"], 700, 'text-anchor="middle"') + "</g>", 0.12))
    b.append(lp.show(at + 2.4, text(m, h - 28, "4 sentences kept. 1 dropped.", 16, c["ok"], 600)))
    return svg(w, h, c, "Areez Muhammed, AI engineer",
               "What can Areez build? Question answering that cites every sentence; vision pipelines that turn PDF manuals into parts lists; "
               "approval workflows that keep people in charge; data tools that fail safely. A fifth claim, UK has the best weather in the world, is struck out: no evidence.",
               "".join(b), "".join(lp.css))


# ---------------------------------------------------------------- flagship: a piping diagram

FLOW = "@keyframes flow{to{stroke-dashoffset:-28}}.flow{stroke-dasharray:4 10;animation:flow 1.1s linear infinite}"


def pipe(d, c, color=None):
    return path(d, c["line"], 7) + path(d, c["bg"], 4) + path(d, color or c["ok"], 2.4, 'class="flow"')


def vessel(x, y, w, h, head, sub, c):
    return (rect(x, y, w, h, c["panel"], c["line"], 22) + text(x + w / 2, y + h / 2 - 3, head, 17, c["ink"], 600, 'text-anchor="middle"')
            + text(x + w / 2, y + h / 2 + 18, sub, 14, c["mute"], 400, 'text-anchor="middle"'))


def valve(x, y, c, vertical=False):
    d = f"M{x - 14} {y - 11}L{x + 14} {y + 11}V{y - 11}L{x - 14} {y + 11}Z"
    turn = f' transform="rotate(90 {x} {y})"' if vertical else ""
    return f'<path d="{d}" fill="{c["bg"]}" stroke="{c["sig"]}" stroke-width="2.2" stroke-linejoin="round"{turn}/>'


def flagship(c, narrow):
    if narrow:
        w, h = 420, 850
        b = [plot("Rig Maintenance Copilot", 26, 56, 1.36, c["ink"], 2.4),
             lines(26, 88, ["Engineers ask about equipment and spares.", "Every sentence in the reply has to earn its place."], 15.5, c["mute"]),
             pipe("M210 190V214H110V246", c), pipe("M210 190V214H310V246", c),
             pipe("M110 318V350H210V382", c), pipe("M310 318V350H210V382", c), pipe("M210 454V762", c),
             pipe("M210 606H330V676", c, c["sig"]),
             vessel(115, 134, 190, 56, "Question", "plain English", c),
             vessel(26, 246, 172, 72, "Exact facts", "SQL lookup", c), vessel(222, 246, 172, 72, "Manuals", "words + meaning", c),
             vessel(95, 382, 230, 72, "Evidence", "ranked and authorised", c),
             valve(210, 506, c, True), lines(26, 494, ["Rule check", ], 16, c["ink"], 600), lines(26, 516, ["numbers, units, part IDs"], 13.5, c["mute"]),
             valve(210, 578, c, True), lines(26, 566, ["LLM judge"], 16, c["ink"], 600), lines(26, 588, ["does the source say it?"], 13.5, c["mute"]),
             path("M306 676H354M314 684H346M322 692H338", c["sig"], 2.4), lines(268, 718, ["Unsupported", "sentences drain"], 14, c["sig"], 500, 1.3),
             vessel(95, 760, 230, 64, "Cited answer", "sentence by sentence", c)]
    else:
        w, h = 880, 440
        b = [plot("Rig Maintenance Copilot", 44, 66, 1.95, c["ink"], 3),
             text(44, 100, "Engineers ask about equipment and spares. Every sentence in the reply has to earn its place.", 17, c["mute"]),
             pipe("M174 236H196V178H222", c), pipe("M174 236H196V294H222", c),
             pipe("M372 178H396V236H420", c), pipe("M372 294H396V236H420", c), pipe("M556 236H706", c),
             pipe("M672 236V338", c, c["sig"]),
             vessel(44, 200, 130, 72, "Question", "plain English", c),
             vessel(222, 142, 150, 72, "Exact facts", "SQL lookup", c), vessel(222, 258, 150, 72, "Manuals", "words + meaning", c),
             vessel(420, 200, 136, 72, "Evidence", "ranked", c),
             valve(592, 236, c), valve(642, 236, c),
             path("M592 222V178", c["mute"], 1.4), text(592, 150, "Rule check", 16, c["ink"], 600, 'text-anchor="middle"'),
             text(592, 169, "numbers, part IDs", 13.5, c["mute"], 400, 'text-anchor="middle"'),
             path("M642 250V300", c["mute"], 1.4), text(634, 318, "LLM judge", 16, c["ink"], 600, 'text-anchor="end"'),
             text(634, 337, "does the source say it?", 13.5, c["mute"], 400, 'text-anchor="end"'),
             path("M648 338H696M656 346H688M664 354H680", c["sig"], 2.4), text(708, 344, "Unsupported", 14.5, c["sig"], 500), text(708, 363, "sentences drain", 14.5, c["sig"], 500),
             vessel(706, 200, 130, 72, "Cited answer", "line by line", c),
             text(44, 404, "Python, FastAPI, Postgres with pgvector, Azure workers, OpenAI, Gemini, React", 15.5, c["mute"])]
    return svg(w, h, c, "Rig Maintenance Copilot, drawn as a piping diagram",
               "A question splits into an exact SQL lookup and a manual search. Evidence passes a rule check and an LLM judge. "
               "Unsupported sentences drain away and a cited answer comes out.", "".join(b), FLOW)


# ---------------------------------------------------------------- project sheets

W, H = 420, 330


def sheet(c, title, desc, stack, scene, lp):
    body = plot(title, 24, 46, 1.42, c["ink"], 2.4) + lines(24, 252, desc, 16, c["ink"]) + text(24, 306, stack, 14, c["mute"]) + scene
    return svg(W, H + 10, c, title, " ".join(desc), body, "".join(lp.css), gap=10)  # the gap separates stacked cards


def extractor(c):
    lp = Loop(9)
    s = rect(24, 72, 138, 148, c["panel"], c["line"], 3)
    marks = "M38 92H104M38 104H88M38 122H70M80 122H146M38 138H62M76 138H148M38 154H72M84 154H134"
    s += path(marks, c["line"], 3) + f'<circle cx="62" cy="190" r="17" fill="none" stroke="{c["line"]}" stroke-width="2"/>' + path("M79 190H128V176M62 173V165H112", c["line"], 2)
    s += lp.move([(0, 0, 0), (0.6, 0, 0), (4.6, 0, 140), (9, 0, 140)], path("M18 76H168", c["sig"], 3))
    s += path("M180 146H206M198 139L206 146L198 153", c["mute"], 2)
    s += rect(224, 72, 172, 148, c["panel"], c["line"], 3) + text(236, 93, "Part no.", 13.5, c["mute"], 600) + text(312, 93, "Description", 13.5, c["mute"], 600) + path("M224 102H396", c["line"], 1.4)
    for i, (pn, d) in enumerate([("HX-2041", "Seal kit"), ("HX-2042", "Guide roller"), ("HX-2050", "Drive chain"), ("HX-2063", "Limit switch")]):
        s += lp.wipe(1.4 + i * 0.85, 0.5, text(236, 124 + i * 26, pn, 14, c["sig"], 600) + text(312, 124 + i * 26, d, 14, c["ink"]))
    return sheet(c, "Document Extractor", ["Reads scanned manuals and drawings with vision", "models, then returns a clean parts list."], "Python, Gemini, OpenAI, PyMuPDF", s, lp)


def mdm(c):
    lp = Loop(9)
    s = rect(24, 72, 372, 40, c["panel"], c["line"], 3) + text(38, 98, "ball bearing skf 6205 two rubber seals", 16, c["mute"])
    s += path("M210 118V134M203 128L210 135L217 128", c["mute"], 2)
    s += lp.wipe(1, 1.4, text(24, 166, "BEARING,BALL;SKF;6205-2RS", 24, c["sig"], 600), steps=25)
    for i, d in enumerate(["Admin", "Technical", "Finance", "Supply"]):
        x = 24 + i * 95
        s += rect(x, 184, 87, 34, "none", c["line"], 3) + text(x + 25, 206, d, 13, c["ink"], 500) + lp.show(3.1 + i * 0.8, tick(x + 7, 206, c["ok"]), 0.15)
    return sheet(c, "SAP Master Data Tool", ["AI writes the standard description, checks for", "duplicates, and four departments sign it off."], "FastAPI, SAP HANA, Supabase, OpenAI, React", s, lp)


def assistant(c):
    lp = Loop(10)
    s = lp.show(0.4, rect(164, 72, 232, 38, c["ink"], "none", 12) + text(180, 97, "Can you audit our spares?", 16, c["bg"], 500))
    s += rect(24, 122, 268, 60, c["panel"], c["line"], 12)
    s += lp.wipe(1.6, 1.0, text(40, 147, "Yes. We review stock, usage and", 15.5, c["ink"])) + lp.wipe(2.6, 0.8, text(40, 168, "criticality, then rank the gaps.", 15.5, c["ink"]))
    s += lp.show(4.2, path("M158 184V203H226", c["sig"], 2) + rect(228, 192, 168, 30, c["bg"], c["sig"], 15) + text(312, 212, "Passed to a person", 14.5, c["sig"], 600, 'text-anchor="middle"'))
    return sheet(c, "Website Assistant", ["Answers from company knowledge, streams the", "reply, and hands over when a person is needed."], "Gemini, pgvector, Vercel AI SDK, React", s, lp)


def importer(c):
    lp = Loop(10)
    s = ""
    for i in range(4):
        y, bad = 74 + i * 37, i == 2
        row = rect(24, y, 150, 29, c["panel"], c["line"], 3) + path(f"M36 {y + 15}H{[92, 78, 86, 70][i]}M112 {y + 15}H{[150, 160, 142, 156][i]}", c["mute"], 3)
        if bad:
            row += lp._add(f"0%,{lp.p(1.4)}{{opacity:0}}{lp.p(1.6)},{lp.p(4)}{{opacity:1}}{lp.p(4.3)},100%{{opacity:0}}", rect(24, y, 150, 29, "none", c["sig"], 3), "opacity:0")
        s += lp.move([(0, 0, 0), (5.2, 0, 0), (6.4, 222, 0), (9.5, 222, 0), (9.51, 0, 0), (10, 0, 0)], row).replace("<g ", '<g style="transform:translate(222px,0)" ', 1)
    s += path("M210 70V222", c["sig"], 3)
    s += lp._add(f"0%,{lp.p(1.5)}{{opacity:0}}{lp.p(1.7)},{lp.p(4)}{{opacity:1}}{lp.p(4.3)},100%{{opacity:0}}", text(226, 150, "One row needs review", 15, c["sig"], 600) + text(226, 170, "so nothing is saved yet", 14, c["mute"]), "opacity:0")
    s += lp.show(6.6, text(196, 150, "All rows saved", 15, c["ok"], 600, 'text-anchor="end"') + text(196, 170, "or none at all", 14, c["mute"], 400, 'text-anchor="end"'))
    return sheet(c, "Data Importer", ["Reviews messy spreadsheets, then saves the", "whole batch to the database in one step."], "Next.js, TypeScript, PostgreSQL, Supabase", s, lp)


# ---------------------------------------------------------------- drill log

def fetch():
    query = '{user(login:"areezmuhammed"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "profile-drill-log"})
    with urllib.request.urlopen(req, timeout=30) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"])] for w in cal["weeks"]]
    DATA.write_text(json.dumps({"total": cal["totalContributions"], "weeks": weeks}))


def drill(c, narrow):
    d = json.loads(DATA.read_text())
    weeks = d["weeks"][-26:] if narrow else d["weeks"]
    w, h, m = (420, 430, 26) if narrow else (880, 400, 44)
    top, depth = (158, 226) if narrow else (150, 206)
    step = (w - 2 * m) / len(weeks)
    peak = max(n for _, n in weeks) or 1
    deep = lambda n: round(depth * math.log1p(n) / math.log1p(peak), 1)
    css = "@keyframes bore{from{transform:scaleY(0)}}.bore{transform-origin:0 %dpx;animation:bore .9s cubic-bezier(.3,0,.2,1) both}" % top
    b = [plot("Drill log", m, 56, 1.42 if narrow else 1.95, c["ink"], 2.4 if narrow else 3),
         text(m, 84 if narrow else 94, f"{d['total']:,} contributions in the last 12 months." if not narrow else f"{d['total']:,} contributions in 12 months. Last 26 weeks:", 15 if narrow else 17, c["mute"])]
    band, holes, month = depth / 4, "", None
    for i, (day, n) in enumerate(weeks):
        x = round(m + i * step, 1)
        if n:
            core = "".join(f'<rect x="{x}" y="{top + k * band:.1f}" width="{step * .68:.1f}" height="{min(band + .3, deep(n) - k * band):.1f}" fill="{col}"/>'
                           for k, col in enumerate(c["strata"]) if deep(n) > k * band)
            holes += f'<g class="bore" style="animation-delay:{.3 + i * .045:.2f}s">{core}</g>'
        mon = date.fromisoformat(day).strftime("%b")
        if mon != month and i < len(weeks) - 2 and (month is not None or date.fromisoformat(day).day <= 14):
            b.append(text(x, top - 12, mon, 13.5, c["mute"]))
        month = mon
    b += [holes, path(f"M{m} {top}H{w - m}", c["ink"], 2)]
    # bit at the latest week
    n, x = weeks[-1][1], m + (len(weeks) - 1) * step + step * .34
    y = top + deep(n)
    b.append(path(f"M{x - 9:.1f} {top}L{x:.1f} {top - 34}L{x + 9:.1f} {top}M{x - 6:.1f} {top - 12}H{x + 6:.1f}", c["sig"], 2.2))
    b.append(f'<path d="M{x - 7:.1f} {y}H{x + 7:.1f}L{x:.1f} {y + 13}Z" fill="{c["sig"]}"/>')
    b.append(text(m, h - 18, "One bore per week. Depth uses a log scale.", 14, c["mute"]))
    return svg(w, h, c, "Drill log of GitHub contributions", f"{d['total']} contributions in the last 12 months, drawn as one bore hole per week on a log scale.", "".join(b), css)


def main():
    ASSETS.mkdir(exist_ok=True)
    only_drill = "drill" in sys.argv
    if os.environ.get("GH_TOKEN"):
        fetch()
    for theme, c in THEMES.items():
        out = {f"drill{s}": drill(c, n) for s, n in (("", False), ("-m", True))}
        if not only_drill:
            for name, fn in (("hero", hero), ("flagship", flagship)):
                out[name], out[name + "-m"] = fn(c, False), fn(c, True)
            for name, fn in (("extractor", extractor), ("mdm", mdm), ("assistant", assistant), ("importer", importer)):
                out[name] = fn(c)
        for name, s in out.items():
            (ASSETS / f"{name}-{theme}.svg").write_text(s, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
