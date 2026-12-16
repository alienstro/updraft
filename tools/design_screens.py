"""Write the five app screens of design/screens/ (dark and light).

Usage: python3 tools/design_screens.py   (then render with tools/render_assets.py or Playwright)
The screens mock the real Updraft UI: numbered rings on a cropped sample desktop, and the terminal beside it.
"""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "design" / "screens"
HEAD = """<!doctype html>
<html lang="en" data-theme="{theme}"><head><meta charset="utf-8">
<title>Updraft: {title}</title>
<link rel="stylesheet" href="../tokens.css">
<link rel="stylesheet" href="app-screen.css">
</head><body>
<div class="desk"><img src="../../src/updraft/shots/backdrop-{theme}.png" alt=""></div>
<div class="menu"><b>Notes</b><span>File</span><span>Edit</span><span>View</span></div>
<div class="pill sample">Sample desktop, fake data</div>
"""
EYE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/>'
       '<circle cx="12" cy="12" r="3"/></svg>')
TYPE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7V4h16v3"/><path d="M9 20h6"/>'
        '<path d="M12 4v16"/></svg>')
ALERT = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/>'
         '<path d="M12 16h.01"/></svg>')
SHIELD = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01'
          'C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5'
          'a1 1 0 0 1 1 1z"/></svg>')
# Target points of the demo plan (src/updraft/shots/stage.py), moved 240 px left by the desktop crop.
# The app knows only a point, so each mark is a fixed ring around it, with the number badge on its top-left edge.
POINT = {1: (333, 856), 2: (97, 180), 3: (610, 453), 4: (876, 181)}
COLOR = {1: "safe", 2: "safe", 3: "review", 4: "review"}
R = 38
B = round(R * 0.71)   # the badge centre sits on the ring at the top-left


def mark(n, done=False):
    x, y = POINT[n]
    attr = ' class="done"' if done else f' style="--c: var(--{COLOR[n]})"'
    return (f'<g{attr}><circle class="halo" cx="{x}" cy="{y}" r="{R}"/><circle class="ring" cx="{x}" cy="{y}" r="{R}"/>'
            f'<circle class="badge" cx="{x - B}" cy="{y - B}" r="15"/><text class="num" x="{x - B}" y="{y - B}">{n}</text></g>')


def marks(spec):
    body = "".join(mark(n, **kw) for n, kw in spec)
    return f'<svg class="marks" viewBox="0 0 960 900" aria-hidden="true">{body}</svg>\n'


KEY = ('<div class="key"><span style="--c: var(--safe)"><i></i>Safe: runs without a question when live</span>'
       '<span style="--c: var(--review)"><i></i>Review: waits for your yes</span>'
       '<span style="--c: var(--blocked)"><i></i>Blocked: never runs</span></div>\n')


def term(body):
    return f'<div class="term"><div class="bar">Terminal · updraft</div><pre>{body}</pre></div>\n'


ESC = '<span class="dim">Press Esc twice to stop.</span>'
# The terminal column fits 35 mono characters, so long lines break by hand.
RUN = "$ updraft run {}\\\n    \"open Notes and send today's\n    checklist to the team\"\n"
SCREENS = {
    "main": ("Plan marked, dry run",
             marks([(1, {}), (2, {}), (3, {}), (4, {})]) + KEY
             + f'<div class="pill status" style="--c: var(--accent)">{EYE}Dry run: nothing is clicked</div>\n'
             + term("$ make demo\nTask: open Notes and send today's\nchecklist to the team\n"
                    '<span class="ok">1. click Notes icon — SAFE</span>\n'
                    '<span class="ok">2. click New Note button — SAFE</span>\n'
                    '<span class="ask">3. type note body — REVIEW</span>\n'
                    '<span class="ask">4. click Send button — REVIEW</span>\n'
                    '<span class="dim">Saved runs/demo.png</span>\nNothing was clicked: dry run.')),
    "empty": ("Waiting for a task",
              KEY + f'<div class="pill status" style="--c: var(--accent)">{TYPE}Dry run · type a task</div>\n'
              + term('$ updraft run\n<span class="dim">No steps yet.</span>\n'
                     '<span class="dim">Type a task, then press Enter.\nFor example:</span>\n'
                     '<b>open Notes and make a new note</b>\n&gt; <span class="cursor"></span>')),
    "busy": ("Planning the next step",
             marks([(1, {"done": True})]) + KEY
             + f'<div class="pill status" style="--c: var(--accent)">{EYE}Dry run · planning step 2</div>\n'
             + term(RUN.format("") + '<span class="ok">1. click Notes icon — SAFE</span>\n'
                    '<span class="dim">Planning step 2...</span>')),
    "error": ("Stopped with an error",
              KEY + f'<div class="pill status" style="--c: var(--blocked)">{ALERT}Stopped: nothing was clicked</div>\n'
              + term(RUN.format("--live ") + '<span class="err">Missing ANTHROPIC_API_KEY: set the\nANTHROPIC_API_KEY environment\nvariable.</span>\n'
                     '$ <span class="cursor"></span>')),
    "confirm": ("Waiting for your yes",
                '<div class="typed">Today\'s checklist<br>1. Review the launch notes<br>2. Book the team room<br>'
                '3. Send the demo link</div>\n'
                + marks([(1, {"done": True}), (2, {"done": True}), (3, {"done": True}), (4, {})]) + KEY
                + f'<div class="pill status" style="--c: var(--review)">{SHIELD}Live · step 4 waits for your yes</div>\n'
                + term(RUN.format("--live ") + 'Step 4: click Send button\n'
                       '<span class="ask">  Risk: REVIEW</span>\n'
                       '<span class="dim">  Reason: The label mentions\n  "send", so you should check it\n  first.</span>\n'
                       '<span class="dim">  Sends the note\n  "Today\'s checklist".</span>\n'
                       'Run this step? [y/N] <span class="cursor"></span>\n' + ESC)),
}

def side(body):
    """Move the status pill, the terminal and the key into the right column, in that order."""
    status = re.search(r'<div class="pill status".*?</div>\n', body).group(0)
    term_ = re.search(r'<div class="term">.*?</pre></div>\n', body, re.S).group(0)
    rest = body.replace(status, "").replace(term_, "").replace(KEY, "")
    return rest + '<div class="col">\n' + status + term_ + KEY + "</div>\n"


if __name__ == "__main__":
    for name, (title, body) in SCREENS.items():
        for theme in ("dark", "light"):
            path = OUT / (f"{name}.html" if theme == "dark" else f"{name}-{theme}.html")
            path.write_text(HEAD.format(theme=theme, title=title) + side(body) + "</body></html>\n")
            print("wrote", path.relative_to(OUT.parent.parent))
