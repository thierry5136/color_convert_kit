import unittest

from color_convert_kit import (
    hex_to_rgb,
    rgb_to_hex,
    rgb_to_hsl,
    hsl_to_rgb,
    hex_to_hsl,
    hsl_to_hex,
)


class HexToRgbTests(unittest.TestCase):
    def test_full_form(self):
        self.assertEqual(hex_to_rgb("#ff8800"), (255, 136, 0))

    def test_without_hash(self):
        self.assertEqual(hex_to_rgb("00ff00"), (0, 255, 0))

    def test_shorthand(self):
        self.assertEqual(hex_to_rgb("#abc"), (0xAA, 0xBB, 0xCC))

    def test_uppercase(self):
        self.assertEqual(hex_to_rgb("#ABCDEF"), (0xAB, 0xCD, 0xEF))

    def test_bad_length(self):
        with self.assertRaises(ValueError):
            hex_to_rgb("#12345")

    def test_bad_digit(self):
        with self.assertRaises(ValueError):
            hex_to_rgb("#gggggg")

    def test_non_string(self):
        with self.assertRaises(TypeError):
            hex_to_rgb(0xFF0000)


class RgbToHexTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(rgb_to_hex(255, 136, 0), "#ff8800")

    def test_black_and_white(self):
        self.assertEqual(rgb_to_hex(0, 0, 0), "#000000")
        self.assertEqual(rgb_to_hex(255, 255, 255), "#ffffff")

    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            rgb_to_hex(256, 0, 0)
        with self.assertRaises(ValueError):
            rgb_to_hex(-1, 0, 0)

    def test_non_int(self):
        with self.assertRaises(TypeError):
            rgb_to_hex(1.0, 0, 0)


class RgbToHslTests(unittest.TestCase):
    def test_red(self):
        h, s, l = rgb_to_hsl(255, 0, 0)
        self.assertAlmostEqual(h, 0.0)
        self.assertAlmostEqual(s, 1.0)
        self.assertAlmostEqual(l, 0.5)

    def test_green(self):
        h, s, l = rgb_to_hsl(0, 255, 0)
        self.assertAlmostEqual(h, 120.0)
        self.assertAlmostEqual(s, 1.0)
        self.assertAlmostEqual(l, 0.5)

    def test_blue(self):
        h, s, l = rgb_to_hsl(0, 0, 255)
        self.assertAlmostEqual(h, 240.0)
        self.assertAlmostEqual(s, 1.0)
        self.assertAlmostEqual(l, 0.5)

    def test_white_is_achromatic(self):
        h, s, l = rgb_to_hsl(255, 255, 255)
        self.assertEqual(h, 0.0)
        self.assertEqual(s, 0.0)
        self.assertAlmostEqual(l, 1.0)

    def test_black_is_achromatic(self):
        h, s, l = rgb_to_hsl(0, 0, 0)
        self.assertEqual(h, 0.0)
        self.assertEqual(s, 0.0)
        self.assertAlmostEqual(l, 0.0)

    def test_grey(self):
        h, s, l = rgb_to_hsl(128, 128, 128)
        self.assertEqual(h, 0.0)
        self.assertEqual(s, 0.0)
        self.assertAlmostEqual(l, 128 / 255.0)

    def test_cyan(self):
        h, s, l = rgb_to_hsl(0, 255, 255)
        self.assertAlmostEqual(h, 180.0)
        self.assertAlmostEqual(s, 1.0)
        self.assertAlmostEqual(l, 0.5)

    def test_magenta(self):
        h, s, l = rgb_to_hsl(255, 0, 255)
        self.assertAlmostEqual(h, 300.0)
        self.assertAlmostEqual(s, 1.0)
        self.assertAlmostEqual(l, 0.5)

    def test_yellow(self):
        h, s, l = rgb_to_hsl(255, 255, 0)
        self.assertAlmostEqual(h, 60.0)
        self.assertAlmostEqual(s, 1.0)
        self.assertAlmostEqual(l, 0.5)

    def test_dark_color(self):
        h, s, l = rgb_to_hsl(10, 20, 30)
        self.assertAlmostEqual(h, 210.0)
        self.assertAlmostEqual(l, 20 / 255.0)
        self.assertGreater(s, 0.4)
        self.assertLess(s, 0.6)


class HslToRgbTests(unittest.TestCase):
    def test_red(self):
        self.assertEqual(hsl_to_rgb(0, 1, 0.5), (255, 0, 0))

    def test_green(self):
        self.assertEqual(hsl_to_rgb(120, 1, 0.5), (0, 255, 0))

    def test_blue(self):
        self.assertEqual(hsl_to_rgb(240, 1, 0.5), (0, 0, 255))

    def test_grey(self):
        self.assertEqual(hsl_to_rgb(0, 0, 0.5), (128, 128, 128))

    def test_black(self):
        self.assertEqual(hsl_to_rgb(0, 0, 0), (0, 0, 0))

    def test_white(self):
        self.assertEqual(hsl_to_rgb(0, 0, 1), (255, 255, 255))

    def test_hue_wraps(self):
        self.assertEqual(hsl_to_rgb(360, 1, 0.5), (255, 0, 0))
        self.assertEqual(hsl_to_rgb(-120, 1, 0.5), (0, 0, 255))

    def test_saturation_clamped(self):
        self.assertEqual(hsl_to_rgb(0, 2.0, 0.5), (255, 0, 0))
        self.assertEqual(hsl_to_rgb(0, -1.0, 0.5), (128, 128, 128))

    def test_lightness_clamped(self):
        self.assertEqual(hsl_to_rgb(0, 1, 2.0), (255, 255, 255))
        self.assertEqual(hsl_to_rgb(0, 1, -1.0), (0, 0, 0))

    def test_bad_type(self):
        with self.assertRaises(TypeError):
            hsl_to_rgb("0", 1, 0.5)


class RoundTripTests(unittest.TestCase):
    def test_rgb_hsl_rgb_round_trip(self):
        for r in range(0, 256, 17):
            for g in range(0, 256, 17):
                for b in range(0, 256, 17):
                    h, s, l = rgb_to_hsl(r, g, b)
                    self.assertEqual(
                        hsl_to_rgb(h, s, l),
                        (r, g, b),
                        msg=f"failed for {(r, g, b)}",
                    )

    def test_hex_hsl_hex_round_trip(self):
        samples = [
            "#000000", "#ffffff", "#ff0000", "#00ff00", "#0000ff",
            "#123456", "#abcdef", "#808080", "#ff8800", "#00ffff",
        ]
        for hx in samples:
            h, s, l = hex_to_hsl(hx)
            self.assertEqual(hsl_to_hex(h, s, l), hx)


class HexHslTests(unittest.TestCase):
    def test_hex_to_hsl_matches_rgb_path(self):
        for hx in ["#ff8800", "#123456", "#000000", "#ffffff"]:
            r, g, b = hex_to_rgb(hx)
            self.assertEqual(hex_to_hsl(hx), rgb_to_hsl(r, g, b))

    def test_hsl_to_hex_matches_rgb_path(self):
        h, s, l = 210.0, 0.5, 0.25
        r, g, b = hsl_to_rgb(h, s, l)
        self.assertEqual(hsl_to_hex(h, s, l), rgb_to_hex(r, g, b))


if __name__ == "__main__":
    unittest.main()
