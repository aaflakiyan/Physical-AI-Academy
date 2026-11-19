import pytest
from physical_ai_lab.replay_cli import SCENARIOS, replay_result

def test_replay_scenarios_exactly_three():
    assert SCENARIOS==("nominal","no_grip","no_transfer")

def test_reject_unsupported_scenario_before_simulation():
    with pytest.raises(ValueError):
        replay_result("pretend_success")
