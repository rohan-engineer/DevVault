"""Detect unexpected traffic spikes with a seasonal residual model."""
import numpy as np
from sklearn.metrics import precision_score, recall_score


def run(seed=42):
    rng = np.random.default_rng(seed)
    hours = np.arange(24 * 60)
    traffic = 100 + 45 * np.sin(hours * np.pi / 12) + rng.normal(0, 5, len(hours))
    train, test = np.split(traffic, [24 * 40])
    truth = np.zeros(len(test), dtype=bool)
    truth[rng.choice(len(test), 20, replace=False)] = True
    test[truth] += rng.uniform(12, 35, truth.sum())
    seasonal = np.median(train.reshape(-1, 24), axis=0)
    for name, pattern in [("Global", np.full(24, np.median(train))),
                          ("Hourly", seasonal)]:
        residuals = train - np.resize(pattern, len(train))
        threshold = np.quantile(residuals, .99)
        flags = test - np.resize(pattern, len(test)) > threshold
        precision = precision_score(truth, flags, zero_division=0)
        recall = recall_score(truth, flags)
        print(f"{name}: precision {precision:.1%}, recall {recall:.1%}, false alerts {(flags & ~truth).sum()}")


if __name__ == "__main__":
    run()
