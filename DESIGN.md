# Oddpod — design principles

**Name.** *Oddpod* — the odd one out, and the one that's not even. Both readings
name the same failure: a pair that should match and doesn't. The name is the
product description.

Six rules, in priority order. When two conflict, the higher one wins.

### 1. The problem is the pitch
Lead with the failure, not the feature. "One charged AirPod is zero AirPods" does
more work than any description of polling intervals. A utility this small has no
room for a value proposition — the reader either has this problem or closes the tab.

Every word fights for its life. Two sentences that make one point are one sentence.
A qualifier that survives deletion was never load-bearing. This applies to the
README as much as the site.

### 2. Asymmetry is the visual language
The whole product is about a pair that fell out of sync. Every visual carries it:
paired elements where one is full and one is stalled, one green and one amber.
The hero animation states the entire product with no copy. Never draw a balanced
pair — a balanced pair is the state where Oddpod has nothing to say.

### 3. Two accent colors, each with one meaning
Green means charging. Amber means stuck. They are never decorative, never used
for emphasis, never applied to a heading because it looked flat. If a reader
learns the two colors in the hero, every later use reads instantly.

### 4. Show the real artifact
The screenshot is the actual notification. The install block is the actual
commands. The battery numbers are real readings. Nothing on the page is a
plausible-looking mockup, because the audience is people who will read the source
before they run it, and one invented detail costs all the others.

### 5. State the limits in the same voice as the features
The "what it doesn't do" section is not an apology or fine print — same type
size, same tone as everything else. No network, no telemetry, no admin rights,
polls a read-only command. For a background process asking to run forever, the
constraints *are* the sales pitch.

### 6. The site ships like the product
One HTML file. No build step, no framework, no external requests, system fonts.
A 130-line Python script whose landing page pulls in a CDN bundle is telling on
itself.

### Applied specifics
- System font stack — this is a macOS utility; it should read as one.
- Light and dark both designed, not one derived from the other via filter.
- Motion is confined to the hero loop, and `prefers-reduced-motion` gets the
  resolved end state — the asymmetry is still legible frozen.
- Max width ~1040px, generous vertical rhythm. Utilitarian ≠ cramped.
