---
name: Updraft
description: An open-source computer-use agent for your Mac that marks each step it plans before it acts.
colors:
  ring-safe: "#5bb98b"
  ring-review: "#e8a948"
  ring-blocked: "#e8695c"
  safe-text: "#7ccaa2"
  review-text: "#f0bf73"
  blocked-text: "#f08a7f"
  clay: "#d97757"
  charcoal: "#1f1e1c"
  card-surface: "#2a2926"
  keycap-surface: "#353430"
  warm-paper-text: "#f3f0e8"
  stone-muted: "#a9a49a"
  hairline: "#3f3d38"
typography:
  headline:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "30px"
    fontWeight: 600
    lineHeight: 1.2
  body:
    fontFamily: "Hanken Grotesk, system-ui, sans-serif"
    fontSize: "21px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Hanken Grotesk, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 500
    lineHeight: 1.3
  number:
    fontFamily: "Hanken Grotesk, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1
  code:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "20px"
    fontWeight: 500
    lineHeight: 1.3
rounded:
  card: "14px"
  keycap: "7px"
  swatch: "5px"
  pill: "999px"
spacing:
  s-1: "4px"
  s-2: "8px"
  s-3: "12px"
  s-4: "16px"
  s-5: "24px"
  s-6: "32px"
  s-7: "48px"
  s-8: "64px"
components:
  status-card:
    backgroundColor: "{colors.card-surface}"
    textColor: "{colors.warm-paper-text}"
    rounded: "{rounded.card}"
    padding: "24px"
    width: "408px"
  mode-chip:
    backgroundColor: "{colors.keycap-surface}"
    textColor: "{colors.stone-muted}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "4px 10px 4px 8px"
  keycap:
    backgroundColor: "{colors.keycap-surface}"
    textColor: "{colors.warm-paper-text}"
    rounded: "{rounded.keycap}"
    height: "33px"
  step-number:
    backgroundColor: "{colors.ring-review}"
    textColor: "{colors.charcoal}"
    typography: "{typography.number}"
    size: "30px"
  color-key:
    backgroundColor: "{colors.card-surface}"
    textColor: "{colors.warm-paper-text}"
    rounded: "{rounded.card}"
    padding: "16px 20px"
---

# Design System: Updraft

## Overview

**Creative North Star: "The Quiet Desk"**

Updraft draws on top of someone else's screen, so its UI is a guest on a busy desk. It speaks in a calm, warm voice: charcoal and paper neutrals, a serif title that reads like a sentence from a careful colleague, and a clean sans for the work. The only loud things on the screen are the numbered rings, because they carry the one message that matters: what Updraft will touch next, and how risky it is.

The look follows the calm, professional style of modern AI desk apps: warm neutrals, a serif display face and one clay accent. It does not copy any product's logo, name or assets. The earlier "Cursor Buddy" world (a cartoon mascot, speech bubbles, hard offset shadows and a hand font) is replaced and is an anti-reference now.

**Key Characteristics:**
- Warm charcoal cards with soft, two-layer shadows; no hard offsets.
- A serif title states the state in plain words ("Step 3 waits for your yes").
- Green, orange and red appear only on rings, step numbers and risk tags.
- Real keycaps for every key the user can press.
- One clay accent, on the product mark only.

## Colors

A warm neutral desk with three status signals and one quiet brand mark.

