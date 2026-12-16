import unittest
import numpy as np
from detector import Detector, parse_reading, test_samples


class DetectorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.detector = Detector()

    def test_inputs(self):
        self.assertEqual(parse_reading("27, 65, 80"), [27, 65, 80])
        for text in ["", "20,50", "27,nan,80", "20,105,40", "20,30,inf", "20,30,-1"]:
            with self.assertRaises(ValueError):
                parse_reading(text)

    def test_center_and_extreme(self):
        pred = self.detector.predict([[27, 65, 80], [43, 20, 180]])
        np.testing.assert_array_equal(pred, [0, 1])

    def test_sample_counts(self):
        x, y = test_samples()
        self.assertEqual(x.shape, (600, 3))
        self.assertEqual(y.sum(), 60)
        np.testing.assert_array_equal(test_samples()[0], x)
