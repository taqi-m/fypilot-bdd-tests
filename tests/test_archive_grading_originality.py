"""TC-R / TC-G / TC-O: archive search, rubric grading and originality check."""
import pytest

from fypilot import archive, grading, originality
from fypilot.utils import esc, initials, pretty_size

pytestmark = pytest.mark.unit


# ---- Archive --------------------------------------------------------------- #
@pytest.mark.parametrize("query, category, expected_ids", [
    ("", "all", [1, 2, 3, 4, 5, 6, 7]),
    ("phishing", "all", [3]),
    ("PHISHING", "all", [3]),               # case-insensitive
    ("dashboard", "all", [4, 6]),           # matches summary text, not only titles
    ("", "cs", [3, 7]),
    ("auth", "cs", [7]),
    ("blockchain", "all", []),
])
def test_archive_search_and_filter(query, category, expected_ids):
    assert [a["id"] for a in archive.search(query, category)] == expected_ids


def test_archive_unknown_category_raises():
    with pytest.raises(ValueError, match="Unknown category"):
        archive.search("", "music")


def test_archive_details_lookup():
    assert archive.get_project(1)["sup"] == "Dr. Tahir"
    with pytest.raises(LookupError):
        archive.get_project(99)


@pytest.mark.parametrize("n, label", [(0, "0 projects shown"), (1, "1 project shown"), (7, "7 projects shown")])
def test_archive_count_label_singular_plural(n, label):
    assert archive.count_label(n) == label


# ---- Grading --------------------------------------------------------------- #
DEFAULT_SCORES = dict(zip(grading.RUBRIC, [17, 15, 16, 18, 16]))   # supervisor.html defaults


def test_default_rubric_scores_total_82_grade_a():
    total = grading.rubric_total(DEFAULT_SCORES)
    assert total == 82
    assert grading.letter_grade(total) == "A"


@pytest.mark.parametrize("total, grade", [
    (100, "A+"), (85, "A+"), (84, "A"), (75, "A"), (74, "B"),
    (65, "B"), (64, "C"), (50, "C"), (49, "F"), (0, "F"),
])
def test_letter_grade_boundaries(total, grade):
    assert grading.letter_grade(total) == grade


@pytest.mark.parametrize("change, error", [
    ({"Feasibility": 21}, ValueError),
    ({"Feasibility": -1}, ValueError),
    ({"Feasibility": 9.5}, TypeError),
    ({"Feasibility": True}, TypeError),
    ({"Creativity": 10}, KeyError),
])
def test_rubric_rejects_invalid_scores(change, error):
    with pytest.raises(error):
        grading.rubric_total({**DEFAULT_SCORES, **change})


def test_rubric_requires_every_criterion():
    with pytest.raises(KeyError, match="Missing"):
        grading.rubric_total({"Feasibility": 10})


def test_letter_grade_out_of_range():
    with pytest.raises(ValueError):
        grading.letter_grade(101)


# ---- Originality ------------------------------------------------------------ #
def test_original_proposal_is_low_risk():
    r = originality.check("Automated FYP lifecycle management with milestone tracking and library archiving")
    assert r["risk"] == "LOW"


def test_copied_proposal_is_high_risk():
    copy = archive.ARCHIVE[2]["title"] + " " + archive.ARCHIVE[2]["sum"]
    r = originality.check(copy)
    assert r["similarity"] == 100
    assert r["risk"] == "HIGH"
    assert r["closest"].startswith("PhishGuard")


def test_jaccard_is_symmetric_and_bounded():
    a, b = "iot crop health sensors", "crop sensors for farmers"
    assert originality.jaccard(a, b) == pytest.approx(originality.jaccard(b, a))
    assert 0.0 <= originality.jaccard(a, b) <= 1.0


@pytest.mark.parametrize("pct, band", [(0, "LOW"), (24, "LOW"), (25, "MEDIUM"), (49, "MEDIUM"), (50, "HIGH")])
def test_risk_bands(pct, band):
    assert originality.risk_band(pct) == band


@pytest.mark.parametrize("text", ["", "   ", "the and of"])
def test_empty_proposal_rejected(text):
    with pytest.raises(ValueError):
        originality.check(text)


def test_jaccard_of_two_empty_texts_is_zero():
    assert originality.jaccard("", "") == 0.0


# ---- Utilities -------------------------------------------------------------- #
@pytest.mark.security
@pytest.mark.parametrize("raw, safe", [
    ('<script>alert("x")</script>', "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;"),
    ("Tom & Jerry", "Tom &amp; Jerry"),
    (None, ""),
    (45000, "45000"),
])
def test_esc_neutralises_html(raw, safe):
    assert esc(raw) == safe


@pytest.mark.parametrize("name, out", [("M. Waqas", "MW"), ("dr tahir ali", "DT"), ("Taqi", "T"), ("  ", "")])
def test_initials(name, out):
    assert initials(name) == out


@pytest.mark.parametrize("size, out", [(0, "0 B"), (1023, "1023 B"), (1024, "1 KB"), (2_621_440, "2.5 MB")])
def test_pretty_size(size, out):
    assert pretty_size(size) == out


def test_pretty_size_negative():
    with pytest.raises(ValueError):
        pretty_size(-1)
