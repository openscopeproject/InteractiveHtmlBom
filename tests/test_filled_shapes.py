"""Fill and line width of KiCad shapes; runnable with unittest or pytest inside KiCad."""
import unittest
from types import SimpleNamespace

import pcbnew
from InteractiveHtmlBom.ecad import kicad


def point(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


class FilledShapesTests(unittest.TestCase):
    SHAPES = [pcbnew.S_CIRCLE, pcbnew.S_RECT, pcbnew.S_POLYGON]

    def parse(self, shape_type, filled, width):
        board = pcbnew.BOARD()
        shape = pcbnew.PCB_SHAPE(board)
        shape.SetShape(shape_type)
        shape.SetLayer(pcbnew.F_SilkS)
        if shape_type == pcbnew.S_POLYGON:
            polygon = pcbnew.SHAPE_POLY_SET()
            polygon.NewOutline()
            for x, y in [(10, 10), (14, 10), (12, 13)]:
                polygon.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
            shape.SetPolyShape(polygon)
        else:
            # Radius 5 for the circle, opposite corners for the rectangle
            shape.SetStart(point(10, 10))
            shape.SetEnd(point(14, 13))
        shape.SetFilled(filled)
        shape.SetWidth(pcbnew.FromMM(width))
        board.Add(shape)
        parser = object.__new__(kicad.PcbnewParser)
        parser.board = board
        parser.logger = SimpleNamespace(info=lambda *args: None)
        drawing, = parser.parse_drawing(shape)
        return drawing

    def test_fill_and_width_are_exported(self):
        for shape_type in self.SHAPES:
            # Circles are outlines unless filled is set, polygons the opposite
            default = 0 if shape_type == pcbnew.S_CIRCLE else 1
            for filled in [True, False]:
                for width in [0, 0.2]:
                    with self.subTest(shape_type=shape_type,
                                      filled=filled, width=width):
                        drawing = self.parse(shape_type, filled, width)
                        self.assertEqual(
                            drawing.get("filled", default), int(filled))
                        self.assertAlmostEqual(drawing["width"], width)

    def test_outline_is_not_part_of_the_geometry(self):
        circle = self.parse(pcbnew.S_CIRCLE, True, 0.2)
        self.assertAlmostEqual(circle["radius"], 5)
        for shape_type, count in [(pcbnew.S_RECT, 4), (pcbnew.S_POLYGON, 3)]:
            with self.subTest(shape_type=shape_type):
                polygon, = self.parse(shape_type, True, 0.2)["polygons"]
                self.assertEqual(len(polygon), count)
                for i, limits in enumerate([(10, 14), (10, 13)]):
                    values = [p[i] for p in polygon]
                    self.assertAlmostEqual(min(values), limits[0])
                    self.assertAlmostEqual(max(values), limits[1])


if __name__ == '__main__':
    unittest.main()
