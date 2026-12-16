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

<!-- impeccable:design-map -->
Name: Updraft
Colors: primary: buddy-blue #3d7bff; neutral: night-ink #1d1a33; status: ring-safe #1fbf6b; primary: sticker-sun #ffd23f; neutral: paper #fff4df; neutral: outline-ink #15122a (+2 more in the sidecar)
Fonts: Baloo 2 (display, headline, title); Nunito (body, label); Gaegu (speech); JetBrains Mono (code)
Type sizes: display 100px, headline 64px, title 34px, body 24px, label 18px, speech 30px, code 40px
Spacing: s-4 16px, s-5 24px, s-6 32px, s-7 48px, s-8 64px
Radius: card 18px, bubble 22px, pill 999px
North Star: "The Cursor Buddy"
Rules:
- The One Meaning Rule. Green, orange and red mean runs, asks and never.
- The Text Shade Rule. In the light theme, status-coloured text uses the text shades (4.2:1 or more), never the bright fill shades.
Don't:
- Don't let the buddy promise safety or use "always" or "promise".
- Don't use blurred glow shadows or gradients.
- Don't use the speech font outside speech bubbles.
- Don't draw a screen that the app does not have.
Do:
- Do put the buddy's tip exactly on the thing it points at.
- Do keep green, orange and red for ring status only.
- Do label every sample screen "Sample desktop, fake data".
- Do let the buddy ask questions ("Type the note here?").
Components (7): Sticker, Card, Speech bubble, Chip, Buddy (signature), Status pill, Legend chip
Map: tools/assets/buddy.svg
Full: .impeccable/design-full.md (read a section when you need its detail)
