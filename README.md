# color_convert_kit

Convert between hex, RGB, and HSL without rounding drift.

```python
from color_convert_kit import hex_to_rgb, rgb_to_hsl, hsl_to_hex

rgb = hex_to_rgb("#ff8800")        # (255, 136, 0)
h, s, l = rgb_to_hsl(*rgb)         # (32.0, 1.0, 0.5)
hsl_to_hex(h, s, l)                # '#ff8800'
```

## Why this exists

Chaining `rgb -> hsl -> rgb` through a naive implementation usually loses a
channel or two because the intermediate HSL values are floats and different
libraries round them differently (banker's rounding, truncation, or
`round`-then-clamp). This library fixes the rounding rule once, in one place:
when converting from HSL back to integer RGB, ties round away from zero. With
that rule the round-trip is exact for every one of the 16,777,216 integer RGB
triples.

The trade-off is that HSL values are not rounded before being returned. They
stay as full-precision floats, so a caller who wants to display them has to
format them. Rounding them inside the library would reintroduce the very
drift the library is meant to prevent.

## API

The package exports six functions:

- `hex_to_rgb(hex_str)` -> `(r, g, b)` with each channel an `int` in `[0, 255]`.
  Accepts `#rgb`, `#rrggbb`, and the same without the leading `#`.
- `rgb_to_hex(r, g, b)` -> lowercase `#rrggbb` string.
- `rgb_to_hsl(r, g, b)` -> `(h, s, l)` where `h` is degrees in `[0, 360)` and
  `s`, `l` are floats in `[0, 1]`.
- `hsl_to_rgb(h, s, l)` -> `(r, g, b)` integers. Hue wraps modulo 360;
  saturation and lightness are clamped to `[0, 1]`.
- `hex_to_hsl(hex_str)` -> `(h, s, l)`, equivalent to `rgb_to_hsl(*hex_to_rgb(hex_str))`.
- `hsl_to_hex(h, s, l)` -> `#rrggbb`, equivalent to `rgb_to_hex(*hsl_to_rgb(h, s, l))`.

## The awkward edge

Achromatic colors have no meaningful hue. `rgb_to_hsl(128, 128, 128)` returns
`(0.0, 0.0, 0.5019607843137255)`, not an arbitrary or `None` hue. The hue is
pinned to `0.0` so the output type is always a three-tuple of floats, and the
round-trip still works because `hsl_to_rgb` ignores hue when saturation is
zero. If you need to distinguish "grey" from "red with zero saturation", test
saturation rather than hue.

Input validation raises `TypeError` for non-numeric arguments and `ValueError`
for out-of-range integers or malformed hex strings. Floats are accepted for
HSL saturation and lightness and are clamped rather than rejected, because
clamping is what makes the round-trip stable at the extremes.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

