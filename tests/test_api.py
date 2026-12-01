from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from threading import Event as ThreadEvent

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.open_cog_education import (
    EducationUnit,
    Event,
    GroundingError,
    LessonConfig,
    curriculum_atomese,
)

API_TOKEN = "test-api-secret"
AUTH_HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}


@pytest.fixture(autouse=True)
def isolate_test_host_allowlist(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(
        "EDUCATION_ALLOWED_HOSTS",
        "localhost,127.0.0.1,host.docker.internal,testserver",
    )


def make_client(grounder=None) -> TestClient:
    return TestClient(
        create_app(
            api_token=API_TOKEN,
            grounder=grounder or (lambda intent, step, text: f"{intent.move}: {text}"),
        )
    )


def make_event(student_id: str = "stu_001", text: str = "Synthetic learner question.") -> dict:
    return {
        "student_id": student_id,
        "timestamp": datetime(2026, 11, 12, 10, 0, tzinfo=timezone.utc).isoformat(),
        "text": text,
        "source": "chat",
    }


def make_lesson(client: TestClient, student_ids: list[str] | None = None):
    return client.post(
        "/api/lesson",
        json={
            "lesson_id": "lesson_api",
            "student_ids": student_ids or ["stu_001"],
            "grade_level": 6,
            "curriculum_step_id": "1.1",
        },
        headers=AUTH_HEADERS,
    )


def test_curriculum_json_import_is_deterministic_and_preserves_step_ids() -> None:
    first_import = tuple(str(atom) for atom in curriculum_atomese())
    second_import = tuple(str(atom) for atom in curriculum_atomese())

    assert first_import == second_import
    assert any("CurriculumStep" in atom and "1.1" in atom for atom in first_import)
    assert any("LearningOutcome" in atom and "1.1" in atom for atom in first_import)


def test_health_reports_the_sole_opencog_runtime() -> None:
    client = make_client()

    response = client.get("/api/health", headers=AUTH_HEADERS)

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "codey-education-unit",
        "runtime": "OpenCog Hyperon/MeTTa",
        "runtime_ready": True,
        "lesson_active": False,
        "paused": False,
    }


def test_curriculum_and_socratic_policy_ground_each_move_and_log_episodes() -> None:
    grounding_calls: list[tuple[str, str, str]] = []

    def grounder(intent, step, learner_input):
        grounding_calls.append((intent.move, step.sub_strand_id, learner_input))
        return f"Grounded {intent.move} for {step.sub_strand_name}."

    client = make_client(grounder)
    lesson = make_lesson(client)
    assert lesson.status_code == 200
    assert lesson.json()["learning_objectives"][0].startswith("identify examples")

    turns = [
        client.post(
            "/api/events",
            json=make_event(text=f"Synthetic input {turn}."),
            headers=AUTH_HEADERS,
        )
        for turn in range(1, 4)
    ]

    assert [turn.json()["intent"]["move"] for turn in turns] == [
        "question",
        "hint",
        "explain",
    ]
    assert [turn.json()["intent"]["turn"] for turn in turns] == [1, 2, 3]
    assert all(turn.json()["runtime"] == "OpenCog Hyperon/MeTTa" for turn in turns)
    assert all(turn.json()["grounded_link"]["type"] == "GroundedLink" for turn in turns)
    assert all(
        "(GroundedLink (TeachingIntent" in turn.json()["grounded_link"]["atomese"] for turn in turns
    )
    assert [turn.json()["episode"]["sti"] for turn in turns] == [1000, 900, 800]
    assert [turn.json()["episode"]["lti"] for turn in turns] == [0, 0, 0]
    assert all("InteractionEpisode" in turn.json()["episode"]["atomese"] for turn in turns)
    assert grounding_calls == [
        ("question", "1.1", "Synthetic input 1."),
        ("hint", "1.1", "Synthetic input 2."),
        ("explain", "1.1", "Synthetic input 3."),
    ]

    atoms = client.app.state.education._learners["stu_001"].space.get_atoms()
    atom_text = [str(atom) for atom in atoms]
    assert sum(atom.startswith("(InteractionEpisode") for atom in atom_text) == 3
    assert not any(atom.startswith("(GroundedLink") for atom in atom_text)
    assert not any(atom.startswith("(TeachingIntent") for atom in atom_text)

    episodes = client.get("/api/feed", headers=AUTH_HEADERS).json()
    assert [episode["status"] for episode in episodes] == ["grounded"] * 3
    assert [episode["sti"] for episode in episodes] == [1000, 900, 800]
    assert [episode["lti"] for episode in episodes] == [0, 0, 0]
    assert [episode["learner_input"] for episode in episodes] == [
        "Synthetic input 1.",
        "Synthetic input 2.",
        "Synthetic input 3.",
    ]


def test_learner_atomspaces_are_isolated_and_end_session_clears_them() -> None:
    client = make_client()
    assert make_lesson(client, ["stu_001", "stu_002"]).status_code == 200

    first = client.post("/api/events", json=make_event("stu_001"), headers=AUTH_HEADERS)
    second = client.post("/api/events", json=make_event("stu_002"), headers=AUTH_HEADERS)

    assert first.json()["intent"]["turn"] == 1
    assert second.json()["intent"]["turn"] == 1
    assert first.json()["intent"]["move"] == second.json()["intent"]["move"] == "question"
    assert len(client.get("/api/feed", headers=AUTH_HEADERS).json()) == 2

    ended = client.post("/api/end-session", headers=AUTH_HEADERS)
    assert ended.status_code == 200
    assert ended.json() == {"ended": True}
    assert client.get("/api/feed", headers=AUTH_HEADERS).json() == []
    assert client.post("/api/events", json=make_event(), headers=AUTH_HEADERS).status_code == 409


