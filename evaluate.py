from sklearn.metrics import classification_report, confusion_matrix
from detector import Detector, test_samples


def evaluate():
    x, y = test_samples()
    baseline = Detector(use_deviations=False)
    print("Raw inputs:")
    print(confusion_matrix(y, baseline.predict(x)))
    print("Standardized deviations and their maximum:")
    detector = Detector()
    pred = detector.predict(x)
    print("Threshold:", round(detector.threshold, 4))
    print("Rows: actual, columns: predicted. Order: normal, anomaly")
    print(confusion_matrix(y, pred))
    print(classification_report(y, pred, target_names=["normal", "anomaly"], digits=3))


if __name__ == "__main__":
    evaluate()
