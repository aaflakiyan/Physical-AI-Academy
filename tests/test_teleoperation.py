import pytest
from physical_ai_lab.teleoperation import command,validate_command,fixture_commands

def test_clutch_deadman_and_time_schema():
    cs=fixture_commands()
    assert len(cs)==120
    assert any(c["clutch"] for c in cs) and any(not c["deadman"] for c in cs)
    validate_command(cs[1],cs[0]["time_s"])
    with pytest.raises(ValueError):validate_command(cs[0],cs[1]["time_s"])

def test_unsafe_or_malformed_teleop_rejected():
    p=command(0,1,0)
    with pytest.raises(ValueError):validate_command(p)
    with pytest.raises(ValueError):validate_command({**command(0,.01,0),"secret":1})
    with pytest.raises(ValueError):validate_command({**command(0,.01,0),"deadman":"true"})