def test_end_session_waits_for_an_in_flight_interaction_before_clearing() -> None:
    grounding_started = ThreadEvent()
    release_grounding = ThreadEvent()

    def blocking_grounder(intent, step, learner_input):
        grounding_started.set()
        if not release_grounding.wait(timeout=5):
            raise GroundingError("Synthetic grounding timeout.")
        return "Synthetic grounded response."

    education = EducationUnit(grounder=blocking_grounder)
    lesson = LessonConfig(
        lesson_id="lesson_concurrent",
        student_ids={"stu_001"},
        grade_level=6,
        curriculum_step_id="1.1",
    )
    event = Event(
        student_id="stu_001",
        timestamp=datetime.now(timezone.utc),
        text="Synthetic question.",
        source="chat",
    )

    async def exercise_session_end() -> None:
        await education.start_lesson(lesson)
        tutoring = asyncio.create_task(education.tutor(event))
        ending = None
        try:
            assert await asyncio.to_thread(grounding_started.wait, 2)
            ending = asyncio.create_task(education.end_lesson())
            await asyncio.sleep(0)
            assert not ending.done()
        finally:
            release_grounding.set()
        await tutoring
        if ending is not None:
            await ending
        assert education.lesson is None
        assert education.feed == ()

    asyncio.run(exercise_session_end())


def test_lesson_rejects_missing_or_unknown_curriculum_selection() -> None:
    client = make_client()

    missing_step = client.post(
        "/api/lesson",
        json={"lesson_id": "legacy", "student_ids": ["stu_001"]},
        headers=AUTH_HEADERS,
    )
    assert missing_step.status_code == 422

    unknown_step = client.post(
        "/api/lesson",
        json={
            "lesson_id": "unknown",
            "student_ids": ["stu_001"],
            "grade_level": 6,
            "curriculum_step_id": "99.99",
        },
        headers=AUTH_HEADERS,
    )
    assert unknown_step.status_code == 422
    assert "not available for Grade 6" in unknown_step.json()["detail"]


def test_grounding_failure_is_explicit_and_records_a_failed_episode() -> None:
    def failing_grounder(intent, step, learner_input):
        raise GroundingError("Synthetic provider failure.")

    client = make_client(failing_grounder)
    assert make_lesson(client).status_code == 200

    response = client.post("/api/events", json=make_event(), headers=AUTH_HEADERS)

    assert response.status_code == 502
    assert response.json()["detail"] == "Synthetic provider failure."
    episode = client.get("/api/feed", headers=AUTH_HEADERS).json()[0]
    assert episode["status"] == "grounding_failed"
    assert episode["response"] is None
    assert episode["intent"]["move"] == "question"


@pytest.mark.parametrize("invalid_response", ["   ", None, 42])
def test_invalid_grounding_output_is_explicit_and_logged(invalid_response) -> None:
    client = make_client(lambda intent, step, learner_input: invalid_response)
    assert make_lesson(client).status_code == 200

    response = client.post("/api/events", json=make_event(), headers=AUTH_HEADERS)

    assert response.status_code == 502
    assert response.json()["detail"] == "The grounding function returned invalid text."
    episode = client.get("/api/feed", headers=AUTH_HEADERS).json()[0]
    assert episode["status"] == "grounding_failed"
    assert episode["response"] is None


def test_pause_and_roster_checks_block_tutoring() -> None:
    client = make_client()
    assert make_lesson(client).status_code == 200

    outside_roster = client.post(
        "/api/events",
        json=make_event("outside_roster"),
        headers=AUTH_HEADERS,
    )
    assert outside_roster.status_code == 422

    assert client.post(
        "/api/pause",
        json={"paused": True},
        headers=AUTH_HEADERS,
    ).json() == {"paused": True}
    paused = client.post("/api/events", json=make_event(), headers=AUTH_HEADERS)
    assert paused.status_code == 409


def test_http_api_requires_bearer_token_on_all_routes() -> None:
    client = make_client()
    lesson = {
        "lesson_id": "lesson",
        "student_ids": ["stu_001"],
        "grade_level": 6,
        "curriculum_step_id": "1.1",
    }
    event = make_event()
    responses = (
        client.get("/api/health"),
        client.get("/api/feed"),
        client.post("/api/lesson", json=lesson),
        client.post("/api/events", json=event),
        client.post("/api/pause", json={"paused": True}),
        client.post("/api/end-session"),
    )

    assert all(response.status_code == 401 for response in responses)


def test_http_api_fails_closed_when_api_token_is_not_configured() -> None:
    client = TestClient(create_app(api_token="", grounder=lambda intent, step, text: text))

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "EDUCATION_API_TOKEN is not configured."


def test_cors_preflight_allows_bearer_auth_from_configured_demo_origin() -> None:
    client = TestClient(
        create_app(
            api_token=API_TOKEN,
            cors_origins=("http://localhost:5173",),
            grounder=lambda intent, step, text: text,
        )
    )

    response = client.options(
        "/api/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_http_api_rejects_untrusted_host_header() -> None:
    client = TestClient(
        create_app(
            api_token=API_TOKEN,
            allowed_hosts=("localhost",),
            grounder=lambda intent, step, text: text,
        )
    )

    response = client.get(
        "/api/health",
        headers={**AUTH_HEADERS, "Host": "untrusted.example"},
    )

    assert response.status_code == 400


def test_http_api_rejects_wildcard_cors_configuration() -> None:
    with pytest.raises(ValueError, match="must not contain a wildcard"):
        create_app(
            api_token=API_TOKEN,
            cors_origins=("*",),
            grounder=lambda intent, step, text: text,
        )
