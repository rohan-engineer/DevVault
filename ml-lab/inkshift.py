"""How much does a one-pixel shift hurt handwriting recognition?"""
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split


def shift(images, offset):
    padded = np.pad(images, ((0, 0), (0, 0), (1, 1)))
    return padded[:, :, 1-offset:9-offset]


def run():
    images, labels = load_digits(return_X_y=True)
    train, test, y, truth = train_test_split(
        images.reshape(-1, 8, 8) / 16, labels, stratify=labels,
        test_size=0.25, random_state=42)
    for offsets in ([0], [-1, 0, 1]):
        expanded = np.concatenate([shift(train, d) for d in offsets])
        model = LogisticRegression(max_iter=500).fit(
            expanded.reshape(-1, 64), np.tile(y, len(offsets)))
        for d in (0, 1, -1):
            score = model.score(shift(test, d).reshape(-1, 64), truth)
            print(f"Training {offsets}, test shift {d:+}: {score:.2%}")


if __name__ == "__main__":
    run()
