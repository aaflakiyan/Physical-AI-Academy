import pytest
from physical_ai_lab.xr_bridge import validate_pose,xr_fixture,retarget

def test_xr_pose_motion_is_bounded_and_clutch_reanchors():
    frames=xr_fixture()
    d=retarget(frames)
    assert len(d["commands"])==120
    assert all(x["velocity_xy_m_s"]==[0.,0.] for i,x in enumerate(d["commands"]) if frames[i]["clutch"] or not frames[i]["trigger"])
    assert d["commands"][55]["velocity_xy_m_s"]==[0.,0.]

def test_pose_invalid_quaternion_or_speed_rejected():
    f=xr_fixture()
    with pytest.raises(ValueError):validate_pose({**f[0],"orientation_xyzw":[0,0,0,2]})
    f[13]["position_xyz_m"]=[2,1,0]
    with pytest.raises(ValueError):retarget(f)

def test_xr_adapter_discloses_no_native_headset():
    assert "synthetic_xr_pose_samples" in retarget(xr_fixture())["input_origin"]


def test_trigger_reenable_reanchors():
    frames=xr_fixture()
    commands=retarget(frames)['commands']
    assert commands[96]['velocity_xy_m_s']==[0.,0.]
