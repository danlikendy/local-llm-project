"""Exercise Flask routes without loading weights or writing to the user's database."""
import importlib.util
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def api(tmp_path, monkeypatch):
    model = SimpleNamespace(llm_model=None)
    monkeypatch.setitem(sys.modules, "hybrid_voicaj_llm",
                        SimpleNamespace(HybridVoicajLLM=lambda: model))
    spec = importlib.util.spec_from_file_location("local_api", Path(__file__).parents[1] / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.DATABASE_PATH = str(tmp_path / "history.db")
    return module


def test_feedback_is_a_record_not_a_training_target(api):
    payload = {"user_input": "Example", "model_output": [{"type": "task"}], "feedback": "Wrong"}
    client = api.app.test_client()
    response = client.post("/api/feedback", json=payload)
    assert response.status_code == 200
    assert response.json["trained"] is False
    assert "improved_output" not in response.json
    with sqlite3.connect(api.DATABASE_PATH) as db:
        assert db.execute("SELECT user_input, feedback FROM feedback").fetchall() == [("Example", "Wrong")]


def test_reject_invalid_feedback(api):
    client = api.app.test_client()
    for value in [[], {}, {"user_input": "test", "feedback": "  "}]:
        assert client.post("/api/feedback", json=value).status_code == 400
    assert client.post("/api/feedback", data="{}", content_type="text/plain").status_code == 400


def test_write_error_never_reports_success(api, tmp_path):
    api.DATABASE_PATH = str(tmp_path)
    response = api.app.test_client().post("/api/feedback", json={"user_input": "x", "feedback": "y"})
    assert response.status_code == 500
    assert "error" in response.json


def test_model_list_tracks_loaded_model(api):
    client = api.app.test_client()
    assert client.get("/api/models").json == {"models": []}
    api.voicaj_llm.llm_model = object()
    assert client.get("/api/models").json["models"][0]["name"] == "microsoft/DialoGPT-small"
