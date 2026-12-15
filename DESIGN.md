---
name: Updraft
description: An open-source computer-use agent for your Mac that points at each click before it acts.
colors:
  ring-safe: "#1fbf6b"
  ring-review: "#ff9f1c"
  ring-blocked: "#ff4d6d"
  buddy-blue: "#3d7bff"
  sticker-sun: "#ffd23f"
  night-ink: "#1d1a33"
  night-card: "#2a2647"
  night-card-raised: "#363159"
  paper: "#fff4df"
  paper-card: "#ffffff"
  paper-card-raised: "#ffe9c2"
  outline-ink: "#15122a"
  cream-text: "#fff8ec"
  safe-text-light: "#0b7f43"
  review-text-light: "#b35f00"
typography:
  display:
    fontFamily: "Baloo 2, Nunito, sans-serif"
    fontSize: "100px"
    fontWeight: 800
    lineHeight: 0.95
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Baloo 2, Nunito, sans-serif"
    fontSize: "64px"
    fontWeight: 800
    lineHeight: 1
  title:
    fontFamily: "Baloo 2, Nunito, sans-serif"
    fontSize: "34px"
    fontWeight: 800
    lineHeight: 1
  body:
    fontFamily: "Nunito, sans-serif"
    fontSize: "24px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Nunito, sans-serif"
    fontSize: "18px"
    fontWeight: 800
  speech:
    fontFamily: "Gaegu, Baloo 2, cursive"
    fontSize: "30px"
    fontWeight: 700
    lineHeight: 1.05
  code:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: "40px"
    fontWeight: 500
rounded:
  card: "18px"
  bubble: "22px"
  pill: "999px"
spacing:
  s-4: "16px"
  s-5: "24px"
  s-6: "32px"
  s-7: "48px"
  s-8: "64px"
components:
  sticker:
    backgroundColor: "{colors.sticker-sun}"
    textColor: "{colors.outline-ink}"
    typography: "{typography.code}"
    rounded: "{rounded.card}"
    padding: "16px 26px 18px"
  card:
    backgroundColor: "{colors.night-card}"
    textColor: "{colors.cream-text}"
    rounded: "{rounded.card}"
    padding: "28px 30px"
  bubble:
    backgroundColor: "{colors.night-card}"
    textColor: "{colors.cream-text}"
    typography: "{typography.speech}"
    rounded: "{rounded.bubble}"
    padding: "14px 20px"
  status-pill:
    backgroundColor: "{colors.ring-safe}"
    textColor: "{colors.outline-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "6px 14px"
  chip:
    backgroundColor: "{colors.night-card}"
    textColor: "{colors.cream-text}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "6px 14px 6px 10px"
---

# Design System: Updraft

## Overview
**Creative North Star: "The Cursor Buddy"**

Updraft's launch surfaces are a friendly cartoon. A blue mouse pointer with a face (`tools/assets/buddy.svg`) points at each click the agent plans and asks before anything risky. The buddy is the product's promise in one picture: it points first, and you say yes.

The world is drawn with thick ink outlines and hard offset shadows on warm paper (light theme) or night-sky ink (dark theme). It refuses the dark-glow look of AI tools and the flat corporate look. Every screen it shows is the real sample desktop, labelled as fake data.

**Key Characteristics:**
- A blue cursor character that points and asks, never promises.
- Thick ink outlines and hard offset shadows.
- Three status colours with one meaning each.
- One yellow sticker for the one action: `make demo`.

## Colors
Bright cartoon fills on a calm ground, where only the ring colours carry meaning.

