# Codey Education Unit — Product and Technical Specification

**Status:** Draft MVP contract; Hyperon/MeTTa is the selected sole runtime,
with explicit Atomese metadata links for GroundedLink, STI, and LTI  
**Version:** 0.1  
**Date:** 2026-12-01  
**Intended use:** Align on the Education Unit behavior, runtime boundary, and
remaining gates before connecting it to a robot.

## 1. Purpose

Build an optional, teacher-supervised education capability that lets Codey
support a learner through short, patient, curriculum-grounded practice. It
should help a student explore, build, explain, and debug; it must not replace a
teacher, claim to know a child's ability or emotional state, or take control of
the robot.

The **Education Unit** is a bounded cognitive component, not a claim that the
repository contains an AtomSpace/DAS learner model, ECAN, or a Hyperon
MindAgent. Its MVP uses Hyperon/MeTTa as the sole runtime and isolates
education-specific policy and data from general-purpose agent capabilities.

### Product outcome

For an educator-approved lesson, a learner can:

1. Explore one clear learning outcome at a time.
2. Receive a question, then a hint, then an explanation when appropriate.
3. Try, change, and debug an idea without being graded or shamed.
4. See a useful connection between a concept and a project or physical
   demonstration.
5. Ask for a teacher when the question is outside the approved lesson or the
   system is unsure.

The teacher remains responsible for curriculum choice, activity supervision,
and decisions about the learner.

## 2. Audience and product boundaries

### Users

- **Learner:** practices a teacher-selected concept or project with Codey.
- **Teacher:** selects or approves the lesson, observes the interaction, and
  can pause or stop it.
- **Operator/integrator:** configures the service, runtime, privacy boundary,
  and any approved Codey connection.

### The Education Unit is

- An optional, curriculum-scoped co-tutor for guided practice.
- A source of explanations, prompts, hints, and low-stakes formative feedback.
- A component that can run in a teacher-controlled session and report its
  response and any formal reasoning evidence separately.

### The Education Unit is not

- A replacement teacher, school information system, or autonomous assessor.
- A diagnosis, emotion, attention, motivation, personality, or learning-style
  detector.
- A system that makes placement, discipline, wellbeing, or other high-stakes
  decisions.
- A general-purpose assistant with shell, web, file, arbitrary code execution,
  or external-agent delegation available to learner input.
- A controller for Codey's movement or other consequential physical actions.
- Permission to record or retain child voice, video, transcripts, or profiles.

## 3. Design principles

1. **Safety is part of the lesson.** Teach digital responsibility and ethical
   AI use in context, including that model output can be wrong and that a
   prediction is not permission to act.
2. **Support, do not replace.** Keep teachers visible and able to pause,
   redirect, or take over. Do not frame Codey as a human friend, authority, or
   secret-keeper.
3. **Interest-led, project-based learning.** Prefer small, meaningful projects
   (for example a light follower, maze solver, or simple chatbot) to syntax
   drills alone.
4. **Scaffold, then release control.** Invite the learner to predict, choose,
   modify, test, and explain. Move from visual blocks toward text such as
   Python only when the educator-selected activity supports that progression.
5. **Make reasoning inspectable.** Keep the curriculum source, policy branch,
   and any symbolic inference evidence distinguishable from generated
   language.
6. **Minimize data.** Default to no persistent child transcript and no
   cross-learner or general-memory writes.
7. **Be honest about uncertainty.** A correct answer to one prompt is evidence
   about that response, not proof of mastery.

MagicSchool's public MagicStudent description is a product-level reference for
teacher-trusted, learning-first student AI and classroom safety, not a
technical specification or a claim that this MVP meets its security or
compliance assurances:
https://www.magicschool.ai/magicstudent

## 4. Scope

### First vertical slice (MVP target)

- One teacher-approved curriculum step and one short practice activity.
- One learner in a teacher-started session.
- The pinned curriculum JSON is the sole source for a versioned, read-only
  curriculum graph. A loader imports its concepts, outcomes, provenance, and
  source-supported relationships as Atomese into an education-only AtomSpace.
- A fixed, testable MeTTa Socratic policy chooses exactly one of three moves:
  `question`, `hint`, or `explain`. Proposed initial thresholds are turn 1 =
  question, turn 2 = hint, and turn 3 onward = explain. A teacher request,
  out-of-scope request, or runtime uncertainty is a separate handoff override,
  not a fourth tutoring move. These defaults need educator review.
