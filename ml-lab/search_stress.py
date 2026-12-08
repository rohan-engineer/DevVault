"""Stress-test command retrieval with paired typos and requests needing review."""
import argparse
import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from search_lab import encode, similarity

# Each noun has two supported actions and one deliberately unsupported action.
FAMILIES = (
    ("password", "reset", "change", "export"),
    ("report", "export", "schedule", "archive"),
    ("project", "create", "archive", "invite"),
    ("member", "invite", "remove", "restore"),
    ("backup", "restore", "download", "schedule"),
    ("dashboard", "share", "rename", "reset"),
)
CATALOG = tuple(f"{verb} {noun}" for noun, a, b, _ in FAMILIES for verb in (a, b))
MIN_SCORE = 0.55
MIN_MARGIN = 0.12


def cases():
    """Keep targets fixed while perturbing only the distinguishing verb."""
    for noun, a, b, unsupported in FAMILIES:
        for verb in (a, b):
            target = f"{verb} {noun}"
            i = len(verb) // 2
            deletion = verb[:i] + verb[i + 1:]
            swap = verb[:i] + verb[i + 1] + verb[i] + verb[i + 2:]
            yield "Clean", target, target
            yield "Deletion", f"{deletion} {noun}", target
            yield "Transposition", f"{swap} {noun}", target
        yield "Ambiguous", noun, None
        yield "Unsupported", f"{unsupported} {noun}", None


@dataclass(frozen=True)
class Result:
    group: str
    query: str
    target: str | None
    first: str
    second: str
    score: float
    runner_up: float

    def decide(self, guarded=True):
        if self.score <= 0:
            return None
        if guarded:
            gap = self.score - self.runner_up
            if self.score < MIN_SCORE or gap <= 0 or gap < MIN_MARGIN:
                return None
        return self.first


def evaluate(mode="trigrams", catalog=CATALOG):
    vectors = {command: encode(command, mode) for command in catalog}
    for group, query, target in cases():
        vector = encode(query, mode)
        # Match search_lab.rank's deterministic, descending title tie-break.
        scores = sorted(
            ((similarity(vector, doc), name) for name, doc in vectors.items()),
            reverse=True,
        )
        (best, first), (next_best, second) = scores[:2]
        yield Result(group, query, target, first, second, best, next_best)


def summarize(rows, guarded):
    counts = Counter()
    for row in rows:
        prediction = row.decide(guarded)
        if row.target is None:
            counts["review" if prediction is None else "false_accept"] += 1
        elif prediction is None:
            counts["missed"] += 1
        else:
            counts["correct" if prediction == row.target else "wrong"] += 1
    return counts


def write_report(rows, destination):
    template = Path(__file__).with_name("search_report.html")
    if destination.suffix.lower() != ".html" or destination.resolve() == template.resolve():
        raise ValueError("Choose a separate .html file for the generated report.")
    page = template.read_text(encoding="utf-8")
    if page.count("__SEARCH_ROWS__") != 1:
        raise ValueError("Expected one dataset placeholder in search_report.html")
    data = json.dumps([asdict(row) for row in rows], allow_nan=False).replace("<", r"\u003c")
    with destination.open("x", encoding="utf-8") as output:
        output.write(page.replace("__SEARCH_ROWS__", data))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Create a new offline HTML report.")
    args = parser.parse_args()
    trigrams = list(evaluate())
    print("Policy              Correct   Wrong  Missed  False accepts  Correct reviews")
    for name, rows, guarded in (
        ("Whole words", list(evaluate("words")), False),
        ("Trigrams", trigrams, False),
        ("Guarded trigrams", trigrams, True),
    ):
        c = summarize(rows, guarded)
        print(f"{name:18} {c['correct']:8} {c['wrong']:7} {c['missed']:7}"
              f" {c['false_accept']:14} {c['review']:16}")
    if args.report:
        write_report(trigrams, args.report)


if __name__ == "__main__":
    main()
