"""Proposal originality check (dashboard 'Check Originality').

The prototype shows a simulated 12% result after a 3-second analysis. This is the
reference algorithm for the backend: Jaccard similarity of word sets against the
archive, banded into LOW / MEDIUM / HIGH risk like the archive's sim chips.
"""
from __future__ import annotations

import re

from .archive import ARCHIVE

STOPWORDS = {"a", "an", "the", "and", "or", "of", "for", "to", "with", "in", "on", "that", "uses", "using", "is"}


def tokens(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if w not in STOPWORDS}


def jaccard(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta and not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def risk_band(percent: float) -> str:
    if percent < 25:
        return "LOW"
    if percent < 50:
        return "MEDIUM"
    return "HIGH"


def check(proposal: str, corpus=None) -> dict:
    """Return the closest archived FYP, similarity % and risk band."""
    if not tokens(proposal):
        raise ValueError("Proposal text is empty")
    corpus = ARCHIVE if corpus is None else corpus
    best, best_score = None, 0.0
    for item in corpus:
        score = jaccard(proposal, item["title"] + " " + item["sum"])
        if score > best_score:
            best, best_score = item, score
    pct = round(best_score * 100)
    return {"similarity": pct, "risk": risk_band(pct), "closest": best["title"] if best else None}
