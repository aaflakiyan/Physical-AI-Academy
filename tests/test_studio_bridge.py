"""Studio 3D shares measured lab state and stays optional."""
from types import SimpleNamespace

import numpy as np
import pytest

from physical_ai_lab.studio_bridge import StudioBridge, StudioUnavailable


class FakeHandle:
    def __init__(self):
        self.published = []
        self.geometry_updates = 0
        self.closed = False
        self.replace = False

    def is_running(self):
        return not self.closed

    def set_model(self, model, data):
        self.geometry_updates += 1

    def sync(self, model, data):
        self.published.append((model, data))
        if self.replace:
            return object(), data
        return model, data

    def close(self):
        self.closed = True


def fake_lab(target=(0.45, 0.35)):
    return SimpleNamespace(
        model=SimpleNamespace(site_pos=np.array([[*target, 0.05]])),
        data=object(),
    )


def test_studio_publishes_same_mujoco_model_and_data():
    bridge = StudioBridge()
    handle = FakeHandle()
    bridge.handle, bridge.scene = handle, "reach"
    lab = fake_lab()
    bridge.sync("reach", lab)
    assert handle.published == [(lab.model, lab.data)]
    assert handle.geometry_updates == 1
    assert bridge.status()["shared_physics_state"]


def test_studio_repacks_target_model_only_when_marker_moves():
    bridge = StudioBridge()
    handle = FakeHandle()
    bridge.handle, bridge.scene = handle, "reach"
    lab = fake_lab()
    bridge.sync("reach", lab)
    bridge.sync("reach", lab)
    assert handle.geometry_updates == 1
    lab.model.site_pos[0, 0] = 0.4
    bridge.sync("reach", lab)
    assert handle.geometry_updates == 2
    assert len(handle.published) == 3


def test_inactive_lab_never_changes_active_studio_scene():
    bridge = StudioBridge()
    handle = FakeHandle()
    bridge.handle, bridge.scene = handle, "reach"
    bridge.sync("plan", fake_lab())
    assert handle.published == []


def test_studio_cannot_replace_robots_without_explicit_lab_choice():
    bridge = StudioBridge()
    handle = FakeHandle()
    handle.replace = True
    bridge.handle, bridge.scene = handle, "reach"
    with pytest.raises(StudioUnavailable, match="replace"):
        bridge.sync("reach", fake_lab())
    assert handle.closed
    assert bridge.scene is None


def test_no_running_studio_does_not_claim_3d_is_available():
    bridge = StudioBridge()
    assert bridge.status()["available"] is False
    assert bridge.status()["shared_physics_state"] is False


def test_missing_studio_does_not_require_core_to_import(monkeypatch):
    import sys
    bridge = StudioBridge()
    monkeypatch.setitem(sys.modules, "mujoco.studio", None)
    with pytest.raises(StudioUnavailable, match="dev,studio"):
        bridge.start("reach", fake_lab())
