"""Color conversion utilities for hex, RGB, and HSL.

All conversions are exact for integer RGB inputs and use a single, documented
rounding rule: round-half-away-from-zero when converting from floating point
back to integers. This avoids the drift that appears when chaining conversions
with inconsistent rounding.
"""

from .core import (
    hex_to_rgb,
    rgb_to_hex,
    rgb_to_hsl,
    hsl_to_rgb,
    hex_to_hsl,
    hsl_to_hex,
)

__all__ = [
    "hex_to_rgb",
    "rgb_to_hex",
    "rgb_to_hsl",
    "hsl_to_rgb",
    "hex_to_hsl",
    "hsl_to_hex",
]
