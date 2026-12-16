"""Write the five app screens of design/screens/ (dark and light).

Usage: python3 tools/design_screens.py   (then render with tools/render_assets.py or Playwright)
The screens mock the real Updraft UI: the overlay marks on the sample desktop and the terminal.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "design" / "screens"
HEAD = """<!doctype html>
<html lang="en" data-theme="{theme}"><head><meta charset="utf-8">
<title>Updraft: {title}</title>
<link rel="stylesheet" href="../tokens.css">
<link rel="stylesheet" href="app-screen.css">
</head><body>
<img class="desk" src="../../src/updraft/shots/backdrop-{theme}.png" alt="">
<div class="sample">Sample desktop, fake data</div>
"""
TASK = "open Notes and send today's checklist to the team"
EYE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/>'
       '<circle cx="12" cy="12" r="3"/></svg>')
TYPE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7V4h16v3"/><path d="M9 20h6"/>'
        '<path d="M12 4v16"/></svg>')
ALERT = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/>'
         '<path d="M12 16h.01"/></svg>')
SHIELD = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01'
          'C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5'
          'a1 1 0 0 1 1 1z"/></svg>')
# Target points of the demo plan (src/updraft/shots/stage.py).
POINT = {1: (573, 856), 2: (337, 180), 3: (850, 453), 4: (1116, 181)}
COLOR = {1: "safe", 2: "safe", 3: "review", 4: "review"}
LABEL = {1: "click Notes icon", 2: "click New Note button", 3: "type note body · review",
         4: "click Send button · review"}
# Each tag: the anchor of the tag edge that the lead line meets, and which side the tag is on.
# Tag 2 sits in the empty title bar; tag 4 sits in the empty top band of the editor.
TAG = {1: (512, 856, "left"), 2: (396, 128, "right"), 3: (880, 453, "right"), 4: (1064, 258, "left")}
TAG_H = 40


def mark(n, done=False, later=False):
    x, y = POINT[n]
    ax, ay, side = TAG[n]
    g = ' class="done"' if done else ""
    svg = (f'<g{g} style="--c: var(--{COLOR[n]})"><line class="lead" x1="{x}" y1="{y}" x2="{ax}" y2="{ay}"/>'
           f'<circle class="dot-halo" cx="{x}" cy="{y}" r="7"/><circle class="dot" cx="{x}" cy="{y}" r="7"/></g>')
    text = "done" if done else LABEL[n]
    cls = "tag" + (" done" if done else "") + (" later" if later else "")
    pos = f"left:{ax}px" if side == "right" else f"right:{1440 - ax}px"
    html = (f'<div class="{cls}" style="--c: var(--{COLOR[n]}); {pos}; top:{ay - TAG_H // 2}px">'
            f"<i>{n}</i>{text}</div>\n")
    return svg, html


def marks(spec):
    svg = html = ""
    for n, kw in spec:
        a, b = mark(n, **kw)
        svg += a
        html += b
    return f'<svg class="marks" viewBox="0 0 1440 900" aria-hidden="true">{svg}</svg>\n' + html


def term(body):
    return f'<div class="term"><div class="bar">Terminal · updraft</div><pre>{body}</pre></div>\n'


ESC = '<span class="dim">Esc twice or move the mouse to stop.</span>'
SCREENS = {
    "main": ("Plan marked, dry run",
             marks([(1, {}), (2, {"later": True}), (3, {"later": True}), (4, {"later": True})])
             + f'<div class="status" style="--c: var(--accent)">{EYE}Dry run: nothing is clicked</div>\n'
             + term(f"$ make demo\nTask: {TASK}\n"
                    '<span class="ok">1. click Notes icon — SAFE</span>\n'
                    '<span class="ok">2. click New Note button — SAFE</span>\n'
                    '<span class="ask">3. type note body — REVIEW</span>\n'
                    '<span class="ask">4. click Send button — REVIEW</span>\n'
                    '<span class="dim">Saved runs/demo.png</span>\nNothing was clicked: dry run.')),
    "empty": ("Waiting for a task",
              f'<div class="status" style="--c: var(--accent)">{TYPE}Dry run · type a task</div>\n'
              + term('$ updraft run\n<span class="dim">No steps yet.</span>\n'
                     '<span class="dim">Type a task and press Enter, for example:</span>\n'
                     '<b>open Notes and make a new note</b>\n&gt; <span class="cursor"></span>')),
    "busy": ("Planning the next step",
             marks([(1, {"done": True})])
             + f'<div class="status" style="--c: var(--accent)">{EYE}Dry run · planning step 2</div>\n'
             + term(f'$ updraft run "{TASK}"\n<span class="ok">1. click Notes icon — SAFE</span>\n'
                    '<span class="dim">Planning step 2...</span>')),
    "error": ("Stopped with an error",
              f'<div class="status" style="--c: var(--blocked)">{ALERT}Stopped: nothing was clicked</div>\n'
              + term(f'$ updraft run --live "{TASK}"\n<b>Error: ANTHROPIC_API_KEY is not set.</b>\n'
                     'Set it:\n<span class="dim">export ANTHROPIC_API_KEY=sk-...</span>\n'
                     'Or use a local model, no key:\n<span class="dim">--model ollama:llama3.2-vision</span>\n'
                     'Check setup: <span class="dim">updraft doctor</span>')),
    "confirm": ("Waiting for your yes",
                '<div class="typed">Today\'s checklist<br>1. Review the launch notes<br>2. Book the team room<br>'
                '3. Send the demo link</div>\n'
                + marks([(4, {})])
                + f'<div class="status" style="--c: var(--review)">{SHIELD}Step 4 waits for your yes '
                  '<small>· Esc Esc to stop</small></div>\n'
                + term(f'$ updraft run --live "{TASK}"\nStep 4: click Send button\n'
                       '<span class="ask">  Risk: REVIEW</span>\n'
                       '<span class="dim">  Reason: The label mentions "send",\n  so you should check it first.</span>\n'
                       '<span class="dim">  Sends the note "Today\'s checklist".</span>\n'
                       'Run this step? [y/N] <span class="cursor"></span>\n' + ESC)),
}

if __name__ == "__main__":
    for name, (title, body) in SCREENS.items():
        for theme in ("dark", "light"):
            path = OUT / (f"{name}.html" if theme == "dark" else f"{name}-{theme}.html")
            path.write_text(HEAD.format(theme=theme, title=title) + body + "</body></html>\n")
            print("wrote", path.relative_to(OUT.parent.parent))