### Primary
- **Clay** (#d97757; light theme #c15f3c): the wind icon of the product mark. Nothing else.

### Status
- **Ring Safe** (#5bb98b, text #7ccaa2; light #2f8f5f / #24774e): a step with low risk that can run.
- **Ring Review** (#e8a948, text #f0bf73; light #c98a1e / #8f5f0e): a step that always waits for a yes.
- **Ring Blocked** (#e8695c, text #f08a7f; light #c9483a / #a8392d): a step that never runs.

### Neutral
- **Charcoal** (#1f1e1c; light #efeeeb): the page and the ink on status fills and ring halos.
- **Card Surface** (#2a2926; light #fdfcfa): the status card and the colour key.
- **Keycap Surface** (#353430; light #f0eee9): keycaps, the mode chip and done-step circles.
- **Warm Paper Text** (#f3f0e8; light #1f1e1c): titles and current steps.
- **Stone Muted** (#a9a49a; light #6c685f): the task line, done steps, captions and the mode chip.
- **Hairline** (#3f3d38; light #e2ded3): card borders, dividers and keycap edges.

### Named Rules
**The Status Only Rule.** Green, orange and red mean only a step's status. The mode chip (Dry run, Live, Stopped), the buttons and the launch cards stay neutral.

**The One Clay Rule.** Clay marks the product, never a ring, a chip or a step.

## Typography

**Display Font:** Source Serif 4 (Georgia fallback), semibold, for the one title on each card and launch headlines. It gives the card a calm, written voice.
**Body Font:** Hanken Grotesk (system-ui fallback), 400 to 700, for steps, reasons, labels and keycaps.
**Code Font:** JetBrains Mono 500, for commands such as `updraft run --live`.

### Hierarchy
- **Headline** (Source Serif 4 600, 30px, 1.2): the card title; one per card.
- **Body** (Hanken Grotesk 400, 21px, 1.4): the task, the reason and the steps.
- **Label** (Hanken Grotesk 500, 20px, 1.3): the chip, the key, keycap labels and captions.
- **Number** (Hanken Grotesk 700, 20px): ring badges and step circles.
- **Code** (JetBrains Mono 500, 20px): commands inside the card.

The overlay is drawn at 1440 x 900 and shown at about 800 px wide, so no overlay text is smaller than 20 px.

## Layout

The overlay has three fixed parts on the sample desktop: the status card at the top right (40 px from the right edge, 110 px from the top, 408 px wide), the colour key at the bottom left (40 px from the left edge), and one ring per planned step around its target. When the top right is busy, the card moves to the next free corner. Spacing follows a 4 px base scale (4, 8, 12, 16, 24, 32, 48, 64 px). Inside the card, sections are 16 px apart and the footer sits under a hairline divider.

## Elevation & Depth

Cards float with one soft ambient shadow; nothing else is raised.

**Shadow Vocabulary:**
- **Card** (`0 1px 2px rgba(0,0,0,.25), 0 12px 32px rgba(0,0,0,.32)`; light theme `0 1px 2px rgba(31,30,28,.08), 0 12px 32px rgba(31,30,28,.14)`): the status card and the colour key.
- **Ring halo** (an 8 px stroke of `rgba(20,19,17,.85)` under a 3 px status stroke): keeps a ring readable on any wallpaper.

## Shapes

Gently rounded cards (14 px), small rounded keycaps (7 px) with a 2 px bottom edge, rounded-square swatches in the key (18 px, 5 px radius), and full pills for the mode chip and the sample label. Rings are rounded rectangles 8 px outside their target, with a numbered badge (radius 17 px) at the top left.

## Components

### Status card
The calm voice of the run. A header holds the product mark (wind icon in clay plus "Updraft") and the mode chip. Under it: the serif title, the task in muted text, the step list, the reason for the current step, and a footer under a divider. States: main (plan ready), empty (waiting for a task), busy (planning step N), error (nothing was clicked, with the fix), confirm (step N waits for your yes), done.

### Mode chip
A neutral pill with a Lucide icon and one word: eye "Dry run", shield "Live", alert "Stopped". Always Stone Muted on Keycap Surface (The Status Only Rule).

### Step list
A 30 px circle per step. The current step is filled with its status colour and shows its number in Charcoal. Done steps show a muted check mark and muted text. Each step can carry a risk tag (safe, review, blocked) in its status text colour.

### Keycaps
Real keys for every answer: Esc Esc "Take back control"; on confirm, Cmd Tab "Go to the terminal", y Return "Run this step", n Return "Stop the run". 33 px high, Keycap Surface, hairline border with a 2 px bottom edge.

### Ring (signature)
A rounded rectangle around the target, in the status colour over a dark halo, with a numbered badge. Steps that already ran get no ring, because the screen changed after them.

### Colour key
A small card with three swatches: "Safe: low risk", "Review: always waits for your yes", "Blocked: never runs".

## Do's and Don'ts

### Do:
- **Do** keep every overlay text at 20 px or more.
- **Do** say the state in the serif title in plain words ("Nothing was clicked", "Step 3 waits for your yes").
- **Do** show a real keycap for each key the user can press, and say what it does.
- **Do** label the sample desktop "Sample desktop · fake data" in every demo frame.

### Don't:
- **Don't** use green, orange or red outside rings, step circles and risk tags.
- **Don't** use clay anywhere except the product mark.
- **Don't** bring back the cartoon buddy, speech bubbles, hard offset shadows or a hand font.
- **Don't** draw a screen that the app does not have.
