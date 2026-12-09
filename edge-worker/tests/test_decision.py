import unittest

from parkirin_edge.decision import PlateReading, needs_attendant


class DecisionTest(unittest.TestCase):
    def test_confident_reading_is_automatic(self):
        r = PlateReading("B1234XYZ", (0.99, 0.95, 0.93, 0.97, 0.9, 0.92, 0.96, 0.94))
        self.assertFalse(needs_attendant(r))

    def test_one_doubtful_char_goes_to_attendant(self):
        r = PlateReading("B1234XYZ", (0.99, 0.5, 0.93, 0.97, 0.9, 0.92, 0.96, 0.94))
        self.assertTrue(needs_attendant(r))

    def test_empty_reading_goes_to_attendant(self):
        self.assertTrue(needs_attendant(PlateReading("", ())))

    def test_threshold_is_configurable(self):
        r = PlateReading("B1", (0.9, 0.9))
        self.assertTrue(needs_attendant(r, threshold=0.95))


if __name__ == "__main__":
    unittest.main()
