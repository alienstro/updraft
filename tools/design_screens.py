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
<img class="desk" src="../../src/updraft/shots/backdrop-{theme}.png" alt="">
<div class="sample">Sample desktop, fake data</div>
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
# Target boxes of the demo plan (x, y, w, h), from src/updraft/shots/stage.py. A mark rings the box 8 px outside.
BOX = {1: (315, 162, 44, 34), 2: (540, 216, 620, 474), 3: (1064, 162, 100, 34)}
COLOR = {1: "safe", 2: "review", 3: "review"}
GAP = 8


def mark(n, done=False):
    x, y, w, h = BOX[n]
    x, y, w, h = x - GAP, y - GAP, w + 2 * GAP, h + 2 * GAP
    attr = ' class="done"' if done else f' style="--c: var(--{COLOR[n]})"'
    box = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="12"'
    return (f'<g{attr}><rect class="halo" {box}/><rect class="ring" {box}/>'
            f'<circle class="badge" cx="{x}" cy="{y}" r="15"/><text class="num" x="{x}" y="{y}">{n}</text></g>')


def marks(spec):
    body = "".join(mark(n, **kw) for n, kw in spec)
    return f'<svg class="marks" viewBox="0 0 1440 900" aria-hidden="true">{body}</svg>\n'


def status(color, icon, title, line):
    return (f'<div class="status" style="--c: var(--{color})"><b><svg viewBox="0 0 24 24" aria-hidden="true">'
            f'{ICON[icon]}</svg>Updraft · {title}</b><span>{line}</span></div>\n')


KEY = ('<div class="key"><span style="--c: var(--safe)"><i></i>Safe: runs without a question when live</span>'
       '<span style="--c: var(--review)"><i></i>Review: waits for your yes</span>'
       '<span style="--c: var(--blocked)"><i></i>Blocked: never runs</span></div>\n')
TYPED = ('<div class="typed">Team checklist: 1) standup at 10&nbsp; 2) review the draft&nbsp; '
         '3) send the recap</div>\n')

SCREENS = {
    "main": ("Plan marked, dry run",
             marks([(1, {}), (2, {}), (3, {})])
             + status("accent", "eye", "Dry run", "3 steps planned. Nothing is clicked.<br>"
                      'Next: add <code>--live</code> to run them, one yes at a time.')),
    "empty": ("Waiting for a task",
              status("accent", "keyboard", "Dry run", "Waiting for a task.<br>"
                     "Say it, or type it in the terminal.")),
    "busy": ("Planning the next step",
             marks([(1, {})])
             + status("accent", "loader", "Dry run", "Step 1 is marked.<br>Planning step 2…")),
    "error": ("Stopped with an error",
              status("blocked", "alert", "Stopped", "Missing ANTHROPIC_API_KEY. Nothing was clicked.<br>"
                     "Set the key, or use a local model:<br><code>--model ollama:llama3.2-vision</code><br>"
                     "Check setup: <code>updraft doctor</code>")),
    "confirm": ("Waiting for your yes",
                TYPED + marks([(1, {"done": True}), (2, {"done": True}), (3, {})])
                + status("review", "shield", "Live", "Step 3 (click Send button) waits for your yes.<br>"
                         "Type y in the terminal. Esc twice stops.")),
}

if __name__ == "__main__":
    for name, (title, body) in SCREENS.items():
        for theme in ("dark", "light"):
            path = OUT / (f"{name}.html" if theme == "dark" else f"{name}-{theme}.html")
            path.write_text(HEAD.format(theme=theme, title=title) + body + KEY + "</body></html>\n")
            print("wrote", path.relative_to(OUT.parent.parent))