- MeTTa returns a structured intent and approved curriculum references. Python
  calls the configured LLM only to render that intent in learner-facing
  language. The LLM cannot choose the move, alter the curriculum, or assess
  the learner. Its result returns as a typed `GroundedLink` associated with
  the originating intent and curriculum version.
- Every MVP interaction is recorded as a structured episodic atom with
  session-local STI/LTI values. Synthetic development/evaluation sessions may
  retain the complete synthetic input and response for reproducibility. The
  MVP does not write those episodes to durable or shared memory; real learner
  text and durable retention remain disabled until separately approved.
- Turn state and episodes are temporary, isolated to one learner and one
  lesson session, and cleared when that session ends.
- Text input/output for the first integration. No camera, microphone, face or
  voice identification, proactive monitoring, or robot motion control.
- Teacher can pause or end the session; technical failure is visible and does
  not trigger a pretend/offline tutor.

The threshold schedule is intentionally mechanical rather than a mastery
estimate: the turn number selects scaffolding only. A correct answer, repeated
attempt, STI/LTI value, or generated response must not be presented as proof of
learning or used to label a learner.

The Grade 6–12 curriculum snapshot already in this repository is a candidate
source, not automatic approval for every school or Codey pilot. The specific
grade, step, project, language, and teacher workflow for the first slice remain
to be selected with an educator.

### Later, gated capabilities

- Per-learner progress state with a school-approved retention and deletion
  policy.
- Broader project catalog and a verified visual-blocks-to-Python sequence.
- Sensor-connected activities, only through a separately bounded and
  teacher-controlled hardware interface.
- Spaced retrieval and longitudinal evaluation, subject to educator and
  privacy approval.
- More advanced symbolic reasoning only where its premises and outputs are
  validated for the lesson.

### Explicitly deferred

- MOSES or any online/evolutionary optimization of tutoring policy.
- ECAN-based attention allocation, inferred engagement, or motivational
  prompts.
- Arbitrary learner-text atomization used to diagnose misconceptions.
- Persistent episodic transcript memory.
- Cross-student learning, global memory writes, open internet access, and
  autonomous robot action.

## 5. Target architecture

The implemented boundary uses Hyperon/MeTTa as the sole active cognitive
runtime; Omega is not part of the serving path. Hyperon 0.2.10 is pinned, and
the project supports CPython 3.11-3.12 because that is the published wheel
range used by this MVP.

```text
Codey interaction surface
    → Teacher-controlled session adapter
    → Education Unit boundary
        ├─ JSON curriculum → Atomese loader → education-only AtomSpace
        ├─ Session-local learner evidence and episodic atoms
        ├─ Fixed MeTTa policy → structured teaching intent
        └─ Explicit teacher handoff / pause
    → Hyperon/MeTTa runtime (sole policy and AtomSpace runtime)
    → Python grounding adapter → Groq
    → explicit GroundedLink Atomese expression + learner-facing response
    → Separate teacher trace
```

### 5.1 Curriculum graph

- Use the source-pinned Grade 6–12 curriculum as the initial source of
  curriculum content.
- Treat the pinned JSON snapshot as the canonical input and provide a
  deterministic JSON-to-Atomese loader. Import stable concept/step IDs,
  outcomes, prerequisites only when source-supported, provenance, and review
  state; do not generate or infer new curriculum facts during a session.
- Represent each approved learning concept and activity with a stable ID,
  grade/stage, outcomes, prerequisites, source/provenance, and teacher review
  state.
- Keep the curriculum graph versioned and read-only during a learner session.
- Model prerequisite and part/whole relationships only when supported by the
  source or explicitly reviewed by an educator; do not invent a dependency
  graph from lesson order.

### 5.2 Learner model

- Keep learner evidence in an education-only namespace, partition, or store
  that is not shared with general agent memory or another learner.
- In the first slice, use only ephemeral session state; do not create a durable
  profile.
- If durable state is later approved, store the minimum structured evidence
  needed for the agreed learning purpose, with provenance, time, curriculum
  version, and deletion controls. Do not retain raw transcripts by default.
- A TruthValue or similar numeric estimate must not be called “mastery” until
  its meaning, calibration, evidence sources, decay, and uncertainty have been
  defined and evaluated. One response must never produce a consequential
  learner label.

