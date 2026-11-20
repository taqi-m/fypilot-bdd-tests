"""TC-D: Activity 4 dependency model, matrix and failure-impact analysis."""
import json
import re

import pytest

from fypilot import dependencies as d

pytestmark = pytest.mark.unit


@pytest.fixture(scope="module")
def js_model(app_dir):
    """Load the REAL model shipped with the web app (assets/js/dependency-model.js).
    scope="module": parsed once and shared by every test in this file."""
    src = (app_dir / "assets/js/dependency-model.js").read_text(encoding="utf-8")
    return json.loads(re.search(r"window\.FYP_DEPS\s*=\s*(\{.*\});", src, re.S).group(1))


def test_python_model_matches_web_app_components(js_model):
    assert {c["id"]: c["name"] for c in js_model["components"]} == d.COMPONENTS


def test_python_model_matches_web_app_dependencies(js_model):
    assert {(x["from"], x["to"]) for x in js_model["deps"]} == set(d.DEPS)


def test_shipped_matrix_is_consistent_with_dependency_list(js_model):
    assert js_model["matrix"] == d.matrix()


def test_no_component_depends_on_itself():
    m = d.matrix()
    assert all(m[i][i] == 0 for i in range(len(m)))


def test_architecture_has_no_circular_dependencies():
    assert d.has_cycle() is False


def test_cycle_detector_finds_a_cycle():
    assert d.has_cycle([("A", "B"), ("B", "C"), ("C", "A")]) is True


def test_shared_ui_core_is_the_most_critical_component():
    fan = {c: d.fan_in(c) for c in d.IDS}
    assert max(fan, key=fan.get) == "C4"
    assert fan["C4"] == 6


@pytest.mark.parametrize("failed, direct, indirect", [
    (["C3"], ["C2"], ["C5", "C6", "C7", "C8", "C9"]),   # Turnstile down cascades through login
    (["C4"], ["C1", "C2", "C6", "C7", "C8", "C9"], ["C5"]),
    (["C5"], ["C6", "C7", "C8", "C9"], []),
    (["C9"], [], []),                                    # a leaf: nothing depends on it
], ids=["turnstile", "ui-core", "session", "archive-leaf"])
def test_failure_impact_analysis(failed, direct, indirect):
    r = d.impact(failed)
    assert r["direct"] == direct
    assert r["indirect"] == indirect
    # every component is classified exactly once
    assert sorted(r["failed"] + r["direct"] + r["indirect"] + r["ok"]) == sorted(d.IDS)


def test_impact_of_unknown_component_raises():
    with pytest.raises(KeyError, match="C42"):
        d.impact(["C42"])
