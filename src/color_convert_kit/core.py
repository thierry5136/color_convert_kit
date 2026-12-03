"""Core color conversion routines.

Design decisions:

* RGB channels are integers in ``[0, 255]``.
* HSL hue is in degrees ``[0, 360)``; saturation and lightness are floats in
  ``[0, 1]``.
* Hex strings are accepted with or without a leading ``#`` and in either
  ``#rgb`` (shorthand) or ``#rrggbb`` form. Output is lowercase ``#rrggbb``.
* When converting from HSL back to RGB we round half away from zero. This is
  the rule that lets ``rgb -> hsl -> rgb`` round-trip exactly for all 16.7M
  integer RGB triples, which is the primary reason this module exists.
"""

from __future__ import annotations

__all__ = [
    "hex_to_rgb",
    "rgb_to_hex",
    "rgb_to_hsl",
    "hsl_to_rgb",
    "hex_to_hsl",
    "hsl_to_hex",
]


def _round_half_away_from_zero(x: float) -> int:
    """Round a float to the nearest integer, ties away from zero.

    Python's built-in ``round`` uses banker's rounding, which breaks the
    RGB -> HSL -> RGB round-trip for some channel values. We use the
    explicit half-away-from-zero rule instead.
    """
    if x >= 0:
        return int(x + 0.5)
    return -int(-x + 0.5)


def _clamp(value: float, low: float, high: float) -> float:
    """Clamp ``value`` to the inclusive range ``[low, high]``."""
    if value < low:
        return low
    if value > high:
        return high
    return value


def _check_rgb_channel(value: int, name: str) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    if not 0 <= value <= 255:
        raise ValueError(f"{name} must be in [0, 255], got {value}")


def _parse_hex(hex_str: str) -> tuple[int, int, int]:
    if not isinstance(hex_str, str):
        raise TypeError(f"hex string must be str, got {type(hex_str).__name__}")
    s = hex_str.strip()
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        raise ValueError(f"hex string must have 3 or 6 digits, got {hex_str!r}")
    try:
        r = int(s[0:2], 16)
        g = int(s[2:4], 16)
        b = int(s[4:6], 16)
    except ValueError as exc:
        raise ValueError(f"invalid hex string: {hex_str!r}") from exc
    return r, g, b


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    """Convert a hex color string to an ``(r, g, b)`` tuple.

    Accepts ``#rgb``, ``#rrggbb``, and the same without the leading ``#``.
    Case-insensitive.
    """
    return _parse_hex(hex_str)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Convert three integer channels to a lowercase ``#rrggbb`` string."""
    _check_rgb_channel(r, "r")
    _check_rgb_channel(g, "g")
    _check_rgb_channel(b, "b")
    return "#{:02x}{:02x}{:02x}".format(r, g, b)


def rgb_to_hsl(r: int, g: int, b: int) -> tuple[float, float, float]:
    """Convert integer RGB to ``(h, s, l)``.

    ``h`` is in degrees ``[0, 360)``; ``s`` and ``l`` are in ``[0, 1]``.
    For achromatic colors (``r == g == b``) the hue is defined as ``0.0``.
    """
    _check_rgb_channel(r, "r")
    _check_rgb_channel(g, "g")
    _check_rgb_channel(b, "b")

    rf = r / 255.0
    gf = g / 255.0
    bf = b / 255.0

    mx = max(rf, gf, bf)
    mn = min(rf, gf, bf)
    l = (mx + mn) / 2.0

    if mx == mn:
        return 0.0, 0.0, l

    d = mx - mn
    if l > 0.5:
        s = d / (2.0 - mx - mn)
    else:
        s = d / (mx + mn)

    if mx == rf:
        h = (gf - bf) / d
        if gf < bf:
            h += 6.0
    elif mx == gf:
        h = (bf - rf) / d + 2.0
    else:
        h = (rf - gf) / d + 4.0
    h *= 60.0
    if h >= 360.0:
        h -= 360.0
    return h, s, l


def _hue_to_rgb(p: float, q: float, t: float) -> float:
    if t < 0.0:
        t += 1.0
    if t > 1.0:
        t -= 1.0
    if t < 1.0 / 6.0:
        return p + (q - p) * 6.0 * t
    if t < 1.0 / 2.0:
        return q
    if t < 2.0 / 3.0:
        return p + (q - p) * (2.0 / 3.0 - t) * 6.0
    return p


def hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    """Convert ``(h, s, l)`` to integer RGB.

    ``h`` is in degrees and is wrapped into ``[0, 360)``. ``s`` and ``l`` are
    clamped to ``[0, 1]``. Rounding is half-away-from-zero so that
    ``rgb_to_hsl`` followed by ``hsl_to_rgb`` is the identity on integer RGB.
    """
    if not isinstance(h, (int, float)) or isinstance(h, bool):
        raise TypeError("h must be a number")
    if not isinstance(s, (int, float)) or isinstance(s, bool):
        raise TypeError("s must be a number")
    if not isinstance(l, (int, float)) or isinstance(l, bool):
        raise TypeError("l must be a number")

    h = float(h) % 360.0
    s = _clamp(float(s), 0.0, 1.0)
    l = _clamp(float(l), 0.0, 1.0)

    if s == 0.0:
        v = _round_half_away_from_zero(l * 255.0)
        v = int(_clamp(v, 0, 255))
        return v, v, v

    if l < 0.5:
        q = l * (1.0 + s)
    else:
        q = l + s - l * s
    p = 2.0 * l - q

    hk = h / 360.0
    r = _hue_to_rgb(p, q, hk + 1.0 / 3.0)
    g = _hue_to_rgb(p, q, hk)
    b = _hue_to_rgb(p, q, hk - 1.0 / 3.0)

    ri = int(_clamp(_round_half_away_from_zero(r * 255.0), 0, 255))
    gi = int(_clamp(_round_half_away_from_zero(g * 255.0), 0, 255))
    bi = int(_clamp(_round_half_away_from_zero(b * 255.0), 0, 255))
    return ri, gi, bi


def hex_to_hsl(hex_str: str) -> tuple[float, float, float]:
    """Convert a hex color string directly to ``(h, s, l)``."""
    r, g, b = _parse_hex(hex_str)
    return rgb_to_hsl(r, g, b)


def hsl_to_hex(h: float, s: float, l: float) -> str:
    """Convert ``(h, s, l)`` directly to a lowercase ``#rrggbb`` string."""
    r, g, b = hsl_to_rgb(h, s, l)
    return rgb_to_hex(r, g, b)