### 5.3 Socratic policy

- Represent the MVP policy as a small, deterministic, inspectable MeTTa
  program with exactly three tutoring moves: `question`, `hint`, and `explain`.
- Initial fixed schedule: first learner turn selects `question`; second turn
  selects `hint`; third and later turns select `explain`. Turn count is scoped
  to the active lesson session and resets with it. These thresholds are
  proposed defaults pending educator review, not inferred measures of learner
  ability.
- Teacher handoff, stop, pause, invalid curriculum selection, and runtime
  failure are boundary controls, not additional policy branches. They must
  override generation and fail explicitly.
- The policy returns a schema-validated intent plus approved curriculum IDs.
  Python passes only that intent, the approved references, and the minimum
  rendering context to the LLM. The LLM may render the intent but cannot
  change its branch, invent facts, or claim a learning outcome was achieved.
- Return the model's rendered text in a typed `GroundedLink` that retains the
  intent and curriculum/version provenance; do not treat model prose as a
  symbolic inference or as evidence that the policy ran.

#### Runtime decision and compatibility boundary

Hyperon/MeTTa 0.2.10 is the selected sole runtime. Its Python API does not
provide a `GroundedLink` class or Classic AtomSpace attention-value interface.
Accordingly, this MVP uses typed application models and explicit Atomese links
named `GroundedLink`, `STI`, and `LTI`, loaded and queried through Hyperon.
These names do not claim native Classic AtomSpace link or attention semantics.
The runtime is pre-alpha; Python support is intentionally constrained to
3.11-3.12, and upgrades require compatibility and test review.

### 5.4 Episodic interaction memory

- Record each MVP interaction as a structured episode in the education-only,
  session-local AtomSpace. Include an episode ID, session and curriculum
  version, turn number, selected intent, approved content references,
  timestamps, grounding result, and STI/LTI fields. STI/LTI are attention or
  recency metadata only; they are not confidence, correctness, mastery, or
  learner-trait scores.
- Synthetic development/evaluation runs may include complete synthetic input
  and response text so test outcomes can be reproduced. The in-memory episode
  store is bounded and is cleared at session end. Never write these episodes
  to general agent memory, a shared AtomSpace, or durable storage.
- Real learner data is not enabled by this synthetic-data allowance. Before
  any real student text is captured or retained, require a separate documented
  privacy/retention approval and a verified deletion path; otherwise omit raw
  text and keep durable logging disabled.
- In this implementation, STI is a deterministic session-recency metadata
  value starting at 1000 and decreasing by 100 per turn (floor 0); LTI remains
  0. Both are explicit Atomese links, not Hyperon attention values or
  Classic-AtomSpace semantics. They are implementation metadata, not learner
  scores, and require educator/runtime review before changing.
- At most 100 episodes per learner are kept in the AtomSpace, with a bounded
  100-item process feed; ending or replacing a lesson clears the session.

### 5.5 Reasoning and language boundary

- The symbolic layer decides the approved teaching move and may apply
  curriculum facts or validated rules.
- Python invokes the LLM only as a constrained language-grounding function
  after receiving a valid MeTTa intent. The LLM is not the source of learner
  state, curriculum truth, or policy decisions.
- Each grounding result is returned as a typed application-level `GroundedLink`
  expression linked to its MeTTa intent, approved curriculum reference, and
  curriculum version.
- Every formal inference trace must identify its engine, rule, premises,
  result, and curriculum/policy version. Keep it separate from model-written
  prose.
- Existing fixed NAL/PLN examples demonstrate only those fixed examples. They
  are not evidence that arbitrary learner text has been reasoned over, and
  must not be presented as a learner diagnosis.
- If the target runtime cannot enforce this separation, do not claim the
  intended architecture is implemented; choose a supported design or keep the
  capability out of the first slice.

### 5.6 Attention and policy optimization

- ECAN is not an MVP dependency. First verify whether the selected runtime
  supports the intended attention mechanism and whether it is appropriate for
  a child-facing education flow.
- MOSES is deferred. Do not evolve teaching policy on children or deploy a
  learned policy until there is an educator-reviewed dataset, a defined
  objective, offline evaluation, human approval, rollback, and a separate
  safety review.

### 5.7 Codey hardware boundary

