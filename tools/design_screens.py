"""Write the five app screens of design/screens/ (dark and light).

Usage: python3 tools/design_screens.py   (then render them with headless Chromium)
Each screen is one overlay frame, as Updraft draws it on the real desktop: the marks, the status card and the key.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "design" / "screens"
HEAD = """<!doctype html>
<html lang="en" data-theme="{theme}"><head><meta charset="utf-8">
<title>Updraft: {title}</title>
<link rel="stylesheet" href="../tokens.css">
<link rel="stylesheet" href="app-screen.css">
</head><body>
<img class="desk" src="../backdrop{state}-{theme}.png" alt="">
<div class="card sample">Sample desktop · fake data</div>
"""
# Lucide icons: eye, loader, circle-alert, shield, keyboard, wind (the product mark).
ICON = {
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "wind": '<path d="M12.8 19.6A2 2 0 1 0 14 16H2"/><path d="M17.5 8a2.5 2.5 0 1 1 2 4H2"/><path d="M9.8 4.4A2 2 0 1 1 11 8H2"/>',
    "eye": '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
    "loader": '<path d="M12 2v4"/><path d="m16.2 7.8 2.9-2.9"/><path d="M18 12h4"/><path d="m16.2 16.2 2.9 2.9"/>'
              '<path d="M12 18v4"/><path d="m4.9 19.1 2.9-2.9"/><path d="M2 12h4"/><path d="m4.9 4.9 2.9 2.9"/>',
    "alert": '<circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 '
              '6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
    "keyboard": '<path d="M10 8h.01"/><path d="M12 12h.01"/><path d="M14 8h.01"/><path d="M16 12h.01"/>'
                '<path d="M18 8h.01"/><path d="M6 8h.01"/><path d="M7 16h10"/><path d="M8 12h.01"/>'
                '<rect width="20" height="16" x="2" y="4" rx="2"/>',
}
# Target boxes (x, y, w, h), measured on tools/backdrop/desktop.html. A ring is the box plus 8 px on every side.
BOX = {1: (191, 163, 46, 37), 2: (321, 233, 621, 379), 3: (845, 163, 103, 37)}
COLOR = {1: "safe", 2: "review", 3: "review"}
STEP = {1: "Click New Note", 2: "Type the checklist", 3: "Click Send"}
PAD, R = 8, 17


def mark(n):
    x, y, w, h = BOX[n]
    x, y, w, h = x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD
    box = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="10"'
    # every badge sits on the top-left corner of its ring
    return (f'<g style="--c: var(--{COLOR[n]})"><rect class="halo" {box}/><rect class="ring" {box}/>'
            f'<circle class="badge" cx="{x}" cy="{y}" r="{R}"/><text class="num" x="{x}" y="{y}">{n}</text></g>')


def marks(ns):
    # Steps that already ran get no ring: the screen changed after them (the app does the same).
    return f'<svg class="marks" viewBox="0 0 1440 900" aria-hidden="true">{"".join(mark(n) for n in ns)}</svg>\n'


def steps(spec):
    """spec: (n, state) with state "done", "now" or "next"."""
    rows = []
    for n, state in spec:
        c = COLOR[n]
        tag = f" <small>{c}</small>" if state != "done" else ""
        num = svg("check") if state == "done" else n   # a step that ran shows a check, not its number
        rows.append(f'<li class="{state}" style="--c: var(--{c}); --c-text: var(--{c}-text)"><i>{num}</i>{STEP[n]}{tag}</li>')
    return f"<ol>{''.join(rows)}</ol>"


def svg(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[name]}</svg>'


def status(color, icon, mode, title, body, footer):
    # The chip is always neutral: green, orange and red mean only a step's status.
    tint = ""
    card = f' style="--c: var(--{color})"' if color else ""
    head = (f'<header><span class="mark"><svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{ICON["wind"]}</svg>Updraft</span>'
            f'<span class="chip"{tint}>{svg(icon)}{mode}</span></header>')
    return (f'<div class="card status"{card}>{head}<h1>{title}</h1>{body}'
            f'<footer>{footer}</footer></div>\n')


TASK = "<p>Task: open Notes and send today's checklist to the team</p>"
KEY = ('<div class="card key"><span style="--c: var(--safe)"><i></i>Safe: low risk</span>'
       '<span style="--c: var(--review)"><i></i>Review: always waits for your yes</span>'
       '<span style="--c: var(--blocked)"><i></i>Blocked: never runs</span></div>\n')
STOP = ('<div class="keys"><span><kbd>Esc</kbd><kbd>Esc</kbd> Take back control</span></div>'
        '<p>A mouse move also takes back control.</p>')
ANSWER = ('<p>Answer in the terminal</p><div class="keys">'
          '<span><kbd>Cmd</kbd><kbd>Tab</kbd> Go to the terminal</span>'
          '<span><kbd>y</kbd><kbd>Return</kbd> Run this step</span>'
          '<span><kbd>n</kbd><kbd>Return</kbd> Stop the run</span>'
          '<span><kbd>Esc</kbd><kbd>Esc</kbd> Take back control</span></div>')

STATE = {"confirm": "-typed"}   # the confirm backdrop shows the new note with the typed text
SCREENS = {
    "main": ("Plan marked, dry run",
             marks([1, 2, 3])
             + status(None, "eye", "Dry run", "Plan ready: 3 steps",
                      TASK + steps([(1, "next"), (2, "next"), (3, "next")])
                      + "<p>Nothing was clicked. Add <code>--live</code> to run it; each step then waits for your yes.</p>",
                      STOP)),
    "empty": ("Waiting for a task",
              status(None, "eye", "Dry run", "Waiting for a task",
                     "<p>Say the task, or type it in the terminal.</p>"
                     '<ol class="modes"><li><code>updraft run</code> plans and clicks nothing</li>'
                     '<li><code>--live</code> asks before each step</li>'
                     '<li><code>--live --confirm risky</code> pauses only on review steps</li></ol>',
                     STOP)),
    "busy": ("Planning the next step",
             marks([1])
             + status(None, "eye", "Dry run", "Planning step 2",
                      TASK + steps([(1, "next")])
                      + "<p>Asking the model<br><code>anthropic:claude-sonnet-5-5</code></p>",
                      STOP)),
    "error": ("Stopped with an error",
              status("blocked", "alert", "Stopped", "Nothing was clicked",
                     '<p class="reason">The model key is missing: <code>ANTHROPIC_API_KEY</code></p>'
                     "<p>Set the key, or use a local model<br><code>--model ollama:llava</code></p>",
                     "<p>Check the setup with <code>updraft doctor</code></p>")),
    "confirm": ("Waiting for your yes",
                marks([3])
                + status("review", "shield", "Live", "Step 3 waits for your yes",
                         TASK + steps([(1, "done"), (2, "done"), (3, "now")])
                         + '<p class="reason">The label has the word send.</p>',
                         ANSWER)),
}

if __name__ == "__main__":
    for name, (title, body) in SCREENS.items():
        for theme in ("dark", "light"):
            path = OUT / (f"{name}.html" if theme == "dark" else f"{name}-{theme}.html")
            path.write_text(HEAD.format(theme=theme, title=title, state=STATE.get(name, "")) + body + KEY + "</body></html>\n")
            print("wrote", path.relative_to(OUT.parent.parent))