### Primary
- **Buddy Blue** (#3d7bff, light #2f6bf0): the buddy, step badges, the "Updraft" column head and other brand marks.
- **Sticker Sun** (#ffd23f): the `make demo` sticker and the stop bar only.

### Status
- **Ring Safe** (#1fbf6b, light #12a85a): rings and pills of steps that run without a question in live mode.
- **Ring Review** (#ff9f1c, light #f08c00): steps that wait for a yes.
- **Ring Blocked** (#ff4d6d, light #f0365a): steps that never run.
- **Status text, light theme** (#0b7f43 safe, #b35f00 review): text in a status colour on paper or a white card.

### Neutral
- **Night Ink** (#1d1a33), **Night Card** (#2a2647), **Night Card Raised** (#363159): the dark ground and its cards.
- **Paper** (#fff4df), **Paper Card** (#ffffff), **Paper Card Raised** (#ffe9c2): the light ground and its cards.
- **Outline Ink** (#15122a): outlines, shadows and text on bright fills.
- **Cream Text** (#fff8ec): text and outlines in the dark theme.

### Named Rules
**The One Meaning Rule.** Green, orange and red mean runs, asks and never. Use Buddy Blue or ink for everything else, including step numbers and table marks.

**The Text Shade Rule.** In the light theme, status-coloured text uses the text shades (4.2:1 or more), never the bright fill shades.

## Typography
**Display Font:** Baloo 2 (rounded, heavy), for headlines and step titles.
**Body Font:** Nunito, for sentences, chips and labels.
**Speech Font:** Gaegu, only inside the buddy's speech bubbles.
**Code Font:** JetBrains Mono, for commands.

### Hierarchy
- **Display** (800, 100px, 0.95): the hero headline only.
- **Headline** (800, 64 to 72px, 1): card titles such as "How Updraft works".
- **Title** (800, 34px, 1): step and mode names.
- **Body** (400, 20 to 24px, 1.4): explanations, in the muted text colour.
- **Label** (800, 16 to 18px): chips, pills and table heads.
- **Speech** (700, 26 to 30px, 1.05): the buddy's lines. The second line is the full text colour, not muted.

## Layout
Each card is a fixed-size image (hero 1600×840, cards 1600×900 or 1600×720, logo 720×200, GIF 960×600). Every box stays inside a 64px margin. The hero uses two columns (text, then an 860px screen) with a 56px gap. Spacing steps are 16, 24, 32, 48 and 64px.

## Elevation & Depth
Flat cartoon depth: no blur, only hard offset shadows.

**Shadow Vocabulary**
- `6px 6px 0 #15122a`: cards, stickers and bubbles in the light theme.
- `6px 6px 0 #000`: the same parts in the dark theme.
- `drop-shadow(5px 5px 0 rgba(0,0,0,.35))`: the buddy.

## Shapes
Rounded and bold: 18px card corners, 22px bubble corners and full pills for chips and status labels. Outlines are 3 to 4px of outline ink in light, cream in dark. Cards may tilt by 1 to 2.5 degrees; the screen never tilts.

## Components
- **Sticker:** the one call to action. Yellow, ink outline, tilted -2.5deg, a small line ("Try it: no key, no Mac") over the command in mono.
- **Card:** a step or mode panel. Surface fill, 4px outline, hard shadow, a numbered badge that overlaps the top-left edge.
- **Speech bubble:** the buddy's voice. Surface fill, outline, a square tail turned 45deg toward the buddy, speech font.
- **Ring, badge and status pill:** the product's marks. A 6px ring in the status colour around the target, a round numbered badge in the same colour with an ink outline, and a pill label with ink text.
- **Chip:** the legend. A pill with an outline and a status dot.
- **Buddy (signature):** `buddy.svg`, its arrow tip at (12, 8) of the 110×140 drawing. Rotate it around the tip so the tip stays on the target.

## Do's and Don'ts
### Do:
- **Do** put the buddy's tip exactly on the thing it points at.
- **Do** keep green, orange and red for ring status only.
- **Do** label every sample screen "Sample desktop, fake data".
- **Do** let the buddy ask questions ("Type the note here?").

### Don't:
- **Don't** let the buddy promise safety or use "always" or "promise". State safety as product rules in plain text.
- **Don't** use blurred glow shadows or gradients.
- **Don't** use the speech font outside speech bubbles.
- **Don't** draw a screen that the app does not have.