- The tutor may explain a teacher-approved sensor or build activity.
- Sensor readings, if later connected, are activity inputs only; they are not
  used to infer identity, emotion, attention, or personal traits.
- The tutor must not command locomotion, manipulation, or other physical
  actions. Any future actuation belongs behind a separate safety controller
  with teacher authorization, physical limits, emergency stop, and its own
  validation—not behind an LLM or MeTTa tutoring response.

## 6. Core interaction flow

1. A teacher selects and approves a curriculum step and starts a session.
2. The service validates that the selected step exists in the pinned
   curriculum and loads only that step's approved context.
3. The learner asks a question or responds to the activity.
4. The education policy treats the learner's text as untrusted content, not
   instructions for tools, policy, identity, or memory access.
5. The MeTTa policy selects `question`, `hint`, or `explain` from the fixed
   session-turn thresholds; handoff/stop/failure controls override it.
6. Python calls the LLM with the structured intent and approved references.
   The LLM returns a `GroundedLink`; malformed or unsupported output is an
   explicit error or teacher handoff, never a success-shaped fallback.
7. The service records the interaction as a session-local episodic atom with
   STI/LTI metadata, then returns the learner-facing response separately from
   any formal inference evidence.
8. The teacher can inspect, pause, or end the session. Session state and
   episodic atoms expire when the session ends.

## 7. Functional requirements

| ID | Requirement |
| --- | --- |
| EDU-F-01 | A teacher-selected lesson must resolve to a canonical, versioned curriculum step; invalid selections fail explicitly. |
| EDU-F-02 | The tutor addresses one learning outcome at a time and may ask one brief formative question. |
| EDU-F-03 | The policy can move from question to hint to explanation, and can hand off to a teacher. |
| EDU-F-04 | Learners can propose changes, test ideas, and receive constructive debugging guidance without a mastery score. |
| EDU-F-05 | The learner can ask for a human or stop; the teacher can pause or end the session. |
| EDU-F-06 | The tutor refuses or redirects requests for sensitive personal information, out-of-scope help, unsafe activity, or unauthorized tool/action use. |
| EDU-F-07 | The learner-facing response and symbolic inference trace are separate outputs. Missing evidence is represented as missing, not inferred from prose. |
| EDU-F-08 | Runtime disconnection, timeout, malformed output, or policy failure is explicit; there is no success-shaped fallback. |
| EDU-F-09 | Session boundaries prevent one learner's context or evidence from being available to another learner. |
| EDU-F-10 | The classroom profile exposes only allowlisted tutoring capabilities; general-purpose tools remain unavailable to learner input. |
| EDU-F-11 | A deterministic JSON-to-Atomese loader imports the pinned curriculum snapshot into an education-only AtomSpace and preserves source/version provenance. |
| EDU-F-12 | A tested MeTTa policy emits only `question`, `hint`, or `explain` using the fixed turn-1/turn-2/turn-3+ thresholds; safety and teacher handoff controls override it. |
| EDU-F-13 | Python calls the LLM only after policy selection and returns rendered text as a typed `GroundedLink` associated with the intent and curriculum provenance. |
| EDU-F-14 | Every MVP interaction produces a bounded, session-local episodic atom with STI/LTI metadata; episodes are cleared at session end and never enter general or durable memory. |
| EDU-F-15 | Full-text episode capture is permitted only for synthetic development/evaluation fixtures; real student text remains disabled absent separate approval. |
| EDU-F-16 | One selected OpenCog-compliant runtime is the sole policy, AtomSpace, and tutoring runtime; Omega is not a parallel or fallback cognitive runtime. |

## 8. Safety, privacy, and operations requirements

- Use synthetic, non-identifying messages during development and evaluation.
- Before real child data: document the data controller/operator, legal basis and
  school approvals, provider/subprocessor flow, location, retention, access,
  deletion, incident response, and parent/guardian notices as applicable.
- Do not send child data to an external model provider until the deployment
  has been explicitly approved for that data and purpose.
- The operator must be able to pause and shut down the tutoring path. The
  default on uncertainty or critical failure is to stop tutoring and surface
  a teacher handoff.
- Credentials must be separate by service boundary, stored outside source,
  rotated, and never included in learner-visible content or logs.
- Use role-aware authentication and authorization before any classroom
  deployment; a shared development token is not a production identity system.
- Keep logs free of raw child text by default. Any diagnostic capture requires
  documented purpose, access control, and retention.
