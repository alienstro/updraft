# Updraft README and launch images (playful cursor-buddy design)

## Anti-Pattern Verdict
Minor issues: one AI-specific pattern, where the cute buddy makes promises in the first person.

## Priority Issues

### Major

**The buddy makes safety promises in its own voice**
- **What happens:** The buddy says "I'll only point. Promise." (modes), "I always show you first!" (how it works) and "You're the boss!" (GIF), and the stop bar says "You always win".
- **Why it matters:** A friendly face that promises safety builds trust in the agent itself, when the trust must rest on the dry-run default and the confirm step.
- **Breaks:** AI-specific dark pattern (anthropomorphizing AI to build unwarranted trust); match between system and real world.
- **Change:** Keep the buddy for pointing and asking, but state each safety fact as a product rule in plain text, and remove the absolute words "always" and "promise".

**Orange and green headings fail contrast in the light theme**
- **What happens:** In the light theme the orange "Ask" heading measures 2.48:1 on its white card, and the green "You say yes." headline measures 2.84:1 on the paper ground.
- **Why it matters:** Readers on the light GitHub theme with low vision, or on a bright screen, lose the two words that carry the main promise.
- **Breaks:** Accessibility (WCAG 1.4.3 contrast for large text, 3:1).
- **Change:** Use darker text shades of the status colours for text in the light theme, and keep the bright shades for fills and rings.

### Minor

**"Green: runs" conflicts with the dry-run default**
- **What happens:** The hero legend says "Green: runs", but the modes card says the default dry run never clicks or types.
- **Why it matters:** A first-time reader can think that `updraft run` acts on green steps by itself, which makes the tool look less safe than it is.
- **Breaks:** Consistency and standards.
- **Change:** Say that green steps run without a question only in live mode.

**Status colours also decorate things that are not status**
- **What happens:** Step 4 "Point" is green on the how-it-works card, and the compare table puts green dots in the Updraft column.
- **Why it matters:** Green means "runs without asking" on the rings, so other uses blur the colour code that the hero teaches.
- **Breaks:** Consistency and standards.
- **Change:** Use the brand blue or ink for steps and table marks, and keep green, orange and red for ring status only.

**The muted second line of each speech bubble gets small at README width**
- **What happens:** The second bubble line is 24 px in the hand font on a 1600 px image, about 12 px when GitHub shows it at 850 px.
- **Why it matters:** The hand font has thin strokes, so the "I'll wait for your yes" line becomes hard to read.
- **Breaks:** Aesthetic and minimalist design (hierarchy), accessibility.
- **Change:** Make the second line larger and in the full text colour, or set it in the body font.

### Cosmetic

**The buddy covers badge 1 in the GIF**
- **What happens:** In the GIF frame at the dock, the buddy's body hides the "1" badge of the first ring.
- **Why it matters:** The step count starts at a hidden number.
- **Breaks:** Visibility of system status.
- **Change:** Move the badge or the buddy so both show.

## Positive Findings
- The hero shows the real sample screen with "Sample desktop, fake data", so it does not fake the product.
- The rings, numbered badges and labels make "it shows before it acts" clear at a glance.
- `make demo` sits on its own sticker with "no key, no Mac", so the main action is easy to find.
- The stop keys (Esc twice, mouse move, "stop") are on the how-it-works card, so control stays visible.
- The compare card says "General categories, not a specific product", and it makes no invented claims.
