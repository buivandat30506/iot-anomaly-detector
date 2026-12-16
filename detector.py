"""Score individual readings, with a separate calibration split for the cutoff."""
import numpy as np
from sklearn.ensemble import IsolationForest


def normal_samples(n, seed):
    rng = np.random.default_rng(seed)
    temperature = rng.normal(27, 1.6, n)
    humidity = 65 - 1.8 * (temperature - 27) + rng.normal(0, 3.5, n)
    distance = rng.normal(80, 7, n)
    return np.column_stack((temperature, humidity, distance))


def test_samples(seed=31):
    """Add shifts of varying sizes to one of the three channels per event."""
    readings = normal_samples(600, seed=seed)
    rng = np.random.default_rng(seed + 1)
    labels = np.zeros(len(readings), dtype=int)
    rows = rng.choice(len(readings), 60, replace=False)
    labels[rows] = 1
    channels = rng.permutation(np.repeat([0, 1, 2], 20))
    shifts = rng.uniform(2, 6, len(rows)) * rng.choice([-1, 1], len(rows))
    readings[rows, channels] += shifts * np.array([1.6, 4.5, 7])[channels]
    return readings, labels


class Detector:
    def __init__(self, use_deviations=True):
        self.use_deviations = use_deviations
        self.model = IsolationForest(n_estimators=100, random_state=42)
        train = normal_samples(1500, seed=1)
        self.mean = train.mean(axis=0)
        self.std = train.std(axis=0)
        self.model.fit(self.features(train))
        calibration = normal_samples(500, seed=2)
        self.threshold = np.quantile(self.scores(calibration), 0.98)

    def features(self, readings):
        if not self.use_deviations:
            return readings
        # Highlight a single sensor spike even when the other channels are quiet.
        deviations = np.abs((np.asarray(readings) - self.mean) / self.std)
        return np.column_stack((deviations, deviations.max(axis=1)))

    def scores(self, readings):
        # sklearn assigns lower scores to outliers. Invert for display.
        return -self.model.score_samples(self.features(readings))

    def predict(self, readings):
        return (self.scores(readings) > self.threshold).astype(int)


def parse_reading(text):
    values = [float(v) for v in text.split(",")]
    if len(values) != 3 or not np.isfinite(values).all():
        raise ValueError("Cần ba giá trị hữu hạn.")
    if not (-40 <= values[0] <= 80 and 0 <= values[1] <= 100 and 2 <= values[2] <= 400):
        raise ValueError("Ngoài dải đo của cảm biến.")
    return values
