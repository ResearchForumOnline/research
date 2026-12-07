import math
import unittest
from spacing import distances, points


class GeometryTests(unittest.TestCase):
    def test_two_points_have_same_nearest_distance(self):
        d = distances(points(2, 37))
        self.assertAlmostEqual(d[0], d[1], places=12)

    def test_radii_match_model(self):
        for i, (x, y) in enumerate(points(30, 137.5)):
            self.assertAlmostEqual(math.hypot(x, y), math.sqrt(i + 0.5), places=12)

    def test_whole_turn_angle_does_not_change_distances(self):
        a = distances(points(40, 137.5))
        b = distances(points(40, 497.5))
        for x, y in zip(a, b):
            self.assertAlmostEqual(x, y, places=11)

    def test_too_few_points_rejected(self):
        with self.assertRaises(ValueError):
            points(1, 90)
        with self.assertRaises(ValueError):
            distances([(0, 0)])


if __name__ == '__main__':
    unittest.main()
