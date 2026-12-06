"""Route issue titles locally. Run python issue_router.py "dashboard charts blank".
With no title, run fixture checks.
The small hand-written corpus tests behavior only. Tune on labeled tickets before use.
"""
import sys
from collections import Counter
from math import log, sqrt
import re

EXAMPLES = {
    "database": ["mongodb connection timeout", "duplicate key index error", "database connection failed"],
    "frontend": ["dashboard chart blank", "mobile layout broken", "button missing from dashboard"],
    "api": ["invalid request payload", "api returns status 500", "endpoint validation error"],
}
LABELS = [label for label, titles in EXAMPLES.items() for title in titles]
DOCUMENTS = [title.split() for titles in EXAMPLES.values() for title in titles]
FREQUENCY = Counter(word for doc in DOCUMENTS for word in set(doc))


def vector(words):
    weights = {term: count * (1 + log((1 + len(DOCUMENTS)) / (1 + FREQUENCY[term])))
               for term, count in Counter(words).items()}
    norm = sqrt(sum(value ** 2 for value in weights.values())) or 1
    return {term: value / norm for term, value in weights.items()}


INDEX = [vector(doc) for doc in DOCUMENTS]


def route(title):
    query = vector(re.findall(r"\w+", title.casefold()))
    similarities = [sum(value * query.get(term, 0) for term, value in doc.items())
                    for doc in INDEX]
    scores = {}
    for label, score in zip(LABELS, similarities):
        scores[label] = max(scores.get(label, 0), float(score))
    best, second, *_ = sorted(scores, key=scores.get, reverse=True)
    if scores[best] < 0.25 or scores[best] - scores[second] < 0.08:
        return "review"
    return best


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(route(" ".join(sys.argv[1:])))
    else:
        for title, expected in [
            ("mongodb timeout", "database"), ("blank dashboard", "frontend"),
            ("invalid payload", "api"), ("coffee machine", "review"), ("", "review")
        ]:
            assert route(title) == expected, title
        print("5 routing checks passed")
