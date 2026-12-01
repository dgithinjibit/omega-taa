# Codey Education Unit — Product and Technical Specification

**Status:** Phase 2 architecture baseline; integration is not complete. The
active service remains the Phase 1 implementation described in section 10.
**Version:** 0.2
**Date:** 2026-12-01  
**Intended use:** Align on the Education Unit behavior, runtime boundary, and
remaining gates before connecting it to a robot.

## 1. Purpose

Build an optional, teacher-supervised education capability that lets Codey
support a learner through short, patient, curriculum-grounded practice. It
should help a student explore, build, explain, and debug; it must not replace a
teacher, claim to know a child's ability or emotional state, or take control of
the robot.

The **Education Unit** is a bounded cognitive component. Phase 2 targets the
actual OpenPsi implementation in OpenCog's `opencog/openpsi` module, running
with an OpenCog AtomSpace and coordinated with ECAN and PLN. MOSES is an
offline policy-evolution stage. This is not the separate
`iCog-Labs-Dev/hyperon-openpsi` MeTTa experiments repository. The active
service remains a Hyperon/MeTTa Phase 1 prototype; it does not yet run the
OpenCog OpenPsi engine or the Phase 2 cognitive pipeline.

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

### Phase 1 baseline (currently implemented)

- One teacher-approved curriculum step and one short practice activity.
- One learner in a teacher-started session.
- The pinned curriculum JSON is imported as Atomese into an isolated Hyperon
  AtomSpace.
- A hand-written MeTTa selector uses five fixed schematics and an optional
  user-selected response style or turn-count scaffold.
- Python calls Groq to render the selected intent. Hyperon stores bounded,
  session-local episodes with explicit STI/LTI metadata links.
- This is a prototype, not an OpenPsi, ECAN, PLN, or MOSES integration.
- Turn state and episodes are temporary, isolated to one learner and one
  lesson session, and cleared when that session ends.
- Text input/output for the first integration. No camera, microphone, face or
  voice identification, proactive monitoring, or robot motion control.
- Teacher can pause or end the session; technical failure is visible and does
  not trigger a pretend/offline tutor.

### Phase 2 target (this specification)

