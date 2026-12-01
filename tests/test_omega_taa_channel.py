import importlib
import json
import sys
from types import ModuleType

import pytest


@pytest.fixture
def omega_channel_module(monkeypatch):
    channels = ModuleType("channels")
    channels.CommChannel = object
    config = ModuleType("config")
    config.config_get_by_key = lambda key, default="": default
    monkeypatch.setitem(sys.modules, "channels", channels)
    monkeypatch.setitem(sys.modules, "config", config)
    sys.modules.pop("backend.omega_runtime.omega_taa_channel", None)
    return importlib.import_module("backend.omega_runtime.omega_taa_channel")


class FakeSocket:
    def __init__(self):
        self.frames = []

    def send(self, frame):
        self.frames.append(frame)


@pytest.mark.parametrize("message", ["Omega version=v0.1.24", "Omega unknown"])
def test_startup_version_message_does_not_require_a_pending_request(omega_channel_module, message):
    channel = omega_channel_module.OmegaTaaChannel()

    channel.send(message)


def test_send_correlates_one_response_to_each_request(omega_channel_module):
    channel = omega_channel_module.OmegaTaaChannel()
    socket = FakeSocket()
    channel._socket = socket
    channel._requests.put(("request-1", "question"))
    assert channel.receive() == "question"

    channel.send("answer")

    assert json.loads(socket.frames[0]) == {
        "type": "response",
        "request_id": "request-1",
        "text": "answer",
    }
    with pytest.raises(RuntimeError, match="without an active request"):
        channel.send("unexpected")


def test_inference_report_preserves_request_for_final_response(
    omega_channel_module,
):
    channel = omega_channel_module.OmegaTaaChannel()
    socket = FakeSocket()
    channel._socket = socket
    channel._request_id = "request-1"
    sys.modules["channels"]._commchannel = channel

    assert (
        omega_channel_module.report_inference(
            "NAL",
            "deduction",
            "(--> prediction estimate) (stv 1.0 0.9)",
            "(--> estimate not_action_permission) (stv 1.0 0.9)",
            "(--> prediction not_action_permission) (stv 1.0 0.81)",
        )
        == "INFERENCE-RECORDED"
    )
    channel.send("The formal result supports the lesson rule.")

    assert [json.loads(frame) for frame in socket.frames] == [
        {
            "type": "inference",
            "request_id": "request-1",
            "evidence": {
                "engine": "NAL",
                "rule": "deduction",
                "premises": [
                    "(--> prediction estimate) (stv 1.0 0.9)",
                    "(--> estimate not_action_permission) (stv 1.0 0.9)",
                ],
                "result": "(--> prediction not_action_permission) (stv 1.0 0.81)",
            },
        },
        {
            "type": "response",
            "request_id": "request-1",
            "text": "The formal result supports the lesson rule.",
        },
    ]
