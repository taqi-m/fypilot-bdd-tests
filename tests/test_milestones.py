"""TC-M: milestone tracker. Written in xUnit style to show setup/teardown methods."""
import pytest

from fypilot.milestones import STAGES, MilestonesComplete, MilestoneTracker


@pytest.mark.unit
class TestMilestoneTracker:
    """setup_method / teardown_method run before / after EVERY test in this class."""

    def setup_method(self, method):
        self.tracker = MilestoneTracker()          # prototype state: Proposal done, Mid-Eval active

    def teardown_method(self, method):
        del self.tracker

    def test_initial_state_matches_prototype(self):
        assert self.tracker.status() == ["done", "active", "pending", "pending"]
        assert self.tracker.percent == 50
        assert self.tracker.label == "Current Stage: Mid-Eval (In Progress — 50% complete)"

    def test_upload_advances_to_final_eval(self):
        self.tracker.advance()
        assert STAGES[self.tracker.active_index] == "Final Eval"
        assert self.tracker.percent == 75

    def test_reaching_the_end_shows_congratulations(self):
        for _ in range(3):                     # Mid-Eval -> Final Eval -> Library Pledge -> done
            self.tracker.advance()
        assert self.tracker.done
        assert self.tracker.percent == 100
        assert "congratulations" in self.tracker.label

    def test_advancing_past_the_end_raises(self):
        for _ in range(3):
            self.tracker.advance()
        with pytest.raises(MilestonesComplete):
            self.tracker.advance()


@pytest.mark.unit
@pytest.mark.parametrize("start, percent", [(0, 25), (1, 50), (2, 75), (3, 100), (4, 100)])
def test_percentage_for_every_stage(start, percent):
    assert MilestoneTracker(start).percent == percent


@pytest.mark.unit
@pytest.mark.parametrize("bad", [-1, 5, 99])
def test_invalid_start_index_rejected(bad):
    with pytest.raises(ValueError):
        MilestoneTracker(bad)
