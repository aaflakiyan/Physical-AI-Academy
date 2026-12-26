import pytest
from physical_ai_lab.hardware_capture import Capture, SCHEMA, simulation_commands

def pose(t, x=0., *, device="left", deadman=True, clutch=False):
    return dict(schema=SCHEMA, device=device, frame_id="fixture_tracking",
                time_s=t, position_xyz_m=[x,0.,0.],
                orientation_xyzw=[0.,0.,0.,1.], deadman=deadman, clutch=clutch)

def test_independent_device_timestamps():
    c=Capture()
    c.append(pose(1.))
    c.append(pose(.5,device="right"))
    assert c.report()["counts"] == {"left":1,"right":1}
    assert not c.report()["robot_commands_sent"]
    with pytest.raises(ValueError,match="Non-monotonic"):
        c.append(pose(1.))

def test_deadman_clutch_and_gap_reanchor():
    rows=[pose(0.),pose(.05,.005),pose(.1,.01,clutch=True),
          pose(.15,.015),pose(.2,.02),pose(.4,.025),
          pose(.45,.03,deadman=False),pose(.5,.035)]
    c=simulation_commands(rows,device="left")
    assert [r["deadman"] for r in c] == [False,True,False,False,True,False,False,False]
    assert c[1]["velocity_xy_m_s"] == pytest.approx([.03,0.])
    assert c[5]["velocity_xy_m_s"] == [0.,0.]

def test_overspeed_rejected():
    with pytest.raises(ValueError,match="speed"):
        simulation_commands([pose(0.),pose(.05,1.)],device="left")

def test_frame_change_rejected():
    c=Capture()
    c.append(pose(0.))
    row=pose(.05)
    row["frame_id"]="other"
    with pytest.raises(ValueError,match="frame changed"):
        c.append(row)

def test_read_only_flags_cannot_move():
    rows=[pose(0.,deadman=False,clutch=True),pose(.05,.2,deadman=False,clutch=True)]
    assert all(r["velocity_xy_m_s"]==[0.,0.] for r in simulation_commands(rows,device="left"))
