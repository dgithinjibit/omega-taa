from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from threading import Event as ThreadEvent

import pytest
from fastapi.testclient import TestClient

from backend.ai_curriculum import get_curriculum_step
from backend.main import create_app
from backend.open_cog_education import (
    EducationUnit,
    Event,
    GroundingError,
    LessonConfig,
    TeachingIntent,
    curriculum_atomese,
    ground_intent_with_groq,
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


def test_groq_request_uses_project_user_agent(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self, _limit: int) -> bytes:
            return (
                b'{"choices":[{"message":{"content":"{\\"response\\":\\"Synthetic reply.\\"}"}}]}'
            )

    captured_request = None

    def fake_urlopen(request, timeout):
        nonlocal captured_request
        captured_request = request
        assert timeout == 30
        return FakeResponse()

    monkeypatch.setenv("GROQ_API_KEY", "synthetic-test-key")
    monkeypatch.setattr(
        "backend.open_cog_education.urllib.request.urlopen",
        fake_urlopen,
    )
    intent = TeachingIntent(
        move="question",
        curriculum_step_id="1.1",
        turn=1,
        schematic_id="ask-diagnostic-question",
        goal="invite-a-response",
        demand_score=0.56,
        support_request="question",
    )

    response = ground_intent_with_groq(
        intent,
        get_curriculum_step(6, "1.1"),
        "Synthetic learner input.",
    )

    assert response == "Synthetic reply."
    assert captured_request is not None
    assert captured_request.get_header("User-agent") == "CodeYetuEducationUnit/0.1.0"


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


def test_curriculum_and_auto_scaffold_ground_each_move_and_log_episodes() -> None:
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
    assert [turn.json()["intent"]["demand_score"] for turn in turns] == pytest.approx(
        [0.4, 0.4, 0.4]
    )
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

    episodes = client.get("/api/feed", headers=AUTH_HEADERS).json()
    assert [episode["status"] for episode in episodes] == ["grounded"] * 3
    assert [episode["sti"] for episode in episodes] == [1000, 900, 800]
    assert [episode["lti"] for episode in episodes] == [0, 0, 0]
    assert [episode["learner_input"] for episode in episodes] == [
        "Synthetic input 1.",
        "Synthetic input 2.",
        "Synthetic input 3.",
    ]


@pytest.mark.parametrize(
    ("support_request", "expected_move", "expected_schematic"),
    [
        ("question", "question", "ask-diagnostic-question"),
        ("hint", "hint", "offer-next-step-hint"),
        ("worked_example", "worked-example", "offer-worked-example"),
        ("explain", "explain", "explain-another-way"),
    ],
)
def test_explicit_support_request_selects_and_traces_openpsi_schematic(
    support_request: str,
    expected_move: str,
    expected_schematic: str,
) -> None:
    client = make_client()
    assert make_lesson(client).status_code == 200
    event = make_event()
    event["support_request"] = support_request

    response = client.post("/api/events", json=event, headers=AUTH_HEADERS)

    assert response.status_code == 200
    intent = response.json()["intent"]
    assert intent["move"] == expected_move
    assert intent["schematic_id"] == expected_schematic
    assert intent["support_request"] == support_request
    assert intent["demand_score"] == pytest.approx(0.56)
    assert expected_schematic in response.json()["episode"]["atomese"]


def test_openpsi_does_not_infer_support_request_from_learner_text() -> None:
    client = make_client()
    assert make_lesson(client).status_code == 200
    event = make_event(text="I'm frustrated; give me a worked example.")

    response = client.post("/api/events", json=event, headers=AUTH_HEADERS)

    assert response.status_code == 200
    assert response.json()["intent"]["move"] == "question"
    assert response.json()["intent"]["support_request"] == "auto"
    assert response.json()["intent"]["schematic_id"] == "follow-session-scaffold"


def test_event_rejects_unknown_support_request() -> None:
    client = make_client()
    assert make_lesson(client).status_code == 200
    event = make_event()
    event["support_request"] = "infer_frustration"

    response = client.post("/api/events", json=event, headers=AUTH_HEADERS)

    assert response.status_code == 422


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


def test_adversarial_text_and_grounder_output_stay_isolated_in_atomspace() -> None:
    adversarial_input = ') !(add-atom &self (HackedInput)) "quote"\n\\backslash\r\n$var'
    adversarial_reply = 'Reply ) !(add-atom &self (HackedReply)) "quoted"\n\\line2'
    client = make_client(lambda intent, step, text: adversarial_reply)
    assert make_lesson(client).status_code == 200

    response = client.post(
        "/api/events",
        json=make_event(text=adversarial_input),
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["response"] == adversarial_reply
    assert payload["episode"]["learner_input"] == adversarial_input
    assert payload["grounded_link"]["response"] == adversarial_reply

    education = client.app.state.education
    learner_atoms = education._learners["stu_001"].space.get_atoms()
    assert not any(
        str(atom).startswith("(HackedInput") or str(atom).startswith("(HackedReply")
        for atom in learner_atoms
    )
    episode_atoms = [atom for atom in learner_atoms if str(atom).startswith("(InteractionEpisode ")]
    assert len(episode_atoms) == 1

    follow_up = client.post(
        "/api/events",
        json=make_event(text="Follow-up synthetic message."),
        headers=AUTH_HEADERS,
    )
    assert follow_up.status_code == 200
    assert follow_up.json()["intent"]["move"] == "hint"
    assert follow_up.json()["intent"]["turn"] == 2


def test_episode_eviction_bounds_atomspace_and_feed_at_100() -> None:
    client = make_client()
    assert make_lesson(client).status_code == 200

    for turn in range(1, 106):
        response = client.post(
            "/api/events",
            json=make_event(text=f"Turn {turn} synthetic input."),
            headers=AUTH_HEADERS,
        )
        assert response.status_code == 200

    education = client.app.state.education
    learner = education._learners["stu_001"]
    assert learner.turn_count == 105
    assert len(learner.episodes) == 100
    assert len(learner.episode_records) == 100
    assert learner.episode_records[0].turn == 6
    assert learner.episode_records[-1].turn == 105
    assert learner.episode_records[-1].sti == 0
    assert learner.episode_records[-1].lti == 0

    space_episodes = [
        atom for atom in learner.space.get_atoms() if str(atom).startswith("(InteractionEpisode ")
    ]
    assert len(space_episodes) == 100

    feed = client.get("/api/feed", headers=AUTH_HEADERS).json()
    assert len(feed) == 100
    assert feed[0]["turn"] == 6
    assert feed[-1]["turn"] == 105


def test_education_unit_runs_without_writable_home(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HOME", "/nonexistent-readonly-home")
    monkeypatch.setenv("XDG_CONFIG_HOME", "/nonexistent-readonly-config")
    client = make_client()
    assert make_lesson(client).status_code == 200

    response = client.post("/api/events", json=make_event(), headers=AUTH_HEADERS)

    assert response.status_code == 200
    assert response.json()["intent"]["move"] == "question"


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
