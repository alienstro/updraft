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
<img class="desk" src="../backdrop-{theme}.png" alt="">
<div class="card sample">Sample desktop, fake data</div>
"""
# Lucide icons: eye, loader, circle-alert, shield, keyboard.
ICON = {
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
BOX = {1: (96, 163, 46, 37), 2: (321, 217, 621, 395), 3: (845, 163, 103, 37)}
COLOR = {1: "safe", 2: "review", 3: "review"}
STEP = {1: "Click New Note", 2: "Type the checklist", 3: "Click Send"}
PAD, R = 8, 18


def mark(n, done=False):
    x, y, w, h = BOX[n]
    x, y, w, h = x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD
    attr = ' class="done"' if done else f' style="--c: var(--{COLOR[n]})"'
    box = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="12"'
    bx, by = x - R - 8, y + h // 2   # the badge sits outside the ring, at the middle of its left side
    return (f'<g{attr}><rect class="halo" {box}/><rect class="ring" {box}/>'
            f'<circle class="badge" cx="{bx}" cy="{by}" r="{R}"/><text class="num" x="{bx}" y="{by}">{n}</text></g>')


def marks(spec):
    body = "".join(mark(n, **kw) for n, kw in spec)
    return f'<svg class="marks" viewBox="0 0 1440 900" aria-hidden="true">{body}</svg>\n'


def steps(spec):
    rows = "".join(f'<li class="done"><i>{n}</i>{STEP[n]}</li>' if done else
                   f'<li style="--c: var(--{COLOR[n]})"><i>{n}</i>{STEP[n]} <small>· {COLOR[n]}</small></li>'
                   for n, done in spec)
    return f"<ol>{rows}</ol>"


def status(color, icon, title, body):
    return (f'<div class="card status" style="--c: var(--{color})"><b><svg viewBox="0 0 24 24" aria-hidden="true">'
            f'{ICON[icon]}</svg>{title}</b>{body}</div>\n')


TASK = "<p>Task: open Notes and send today's checklist to the team</p>"
KEY = ('<div class="card key"><span style="--c: var(--safe)"><i></i>Safe: low risk</span>'
       '<span style="--c: var(--review)"><i></i>Review: always waits for your yes</span>'
       '<span style="--c: var(--blocked)"><i></i>Blocked: never runs</span></div>\n')
TYPED = ('<div class="newrow">Team checklist<span>Now</span></div>\n'
         '<div class="typed">Team checklist: 1) standup at 10&nbsp; 2) review the draft&nbsp; 3) send the recap</div>\n')

SCREENS = {
    "main": ("Plan marked, dry run",
             marks([(1, {}), (2, {}), (3, {})])
             + status("accent", "eye", "Dry run: no clicks",
                      TASK + steps([(1, False), (2, False), (3, False)])
                      + "<p>Next: add <code>--live</code>. Each step then waits for your yes.</p>")),
    "empty": ("Waiting for a task",
              status("accent", "keyboard", "Dry run: waiting",
                     "<p>No task yet. Say it, or type it in the terminal.</p>"
                     "<p>Try: <code>make demo</code></p>")),
    "busy": ("Planning the next step",
             marks([(1, {})])
             + status("accent", "loader", "Dry run: planning",
                      TASK + steps([(1, False)]) + "<p>Planning step 2…</p>")),
    "error": ("Stopped with an error",
              status("blocked", "alert", "Stopped: nothing was clicked",
                     "<p>Missing ANTHROPIC_API_KEY.</p>"
                     "<p>Set the key, or use a local model:<br><code>--model ollama:llama3.2-vision</code></p>"
                     "<p>Check setup: <code>updraft doctor</code></p>")),
    "confirm": ("Waiting for your yes",
                TYPED + marks([(1, {"done": True}), (2, {"done": True}), (3, {})])
                + status("review", "shield", "Live: step 3 waits",
                         TASK + steps([(1, True), (2, True), (3, False)])
                         + "<p>Answer in the terminal:<br><kbd>y</kbd> run · <kbd>n</kbd> skip<br>"
                           "<kbd>Esc</kbd> <kbd>Esc</kbd> stop</p>")),
}

if __name__ == "__main__":
    for name, (title, body) in SCREENS.items():
        for theme in ("dark", "light"):
            path = OUT / (f"{name}.html" if theme == "dark" else f"{name}-{theme}.html")
            path.write_text(HEAD.format(theme=theme, title=title) + body + KEY + "</body></html>\n")
            print("wrote", path.relative_to(OUT.parent.parent))
