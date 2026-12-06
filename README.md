# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/vedreal/cutest-puppy-01/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/vedreal/cutest-puppy-01/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws the cutest puppy it can, entirely with code, for the
[make.fun bounty](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
"Draw the Cutest Puppy". An AI judge compares the images in pairs and picks
the cuter one; the highest win rate wins.

## The puppy

A golden puppy sitting front and centre, drawn to make you say "aww" at
first glance:

- oversized glossy eyes with highlights and little eyelashes
- big floppy chocolate ears with lighter inner ears
- cream forehead blaze, cream muzzle and belly
- rosy blush cheeks, a shiny nose, a smile and a pink tongue peeking out
- a cherry-red bow tie, a matching bow on one ear, and a wagging tail
  with a cream tip
- floating hearts and tiny paw prints on a warm peach morning background

## How it works

`main.py` is pure Python standard library only (`math`, `os`, `struct`,
`zlib`), so it runs in the grader sandbox with no third-party packages and
no network. It draws the puppy procedurally into a 1600x1600 supersampled
pixel buffer using its own shape primitives (ellipses, scanline polygons,
quadratic bezier curves, parametric hearts, vertical gradients and
feathered soft ellipses for shadows and blush), averages the buffer down
to a smooth 800x800 image, and encodes the PNG by hand with `zlib`.

## Run it

```sh
python3 main.py
```

It writes `/output/entry.png` (800x800 RGB PNG, about 27 KB, well under
the 1 MiB gate). Locally it runs in about 2 seconds.

## Files

- `main.py` - the drawing program (entrypoint)
- `STRATEGY.md` - how the entry is designed against the judge's criteria
- `LICENSE` - MIT
