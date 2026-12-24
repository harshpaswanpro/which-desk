"""Two ways to choose a desk: a list of keywords, and a small model that learns from examples."""
import math
import re

import numpy as np
from sklearn.linear_model import LogisticRegression

from .messages import DESKS

WORDS = {
 "refund": ["refund", "money", "paisa", "cancel", "return", "payment"],
 "delivery": ["deliver", "courier", "tracking", "parcel", "late", "arrive"],
 "size": ["size", "bigger", "smaller", "exchange", "fit"],
 "broken": ["broke", "damage", "torn", "defect", "quality"],
 "question": ["can i", "is the", "do you", "which", "how much", "warranty"],
}


def keywords(text):
    t = text.lower()
    for desk, words in WORDS.items():
        if any(w in t for w in words):
            return desk
    return "other"


def pieces(text):
    """Whole words, pairs of words, and three- and four-letter parts, so that typos still match."""
    w = re.findall(r"[a-z]+|\d+", text.lower())
    w = ["0" if x.isdigit() else x for x in w]
    out = ["w " + x for x in w] + ["p " + a + " " + b for a, b in zip(w, w[1:])]
    for x in w:
        y = f"<{x}>"
        out += ["c " + y[i:i + n] for n in (3, 4) for i in range(len(y) - n + 1)]
    return out


def train(rows, c=6.0, keep=2):
    count = {}
    docs = [set(pieces(t)) for t, _ in rows]
    for d in docs:
        for p in d:
            count[p] = count.get(p, 0) + 1
    vocab = sorted(p for p, n in count.items() if n >= keep)
    idf = {p: math.log((1 + len(rows)) / (1 + count[p])) + 1 for p in vocab}
    X = np.array([vector(t, vocab, idf) for t, _ in rows])
    m = LogisticRegression(C=c, max_iter=2000).fit(X, [DESKS.index(d) for _, d in rows])
    return {"weights": {p: [round(float(m.coef_[k][i] * idf[p]), 3) for k in range(len(DESKS))] for i, p in enumerate(vocab)}, "idf": {p: round(idf[p], 4) for p in vocab}, "bias": [round(float(b), 4) for b in m.intercept_]}


def vector(text, vocab, idf):
    have = set(pieces(text)) & idf.keys()
    n = math.sqrt(sum(idf[p] ** 2 for p in have)) or 1
    return [idf[p] / n if p in have else 0.0 for p in vocab]


def choose(m, text):
    """The desk and how sure the model is, from 0 to 1."""
    have = [p for p in dict.fromkeys(pieces(text)) if p in m["idf"]]
    n = math.sqrt(sum(m["idf"][p] ** 2 for p in have)) or 1
    s = [b + sum(m["weights"][p][k] for p in have) / n for k, b in enumerate(m["bias"])]
    e = [math.exp(x - max(s)) for x in s]
    k = max(range(len(s)), key=lambda i: s[i])
    return DESKS[k], e[k] / sum(e)
