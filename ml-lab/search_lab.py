"""Compare token and character retrieval on synthetic developer search queries."""
from collections import Counter
from math import sqrt
import re


def encode(text, mode):
    words = re.findall(r"[a-z0-9]+", text.lower())
    if mode == "words":
        return Counter(words)
    return Counter(word[i:i+3] for word in words for i in range(len(word) - 2))


def similarity(a, b):
    norm = sqrt(sum(x*x for x in a.values()) * sum(x*x for x in b.values()))
    return sum(count * b[token] for token, count in a.items()) / norm if norm else 0


def rank(query, documents, mode):
    vector = encode(query, mode)
    scores = [(similarity(vector, encode(doc, mode)), doc) for doc in documents]
    return [doc for score, doc in sorted(scores, reverse=True) if score > 0]


if __name__ == "__main__":
    documents = ["reset password", "export report", "create project", "archive task",
                 "invite member", "restore backup", "update billing", "search dashboard"]
    queries = ["pasword", "exprt", "projet", "archve", "membber", "bakup", "biling", "dashbord"]
    for mode in ("words", "trigrams"):
        assert not rank("", documents, mode)
        for group, examples in [("clean", [doc.split()[-1] for doc in documents]),
                                ("typos", queries)]:
            hits = sum(rank(query, documents, mode)[:1] == [target]
                       for query, target in zip(examples, documents, strict=True))
            print(mode, group, hits, "/", len(examples))
