import pytest
pytest.importorskip("mujoco")
from physical_ai_lab.teleoperation import replay,fixture_commands

def test_teleop_controls_mujoco_with_clutch_and_deadman():
    r=replay(fixture_commands())
    assert len(r["trace"])==120
    assert r["deadman_and_clutch_enforced"]
    assert all(t["held"] for t in r["trace"] if t["clutch"] or not t["deadman"])
    assert all(abs(x)<3.13 for t in r["trace"] for x in t["joint_positions_rad"])


def test_stale_input_gap_is_rejected():
    from physical_ai_lab.teleoperation import command
    with pytest.raises(ValueError,match='Stale/disconnected'):
        replay([command(0,.02,0),command(.3,.02,0)])
