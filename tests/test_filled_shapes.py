"""Fill and outline of KiCad shapes; runnable with unittest or pytest inside KiCad."""
import os
import tempfile
import unittest
from types import SimpleNamespace

import pcbnew
from InteractiveHtmlBom.ecad import kicad

ROTATED_FOOTPRINT = """(kicad_pcb (version 20221018) (generator pcbnew)
  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (37 "F.SilkS" user))
  (footprint "test" (layer "F.Cu") (at 50 50 90)
    (fp_poly (pts (xy 0 0) (xy 4 0) (xy 2 3))
      (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))))
"""

needs_outline = unittest.skipUnless(
    hasattr(pcbnew, "ERROR_INSIDE"), "needs KiCad 9 or later")


def point(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


class FilledShapesTests(unittest.TestCase):
    def parse(self, shape):
        parser = object.__new__(kicad.PcbnewParser)
        parser.board = self.board
        parser.logger = SimpleNamespace(info=lambda *args: None)
        drawing, = parser.parse_drawing(shape)
        return drawing

    def parse_new(self, shape_type, filled, width):
        self.board = pcbnew.BOARD()
        shape = pcbnew.PCB_SHAPE(self.board)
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
        self.board.Add(shape)
        return self.parse(shape)

    def assert_bounds(self, drawing, *expected):
        self.assertEqual((drawing["pos"], drawing["angle"]), ([0, 0], 0))
        points = [p for polygon in drawing["polygons"] for p in polygon]
        bounds = [f(p[i] for p in points) for f in (min, max) for i in (0, 1)]
        for actual, value in zip(bounds, expected):
            self.assertAlmostEqual(actual, value, delta=0.01)

    def test_filled_circle(self):
        for width, radius in [(0, 5), (0.2, 5.1)]:
            with self.subTest(width=width):
                circle = self.parse_new(pcbnew.S_CIRCLE, True, width)
                self.assertEqual(circle["filled"], 1)
                self.assertAlmostEqual(circle["radius"], radius)

    def test_filled_rectangle_and_polygon(self):
        for shape_type in [pcbnew.S_RECT, pcbnew.S_POLYGON]:
            for width in [0, 0.2]:
                with self.subTest(shape_type=shape_type, width=width):
                    drawing = self.parse_new(shape_type, True, width)
                    self.assertEqual(drawing.get("filled", 1), 1)
                    if width == 0:
                        self.assertEqual(
                            len(drawing["polygons"][0]),
                            4 if shape_type == pcbnew.S_RECT else 3)

    @needs_outline
    def test_outline_of_filled_rectangle_and_polygon(self):
        for shape_type in [pcbnew.S_RECT, pcbnew.S_POLYGON]:
            with self.subTest(shape_type=shape_type):
                drawing = self.parse_new(shape_type, True, 0.2)
                self.assertEqual(len(drawing["polygons"]), 1)
                self.assert_bounds(drawing, 9.9, 9.9, 14.1, 13.1)

    @needs_outline
    def test_outline_of_filled_polygon_in_rotated_footprint(self):
        with tempfile.TemporaryDirectory() as directory:
            file_name = os.path.join(directory, "test.kicad_pcb")
            with open(file_name, "w") as f:
                f.write(ROTATED_FOOTPRINT)
            self.board = pcbnew.LoadBoard(file_name)
        shape, = [d for d in self.board.GetFootprints()[0].GraphicalItems()
                  if d.GetLayer() == pcbnew.F_SilkS]
        drawing = self.parse(shape)
        self.assertEqual(drawing.get("filled", 1), 1)
        self.assert_bounds(drawing, 49.9, 45.9, 53.1, 50.1)

    def test_shapes_without_fill_stay_outlines(self):
        for shape_type in [pcbnew.S_CIRCLE, pcbnew.S_RECT, pcbnew.S_POLYGON]:
            with self.subTest(shape_type=shape_type):
                drawing = self.parse_new(shape_type, False, 0.2)
                self.assertFalse(drawing.get("filled", 0))
                self.assertAlmostEqual(drawing["width"], 0.2)
                if shape_type == pcbnew.S_CIRCLE:
                    self.assertAlmostEqual(drawing["radius"], 5)


if __name__ == '__main__':
    unittest.main()