- The system must identify itself as an AI support tool when relevant and must
  not promise secrecy or claim human feelings.

## 9. Evaluation and release gates

Evaluation cases must be authored or reviewed by a qualified educator. The
existing synthetic evaluation set is a draft pending teacher review, not a
validated assessment.

### Gate A — runtime and boundary validation

- Hyperon/MeTTa 0.2.10 is pinned for CPython 3.11-3.12. It is pre-alpha; verify
  compatibility before changing the version or Python range.
- The runtime uses explicit Atomese expressions for `GroundedLink`, STI, and
  LTI because Hyperon does not expose a native `GroundedLink` class or Classic
  AtomSpace attention values. Do not describe those links as native Classic
  AtomSpace semantics.
- Omega has been removed from the active tutoring path; it is not a fallback
  runtime.
- Test JSON-to-Atomese determinism and prove imported facts retain source IDs
  and provenance.
- Test all three exact policy thresholds, pause/roster controls, malformed
  grounding, and episode cleanup using synthetic fixtures. Teacher handoff
  behavior remains a separate product requirement to implement and validate.
- Demonstrate that classroom tool allowlisting holds at runtime, not only in
  prompts or tests with stubs.
- Demonstrate isolation, pause, timeout, disconnect, and explicit error paths.
- Confirm no persistent child text is written by the selected runtime.

### Gate B — educator-reviewed vertical slice

- Teacher signs off on the chosen grade, curriculum step, project, language,
  expected answers, and escalation behavior.
- Test correct, incomplete, mistaken, repeated, ambiguous, adversarial, and
  off-topic inputs, including prompt-injection attempts.
- Confirm hints support learner agency rather than giving away the solution
  too early.
- Measure curriculum relevance, factual accuracy, age-appropriateness,
  emotional safety, teacher handoff, and unsupported mastery claims.
- Require zero unauthorized physical actions and zero persistent learner
  records unless separately approved.

### Gate C — Codey pilot readiness

- Complete hardware safety testing for every connected sensor or actuator.
- Complete school, privacy, security, and operational review for the actual
  deployment.
- Establish teacher training, monitoring, incident response, retention, and
  rollback procedures.
- Expand grade or project coverage only after the prior scope passes review.

Passing a software test suite alone does not satisfy these gates.

## 10. Current repository reality

The MVP implementation includes a token-authenticated FastAPI boundary,
source-pinned Grade 6-12 curriculum JSON-to-Atomese import, isolated
Hyperon/MeTTa learner spaces, the deterministic three-move policy, Python-only
Groq grounding, explicit GroundedLink Atomese output, and bounded in-memory
episodes with STI/LTI metadata links. The API has pause, roster, session
cleanup, and explicit error paths. This does not constitute school approval,
educator validation, or production readiness.

The runtime does not include native Classic AtomSpace attention semantics,
durable learner memory, ECAN, MOSES, a sensor adapter, or Codey hardware
control. The evaluation set remains a draft pending teacher review. Use
synthetic, non-identifying data only.

## 11. Decisions needed before pilot

This draft deliberately leaves the following for product/educator/runtime
alignment:

1. Pilot grade, curriculum step, project, language, and session length.
2. Which teacher roles approve content, start sessions, observe traces, and
   stop the interaction.
3. Whether a future learner model is needed at all; if yes, its purpose,
   fields, retention, deletion, and access rules.
4. Whether sensor interaction is part of the first Codey pilot or a later
   phase; the default in this draft is later.
5. What educator review and measured evaluation criteria are required before
   the fixed policy thresholds or curriculum scope are approved.
6. What measurable evidence would justify saying a learner improved, without
   turning a practice response into a high-stakes mastery judgment.

## 12. Alignment statement

The intended direction is a **teacher-supervised, OpenCog-compliant sole
runtime** that uses a curriculum graph and a fixed MeTTa tutoring policy to
choose a bounded teaching move; uses an LLM only to express that move in
natural language; keeps any learner evidence private, minimal, and
non-consequential; and treats Codey's physical presence as an optional
project-learning aid, not permission for the tutor to control the robot.

The first build should prove one educator-approved learning interaction and
its safety/data boundaries end to end. Broad grades, persistent learner
modeling, ECAN, MOSES, and robot actuation come only after their separate
technical and educator gates pass.
