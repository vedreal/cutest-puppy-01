# Strategy

Bounty: Draw the Cutest Puppy (`u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8`).
The judge is an AI model shown two images at a time; it picks the cuter one
and scores a margin of 1 to 5. It weighs, in order: cuteness at first glance,
craft (composition, colour, detail), originality, and fit to the theme.

## 1. Cuteness at first glance (the deciding criterion)

Everything in the image is chosen to land in the first half-second:

- A front-facing puppy, head filling the upper half of the frame, eyes at
  the centre of attention. Big head, small body: the classic cute ratio.
- Oversized glossy eyes (dark with two white highlights each) plus tiny
  eyelashes and soft raised brows, so the puppy looks awake, hopeful and
  a little surprised.
- Rosy blush, a shiny nose, a smile and a pink tongue peeking out.
- Warm golden fur with cream muzzle, belly and forehead blaze: soft,
  friendly colours, nothing harsh.

## 2. Craft

- Composition: the puppy is centred and fills the frame, with a soft ground
  shadow anchoring it and a warm radial glow behind the head. Nothing
  competes with the face.
- Colour: one warm palette (peach background, golden fur, chocolate ears,
  cherry-red bows). The red bows are the only saturated accent, so the eye
  goes face, then bows, then hearts.
- Detail: floppy ears with inner-ear shading, toe lines on the front paws,
  hind paws peeking out, a wagging tail with a cream tip, floating hearts
  and tiny paw prints. The image rewards a second look without cluttering
  the first one.
- Rendering quality: the program draws at 2x supersampling and averages
  down, so every edge is smooth. No jagged pixels, no compression mush.

## 3. Originality

Most puppy entries are a plain headshot. This one is a full sitting puppy
with a bow tie AND a head bow, a wagging tail, and a little world around it
(hearts, paw prints, morning glow). It is a small character, not just a
face, which makes it memorable when the judge sees it next to a generic pup.

## 4. Fit to the theme

One puppy, drawn entirely with code, nothing else in the frame. No text,
no explanation, no meme: cuteness is shown, not explained, exactly as the
brief asks.

## 5. Gate safety

- Pure standard library (`math`, `os`, `struct`, `zlib`): no PIL, no
  third-party package, no network, no file reads. The grader sandbox runs
  it as-is.
- Output is a single 800x800 RGB PNG of about 27 KB: inside the 1024x1024
  and 1 MiB caps with a wide margin.
- Runs in about 2 seconds, far inside the 60 second budget.
- Deterministic: the same input always produces the same image, so the two
  grading runs agree byte for byte.