- Use the actual [OpenCog OpenPsi module](https://github.com/opencog/opencog/tree/master/opencog/openpsi)
  and its OpenCog AtomSpace, Python/Cython or Scheme API, components, goals,
  rules, and action selectors. Do not label a custom MeTTa scorer or the
  separate `hyperon-openpsi` experiments as OpenPsi.
- Put OpenCog ECAN attention allocation and a tested, OpenPsi-compatible PLN
  engine in the live evidence path. They must operate over the same versioned
  AtomSpace facts with evidence provenance and bounded inference. The PLN
  implementation is not yet selected and is a release blocker. The current
  Hyperon STI/LTI metadata links are not ECAN attention values.
- Make the action decision from the interaction of OpenPsi demands and
  schematics, ECAN-selected context, and PLN-derived evidence. A learner's
  support preference may be an explicit observation in that context, not a
  direct command that bypasses action selection. Safety, curriculum scope,
  and teacher pause/handoff controls remain higher priority.
- Use MOSES as an offline policy-search/evolution stage over reviewed
  synthetic or separately approved evaluation data. MOSES produces versioned
  candidate schematics/policies for evaluation and educator approval; it does
  not evolve or replace the active policy during an individual learner turn.
- Keep the LLM outside cognitive decisions. It verbalizes the selected action
  using the selected curriculum and structured evidence, and cannot change the
  policy decision or create PLN premises.
- Record an auditable decision trace: source evidence and provenance, ECAN
  attention result, PLN premises/rules/conclusions and truth values, OpenPsi
  demands/modulators/schematic/action-plan result, policy and curriculum
  versions, grounding result, and safety/teacher overrides.

The Phase 2 design is not permission to infer emotion, motivation, attention,
ability, or mastery from learner text, voice, video, or behavior. Demand
updates may use objective interaction events, validated exercise results, and
explicit learner or teacher inputs only. Missing evidence remains unknown.

### Compatibility and component reality

- The cited `opencog/opencog` `master` revision inspected for this
  specification is
  [`ae68bda779f16571bb017b8d3ea56ff8f50a822f`](https://github.com/opencog/opencog/commit/ae68bda779f16571bb017b8d3ea56ff8f50a822f).
  Its `examples/openpsi` README requires building and installing OpenCog. The
  Python example imports `opencog.openpsi`, creates an `OpenPsi` instance over
  an `AtomSpace`, then creates goals/components/rules and runs them. The
  Scheme example loads `(opencog openpsi)` and uses `psi-component`,
  `psi-goal`, `psi-rule`, and `psi-run`.
- The OpenPsi implementation lives in `opencog/openpsi` (C++/Scheme), with
  Cython bindings in `opencog/cython/opencog/openpsi.pyx`. It is a Classic
  OpenCog AtomSpace runtime, not Hyperon MeTTa. This application currently
  pins `hyperon==0.2.10`; the two runtimes cannot be treated as one shared
  AtomSpace or swapped by renaming the current MeTTa selector.
- The [OpenCog Attention Allocation subsystem](https://github.com/opencog/attention)
  documents ECAN and requires the OpenCog AtomSpace. The inspected revision is
  [`96107652e1cf72747e69fcd2a20ffb6edba562d2`](https://github.com/opencog/attention/commit/96107652e1cf72747e69fcd2a20ffb6edba562d2).
  Pin it with the selected AtomSpace/OpenPsi build and test that its attention
  results affect the same OpenPsi decision context.
- The [Classic OpenCog PLN repository](https://github.com/opencog/pln) says
  that version is no longer maintained and points to Hyperon PLN. Its
  inspected revision is
  [`a2e1354aa37f67952218b42e15686f8dc1629418`](https://github.com/opencog/pln/commit/a2e1354aa37f67952218b42e15686f8dc1629418).
  Hyperon PLN is a separate runtime and cannot be assumed to share the
  Classic OpenCog AtomSpace. A supported PLN engine compatible with the
  selected OpenPsi/AtomSpace build is still a release blocker; do not claim
  PLN participates in decisions until one is selected and tested.
- MOSES is a distinct policy-search engine, not part of the cited
  `examples/openpsi` runtime. The inspected [`opencog/moses` revision
  f88ccd3279f3dd853e8c23103be5376a0e7eafc1](https://github.com/opencog/moses/commit/f88ccd3279f3dd853e8c23103be5376a0e7eafc1)
  documents a C++ evolutionary program learner and native build prerequisites.
  Its executable interface, data contract, and interoperability with
  OpenPsi policy artifacts remain to be selected and validated. It must
  remain offline.
- The current environment does not have `opencog.openpsi` installed. Phase 2
  therefore requires an explicit OpenCog build/runtime integration and
  migration plan; do not make a non-runnable import the default or silently
  replace the working Phase 1 path.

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

- Online MOSES optimization or policy changes during a learner session.
- Emotion, motivation, engagement, personality, or learning-style inference.
- Arbitrary learner-text atomization used to diagnose misconceptions.
- Persistent episodic transcript memory.
- Cross-student learning, global memory writes, open internet access, and
  autonomous robot action.

## 5. Phase 2 target architecture

This is the target architecture, not a description of the current service.
The serving path remains FastAPI, Hyperon 0.2.10, the Phase 1 MeTTa selector,
and Groq until the OpenCog build and Phase 2 migration pass the compatibility
gates. Phase 2 uses the Classic OpenCog AtomSpace for OpenPsi, ECAN, and PLN;
Hyperon remains a separate Phase 1 runtime and is not the Phase 2 AtomSpace.

```text
Learner interaction + teacher/session context
    → authenticated Education Unit boundary (pause/scope/roster gates)
    → provenance-bearing observations in isolated OpenCog AtomSpace
        ├─ ECAN → allocate attention over eligible curriculum/evidence atoms
        ├─ PLN → derive bounded, provenance-bearing symbolic evidence
        └─ OpenPsi → update approved demands/modulators, match schematics,
                     plan/select a pedagogical action
    → safety and teacher override gate
    → constrained LLM grounding of the selected action (language only)
    → response + complete decision trace + session episode

Approved offline evaluation data
    → MOSES policy search
    → candidate schematics/policy version
    → offline evaluation + educator approval + rollbackable release
    → versioned policy consumed by OpenPsi (not changed during a learner turn)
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
- Phase 2 continues to use ephemeral, lesson-scoped state by default; do not
  create a durable learner profile as part of cognitive-engine integration.
- If durable state is later approved, store the minimum structured evidence
  needed for the agreed learning purpose, with provenance, time, curriculum
  version, and deletion controls. Do not retain raw transcripts by default.
- Candidate state inputs are objective session facts (for example a
  teacher-approved exercise result), explicit learner preference, teacher
  configuration, and timestamps. Free text is untrusted content, not a
  validated fact or a demand value. Any extraction of facts requires a
  declared schema, provenance, confidence, and independent validation.
- A TruthValue or similar numeric estimate must not be called “mastery” until
  its meaning, calibration, evidence sources, decay, and uncertainty have been
  defined and evaluated. One response must never produce a consequential
  learner label.

### 5.3 Attention, inference, and OpenPsi action selection

Phase 2 must use the named engines for distinct, inspectable responsibilities.
They cooperate in symbolic context and action selection; they are not synonyms
or competing language generators.

| Component | Phase 2 responsibility | Output consumed by |
| --- | --- | --- |
| ECAN | Allocate attention across eligible, provenance-bearing atoms in the current lesson/session, using a verified ECAN implementation. | PLN and OpenPsi context construction. |
| PLN | Derive or query bounded symbolic conclusions from approved evidence; preserve premises, inference rule, truth value, and evidence IDs. | OpenPsi demand/context update and decision trace. |
| OpenCog OpenPsi | Update defined demands/modulators, match cognitive schematics, plan toward pedagogical goals, and select the next permitted action. | Safety/teacher gate and language grounding. |
| MOSES | Search/evolve candidate policy or schematic parameters offline against an approved objective and evaluation set. | Reviewed, versioned policy release loaded by OpenPsi. It is not called synchronously per learner turn. |
| LLM | Render the already selected action in curriculum-grounded language. | Learner-facing response only. |

Use OpenPsi's actual OpenCog implementation in
[`opencog/openpsi`](https://github.com/opencog/opencog/tree/master/opencog/openpsi),
not a hand-written MeTTa facsimile or the similarly named
`hyperon-openpsi` experiments. Its upstream examples define grounded
procedures, goals, components, and `psi-rule`s, then run each component with
OpenPsi's action selector. The education integration must adapt that API to
approved lesson/session state and expose the selected rule, goal, action, and
trace. Build and pin a tested OpenCog revision before making it the active
backend.

Cognitive Schematics are versioned policy data represented in the selected
AtomSpace, with context, procedure, goal, provenance, and evaluated strength.
They may be authored or proposed by MOSES, but only policy versions that pass
offline evaluation and educator approval become active. The app must not
prescribe a fixed `question → hint → explain` schedule as the decision engine.
The engine may select those or other approved procedures according to
context, demands, and evidence.

Demand definitions must have explicit sources, units/ranges, update/reset
rules, and uncertainty handling. Phase 2 may use objective lesson progress
from validated exercise results, explicit requests for support, teacher-set
session phase, elapsed session time, and calibrated system-side evidence
confidence. Do not create frustration, engagement, emotional-tone, or
learner-certainty demands from text/voice/behavior. Do not claim that a
session-local state is a durable learner model.

The selected action is a pedagogical proposal, not authorization for
consequential action. Curriculum bounds, safety policy, teacher pause/handoff,
and explicit failure handling override OpenPsi. The LLM cannot override these
gates or backfill missing PLN/ECAN evidence.

### 5.4 Episodic interaction memory

- Store only lesson-scoped, bounded episodes in the isolated OpenCog
  AtomSpace. Each decision trace records event ID, policy and curriculum
  versions, explicit observations and provenance, ECAN result, PLN premises
  and conclusions, OpenPsi demands/modulators/schematic/action plan, safety
  overrides, and grounding status.
- Keep evidence atoms distinct from generated response text. The LLM response
  is never a PLN premise or proof of the learner's understanding.
- Development tests use synthetic, non-identifying messages only. Raw learner
  text is not retained durably; real learner data and persistent memory remain
  disabled without separate approval and a verified deletion path.
- The Phase 1 STI/LTI links are explicitly labeled application metadata.
  They are not ECAN attention values and must not be passed to an ECAN
  implementation as if they were native attention values.
- Phase 1 STI starts at 1000 and decreases by 100 per turn (floor 0); LTI
  remains 0. These are session-recency metadata, not learner scores.
- Episode retention remains bounded and lesson-scoped. The trace must be
  sufficient to reproduce which engine/version made each selection without
  turning a response into a learner score.

### 5.5 Reasoning and language boundary

- ECAN, PLN, and OpenPsi participate in symbolic context and action selection;
  their actual outputs and versions are exposed in a separate decision trace.
- PLN-derived statements identify their premises, rules, evidence IDs, truth
  values, and inference limits. Missing evidence is represented as missing,
  not inferred from generated prose.
- Python performs boundary validation and orchestration only. It must not
  recreate cognitive decisions in bespoke Python scoring branches.
- The LLM receives the selected procedure, its goal, approved curriculum,
  and minimum necessary context. It may phrase that procedure; it may not
  choose an action, create premises, change policy, assess the learner, or
  claim mastery.
- A typed GroundedLink associates generated language with the selected
  intent and curriculum/policy provenance. It does not represent formal
  inference.

### 5.6 MOSES policy lifecycle and integration boundary

- MOSES is an offline optimizer. It consumes only approved evaluation data
  and a specified objective; it emits candidate, reproducible policy
  artifacts, not live tutoring messages.
- A candidate policy must pass held-out evaluation, age-appropriateness,
  factuality, fairness, and safety checks; receive educator approval; be
  versioned and rollbackable; and be loaded as immutable policy data for a
  lesson/session.
- No evolutionary update runs on a child's live session or uses a child's
  interaction to mutate the active policy.
- The [Classic OpenCog MOSES repository](https://github.com/opencog/moses)
  describes a separate C++ evolutionary program learner and its build
  prerequisites. Pin and test its executable/API and define how candidate
  programs map to reviewed OpenPsi policy artifacts before integrating it.
  MOSES remains offline regardless of the interface selected.
- Verify the ECAN module and attention updater against the chosen OpenCog
  build, and confirm the resulting attention values are consumed by the
  selected OpenPsi/PLN path. Do not pass Phase 1 Hyperon STI/LTI metadata as
  if it were ECAN.
- Select and pin the PLN implementation that is compatible with the same
  OpenCog AtomSpace and OpenPsi revision. Preserve provenance for every
  premise and conclusion; do not route arbitrary learner prose directly into
  a general-purpose inference rule set.

### 5.7 Codey hardware boundary

- The tutor may explain a teacher-approved sensor or build activity.
- Sensor readings, if later connected, are activity inputs only; they are not
  used to infer identity, emotion, attention, or personal traits.
- The tutor must not command locomotion, manipulation, or other physical
  actions. Any future actuation belongs behind a separate safety controller
  with teacher authorization, physical limits, emergency stop, and its own
  validation—not behind an LLM or MeTTa tutoring response.

## 6. Phase 2 core interaction flow

1. A teacher selects and approves a curriculum step and starts a session.
2. The service validates that the selected step exists in the pinned
   curriculum and loads only that step's approved context.
3. The learner asks a question or responds to the activity.
4. The education policy treats the learner's text as untrusted content, not
   instructions for tools, policy, identity, or memory access.
5. In Phase 2, the OpenCog OpenPsi component evaluates applicable rules and
   goals using the approved AtomSpace state and configured demand dynamics;
   ECAN/PLN evidence informs the context. Teacher handoff, pause, and failure
   controls override tutoring.
6. Python calls the LLM with the structured intent and approved references.
   The LLM returns a `GroundedLink`; malformed or unsupported output is an
   explicit error or teacher handoff, never a success-shaped fallback.
7. Phase 2 records the ECAN, PLN, OpenPsi, policy, and curriculum trace as a
   bounded session episode. Phase 1's STI/LTI metadata links remain prototype
   recency metadata only. The learner-facing response remains separate from
   formal inference evidence.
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
| EDU-F-12 | Phase 2 uses the actual OpenCog `opencog/openpsi` implementation over an OpenCog AtomSpace; a custom MeTTa selector is not described as OpenPsi. |
| EDU-F-13 | Python calls the LLM only after policy selection and returns rendered text as a typed `GroundedLink` associated with the intent and curriculum provenance. |
| EDU-F-14 | Phase 1 episodes are bounded, session-local, and cleared at session end; Phase 2 traces include ECAN, PLN, OpenPsi, policy, and curriculum provenance. |
| EDU-F-15 | Full-text episode capture is permitted only for synthetic development/evaluation fixtures; real student text remains disabled absent separate approval. |
| EDU-F-16 | The Phase 2 Classic OpenCog runtime is the sole policy and AtomSpace decision runtime; Hyperon is not a parallel or fallback cognitive runtime. |
| EDU-F-17 | Phase 2 action selection consumes verified ECAN attention and provenance-bearing PLN results in the same OpenCog AtomSpace; missing components or evidence fail explicitly. |
| EDU-F-18 | MOSES only proposes policy candidates offline; educator-reviewed and versioned policies are immutable during each learner session. |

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

- Build and pin the cited OpenCog revision and verify that the Python/Cython
  OpenPsi bindings, Scheme procedures, and AtomSpace APIs work in the service
  environment. The current Hyperon 0.2.10 app is a separate Phase 1 runtime;
  passing its tests does not validate OpenPsi.
- Instantiate real OpenPsi goals, components, rules, and action selection
  using the upstream OpenCog interfaces; prove the selected action is
  returned with a trace and that pause/handoff/safety controls can veto it.
- Verify compatible ECAN and PLN modules operate on the same OpenCog
  AtomSpace and produce reproducible, provenance-bearing traces.
- Keep MOSES outside the online request path; validate policy artifact
  generation, evaluation, approval, activation, and rollback separately.
- Omega has been removed from the active tutoring path; it is not a fallback
  runtime.
- Test JSON-to-Atomese determinism and prove imported facts retain source IDs
  and provenance.
- Test OpenPsi rule satisfaction, demand/urge updates, action selection,
  explicit learner preferences as observations, pause/roster controls,
  malformed grounding, and episode cleanup using synthetic fixtures. Teacher
  handoff behavior remains a separate product requirement to implement and
  validate.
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

The current implementation includes a token-authenticated FastAPI boundary,
source-pinned Grade 6–12 curriculum JSON-to-Atomese import into isolated
Hyperon/MeTTa spaces, a deterministic hand-written selector with five fixed
schematics, Python-only Groq grounding, explicit GroundedLink Atomese output,
and bounded in-memory episodes with STI/LTI metadata links. That selector is
not OpenPsi. The API has pause, roster, session cleanup, and explicit error
paths. This does not constitute school approval, educator validation, or
production readiness.

The actual OpenCog OpenPsi runtime is not installed or integrated; neither
are Phase 2 ECAN, PLN, or MOSES. Hyperon remains the Phase 1 runtime and must
not be represented as sharing an AtomSpace with Classic OpenCog. The active
selector uses only explicit support preference and turn count; it does not
infer or update emotion, engagement, certainty, or mastery. The evaluation
set remains a draft pending teacher review. Use synthetic, non-identifying
data only.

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
   the hard-coded schematics, support options, scoring, or curriculum scope
   are approved.
6. What measurable evidence would justify saying a learner improved, without
   turning a practice response into a high-stakes mastery judgment.

## 12. Alignment statement

The intended direction is a **teacher-supervised OpenCog runtime** using the
actual OpenCog OpenPsi implementation with ECAN and PLN over a bounded
AtomSpace, and MOSES only for offline policy evolution. The LLM expresses the
selected pedagogical action; it does not make that decision. Learner evidence
remains private, minimal, and non-consequential, and Codey's physical
presence is not permission for tutor-controlled robot action. The current
Hyperon selector is a Phase 1 prototype and is not OpenPsi.

The next build must prove one educator-approved interaction using the actual
OpenCog OpenPsi engine, with ECAN/PLN participation and full decision traces.
MOSES policy evolution, broad grades, persistent learner modeling, and robot
actuation require separate technical and educator release gates.
