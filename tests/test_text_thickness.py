"""Line width of KiCad stroke texts; runnable with unittest or pytest inside KiCad."""
import unittest

import pcbnew
from InteractiveHtmlBom.ecad import kicad


class TextThicknessTests(unittest.TestCase):
    def parse(self, thickness, bold=False):
        board = pcbnew.BOARD()
        text = pcbnew.PCB_TEXT(board)
        text.SetText("R1")
        text.SetLayer(pcbnew.F_SilkS)
        text.SetTextSize(
            pcbnew.VECTOR2I(pcbnew.FromMM(1), pcbnew.FromMM(1)))
        text.SetBold(bold)
        text.SetTextThickness(pcbnew.FromMM(thickness))
        board.Add(text)
        parser = object.__new__(kicad.PcbnewParser)
        parser.board = board
        return parser.parse_text(text)["thickness"]

    def test_thickness_is_exported(self):
        self.assertAlmostEqual(self.parse(0.15), 0.15)

    def test_auto_thickness_depends_on_size_and_bold(self):
        self.assertAlmostEqual(self.parse(0), 1 / 8)
        self.assertAlmostEqual(self.parse(0, bold=True), 1 / 5)

    def test_thickness_is_limited_like_in_kicad(self):
        self.assertAlmostEqual(self.parse(0.5), 0.25)


if __name__ == '__main__':
    unittest.main()
