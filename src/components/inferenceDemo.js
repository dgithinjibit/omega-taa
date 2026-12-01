import { icon } from '../icons.js';
import { layerColors, layerIcons } from '../data.js';
import aiCurriculum from '../../data/ai-curriculum.json';

const DEMO_STUDENT_ID = 'demo_learner';
const PIPELINE = ['Hyperon AtomSpace', 'MeTTa OpenPsi-style selection', 'Groq grounding'];
const DEFAULT_GRADE = '6';
const KSA_LABELS = ['Knowledge', 'Skill', 'Attitude'];
const gradeOptions = Object.keys(aiCurriculum.grades);
const gradeSteps = (grade) => aiCurriculum.grades[grade].strands.flatMap((strand) =>
  strand.sub_strands.map((step) => ({ ...step, strandName: strand.name })),
);
const DEFAULT_STATEMENT = gradeSteps(DEFAULT_GRADE)[0].key_inquiry_question;

let selectedGrade = DEFAULT_GRADE;
let selectedStepIndex = 0;
let activeLessonKey = null;
let sessionTransition = Promise.resolve();
const teacherObservedOutcomes = new Set();

export function renderInferenceDemo() {
  return `
    <section id="demo" class="relative py-24 border-t border-ink-800/40">
      <div class="absolute top-1/3 left-1/4 w-[400px] h-[300px] bg-brand-500/5 rounded-full blur-[120px] pointer-events-none"></div>
      <div class="max-w-7xl mx-auto px-5 sm:px-8 relative">
        <div class="max-w-3xl">
          <div class="text-xs font-mono uppercase tracking-widest text-brand-400/80 mb-3">OpenCog Hyperon / MeTTa Education Unit</div>
          <h2 class="text-3xl sm:text-4xl font-bold tracking-tight text-ink-100">Talk to the AI-literacy co-tutor</h2>
          <p class="mt-4 text-ink-400 leading-relaxed">
            OpenPsi-style MeTTa selection chooses a teaching move from the
            learner's explicit support request, or the session turn when no
            preference is selected. Python calls Groq only to ground that
            preselected intent; the trace shows the schematic, score, and
            episodic Atomese.
            <span id="backend-status" class="inline-flex items-center gap-1.5 ml-1 text-brand-400/70" role="status" aria-live="polite"></span>
          </p>
        </div>
        <div class="mt-8 rounded-xl border border-amber-500/30 bg-amber-500/5 p-4 text-sm text-amber-100/90">
          Demo only: use synthetic, non-identifying text. Submitting sends the text
          to the Hyperon AtomSpace and Groq. Synthetic text, responses, and
          episodic atoms stay in the active in-memory session and are cleared
          when the session ends. Do not use real learner data.
        </div>
        <div class="mt-6 max-w-xl">
          <p class="text-xs text-ink-500">
            The local Vite proxy authenticates API requests using the server-side
            <code>EDUCATION_API_TOKEN</code>. No token entry is needed in the browser.
          </p>
        </div>
        <section id="curriculum-browser" class="mt-8 rounded-2xl border border-ink-800/60 bg-ink-900/40 p-5 sm:p-6" aria-labelledby="curriculum-title">
          <div class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <h3 id="curriculum-title" class="text-sm font-semibold text-ink-100">Grade 6-12 learning progression</h3>
              <p class="mt-1 max-w-2xl text-xs leading-relaxed text-ink-500">
                Choose a curriculum step to focus the co-tutor on its outcomes and activities.
                Source: <a class="text-brand-400 underline underline-offset-2" href="https://github.com/dgithinjibit/scheme-scribe-ai/blob/${escapeHtml(aiCurriculum.source.commit)}/${escapeHtml(aiCurriculum.source.file)}" target="_blank" rel="noreferrer">scheme-scribe-ai curriculum</a>.
              </p>
            </div>
            <label for="curriculum-grade" class="flex shrink-0 flex-col gap-1 text-xs text-ink-400">
              Grade
              <select id="curriculum-grade" class="min-w-36 rounded-lg border border-ink-700 bg-ink-950 px-3 py-2 text-sm text-ink-100 focus:border-brand-400 focus:outline-none">
                ${gradeOptions.map((grade) => `<option value="${escapeHtml(grade)}">Grade ${escapeHtml(grade)}</option>`).join('')}
              </select>
            </label>
          </div>
          <div class="mt-4 grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto_auto] sm:items-end">
            <label for="curriculum-step" class="flex min-w-0 flex-col gap-1 text-xs text-ink-400">
              Strand and sub-strand
              <select id="curriculum-step" class="w-full rounded-lg border border-ink-700 bg-ink-950 px-3 py-2 text-sm text-ink-100 focus:border-brand-400 focus:outline-none"></select>
            </label>
            <button id="curriculum-previous" type="button" class="rounded-lg border border-ink-700 px-3 py-2 text-sm text-ink-300 hover:border-ink-500 disabled:cursor-not-allowed disabled:opacity-40">Previous step</button>
            <button id="curriculum-next" type="button" class="rounded-lg border border-ink-700 px-3 py-2 text-sm text-ink-300 hover:border-ink-500 disabled:cursor-not-allowed disabled:opacity-40">Next step</button>
          </div>
          <div id="curriculum-step-details" class="mt-5 border-t border-ink-800/70 pt-5"></div>
          <div class="mt-5 border-t border-ink-800/70 pt-4">
            <div class="flex items-center justify-between gap-3 text-xs">
              <span class="text-ink-400">Teacher-observed evidence for this synthetic learner</span>
              <span id="curriculum-evidence-count" class="font-mono text-ink-300" aria-live="polite"></span>
            </div>
            <div class="mt-2 h-1.5 overflow-hidden rounded-full bg-ink-800" role="progressbar" aria-label="Teacher-observed curriculum outcomes">
              <div id="curriculum-evidence-bar" class="h-full rounded-full bg-brand-400 transition-all"></div>
            </div>
            <p class="mt-2 text-xs leading-relaxed text-ink-600">
              A teacher may check outcomes after observing this demo learner's evidence. Checks stay in this page's memory only; they are not AI scores, mastery judgments, or saved learner records.
            </p>
          </div>
        </section>
        <div class="mt-8 grid lg:grid-cols-[1fr_360px] gap-6">
          <div class="bg-ink-900/40 border border-ink-800/60 rounded-2xl p-6 sm:p-8">
            <label for="evidence-input" class="block text-xs font-mono uppercase tracking-widest text-ink-400 mb-3">
              Synthetic learner question or response
            </label>
            <textarea id="evidence-input" maxlength="4000" rows="4" class="w-full resize-y rounded-xl border border-ink-700 bg-ink-950/70 p-4 text-sm leading-relaxed text-ink-100 placeholder:text-ink-600 focus:border-brand-400 focus:outline-none focus:ring-2 focus:ring-brand-400/20" aria-describedby="evidence-help">${DEFAULT_STATEMENT}</textarea>
            <p id="evidence-help" class="mt-2 text-xs text-ink-500">
              Up to 4,000 characters. Do not enter real names, personal information, or live learner records.
            </p>
            <label for="support-request" class="mt-4 block text-xs text-ink-400">
              How would you like the tutor to help?
              <select id="support-request" class="mt-2 w-full rounded-lg border border-ink-700 bg-ink-950 px-3 py-2 text-sm text-ink-100 focus:border-brand-400 focus:outline-none">
                <option value="auto">Let the tutor choose from the session turn</option>
                <option value="question">Ask me a question</option>
                <option value="hint">Give me a hint</option>
                <option value="worked_example">Show me a worked example</option>
                <option value="explain">Explain it another way</option>
              </select>
            </label>
            <div class="mt-5 flex flex-wrap items-center gap-3">
              <button id="play-btn" class="inline-flex items-center gap-2 text-sm font-medium bg-brand-400 hover:bg-brand-300 disabled:opacity-50 disabled:cursor-wait text-ink-950 px-4 py-2.5 rounded-lg transition-colors">
                ${icon('play', 16)}
                <span id="play-label">Ask the co-tutor</span>
              </button>
              <button id="reset-btn" class="inline-flex items-center gap-2 text-sm text-ink-400 hover:text-ink-200 border border-ink-700 hover:border-ink-600 px-3 py-2.5 rounded-lg transition-colors">
                ${icon('rotateCcw', 16)}
                End session & clear
              </button>
              <span id="request-status" class="text-xs text-ink-500" role="status" aria-live="polite"></span>
            </div>
            <div id="trace-empty" class="flex flex-col items-center justify-center min-h-56 text-center">
              <div class="w-14 h-14 rounded-full bg-ink-800/50 border border-ink-700 flex items-center justify-center mb-4">
                ${icon('play', 24, 'text-ink-500')}
              </div>
              <p class="text-sm text-ink-500 max-w-md">
                Send synthetic turns and inspect the MeTTa intent, GroundedLink,
                and session-local episodic record.
              </p>
            </div>
            <div id="trace-steps" class="hidden flex-col gap-1 mt-8"></div>
          </div>
          <div class="flex flex-col gap-4">
            <div class="bg-ink-900/40 border border-ink-800/60 rounded-2xl p-6">
              <h3 class="text-xs font-mono uppercase tracking-widest text-ink-500 mb-2">MVP route</h3>
              <p class="text-xs text-ink-600 mb-4">Explicit support demand × schematic strength; MeTTa selects and Groq grounds.</p>
              <div id="pipeline-progress" class="flex flex-col gap-3">
                ${PIPELINE.map((layer, index) => `
                  <div class="flex items-center gap-3" data-step="${index}">
                    <div class="step-indicator w-7 h-7 rounded-full flex items-center justify-center shrink-0 border bg-ink-800/40 border-ink-700 transition-all duration-300">
                      <div class="w-1.5 h-1.5 rounded-full bg-ink-600"></div>
                    </div>
                    <span class="step-label text-sm text-ink-600 transition-colors">${layer}</span>
                  </div>
                `).join('')}
              </div>
            </div>
            <div id="approval-panel" class="bg-ink-900/40 border border-ink-800/60 rounded-2xl p-6 transition-all duration-300">
              <h3 class="text-xs font-mono uppercase tracking-widest text-ink-500 mb-3">Grounded response</h3>
              <div id="approval-content">
                <p class="text-xs text-ink-600 leading-relaxed">
                  The learner-facing response appears here after MeTTa selects a teaching move.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  `;
}

let isProcessing = false;

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;',
  })[character]);
}

function currentCurriculumStep() {
  return gradeSteps(selectedGrade)[selectedStepIndex];
}

function renderCurriculumProgress() {
  const grade = aiCurriculum.grades[selectedGrade];
  const total = grade.strands.reduce(
    (count, strand) => count + strand.sub_strands.reduce(
      (strandCount, step) => strandCount + step.learning_outcomes.length,
      0,
    ),
    0,
  );
  const observed = Array.from(teacherObservedOutcomes)
    .filter((key) => key.startsWith(`${selectedGrade}::`)).length;
  const count = document.getElementById('curriculum-evidence-count');
  const bar = document.getElementById('curriculum-evidence-bar');
  const progress = bar?.parentElement;
  if (count) count.textContent = `${observed} / ${total} outcomes observed`;
  if (bar) bar.style.width = `${total ? (observed / total) * 100 : 0}%`;
  if (progress) {
    progress.setAttribute('aria-valuemin', '0');
    progress.setAttribute('aria-valuemax', String(total));
    progress.setAttribute('aria-valuenow', String(observed));
  }
}

function renderCurriculumStep() {
  const grade = aiCurriculum.grades[selectedGrade];
  const steps = gradeSteps(selectedGrade);
  const step = steps[selectedStepIndex];
  const stepSelect = document.getElementById('curriculum-step');
  const details = document.getElementById('curriculum-step-details');
  const previous = document.getElementById('curriculum-previous');
  const next = document.getElementById('curriculum-next');
  if (!stepSelect || !details || !previous || !next) return;

  stepSelect.innerHTML = grade.strands.map((strand) => `
    <optgroup label="${escapeHtml(strand.name)}">
      ${strand.sub_strands.map((item) => `
        <option value="${escapeHtml(item.id)}">${escapeHtml(item.name)} · ${item.lessons} lessons</option>
      `).join('')}
    </optgroup>
  `).join('');
  stepSelect.value = step.id;
  previous.disabled = selectedStepIndex === 0;
  next.disabled = selectedStepIndex === steps.length - 1;

  const inquiry = document.getElementById('evidence-input');
  if (inquiry) {
    const previousDefault = inquiry.dataset.curriculumDefault ?? DEFAULT_STATEMENT;
    if (!inquiry.value.trim() || inquiry.value === previousDefault) {
      inquiry.value = step.key_inquiry_question;
    }
    inquiry.dataset.curriculumDefault = step.key_inquiry_question;
  }

  details.innerHTML = `
    <div class="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-ink-500">
      <span>${escapeHtml(grade.school_stage)}</span>
      <span>${step.lessons} planned lessons in this sub-strand</span>
      <span>${grade.term_lessons} planned lessons per term</span>
      <span>Step ${selectedStepIndex + 1} of ${steps.length}</span>
    </div>
    <h4 class="mt-3 text-lg font-semibold text-ink-100">${escapeHtml(step.name)}</h4>
    <p class="mt-3 text-sm text-ink-300"><span class="font-medium text-ink-200">Key inquiry:</span> ${escapeHtml(step.key_inquiry_question)}</p>
    <div class="mt-4">
      <h5 class="text-xs font-mono uppercase tracking-widest text-ink-500">Learning outcomes</h5>
      <ul class="mt-2 grid gap-2">
        ${step.learning_outcomes.map((outcome, index) => {
          const key = `${selectedGrade}::${step.id}::${index}`;
          return `
            <li>
              <label class="flex cursor-pointer gap-3 rounded-lg border border-ink-800/70 bg-ink-950/30 p-3 text-sm leading-relaxed text-ink-300">
                <input type="checkbox" data-outcome-key="${escapeHtml(key)}" ${teacherObservedOutcomes.has(key) ? 'checked' : ''} class="mt-1 accent-brand-400">
                <span><span class="mr-1.5 text-xs font-medium text-brand-400">${KSA_LABELS[index]}</span>${escapeHtml(outcome)}</span>
              </label>
            </li>
          `;
        }).join('')}
      </ul>
    </div>
    <div class="mt-4">
      <h5 class="text-xs font-mono uppercase tracking-widest text-ink-500">Suggested learning experiences</h5>
      <ul class="mt-2 list-disc space-y-1 pl-5 text-sm leading-relaxed text-ink-400">
        ${step.suggested_experiences.map((experience) => `<li>${escapeHtml(experience)}</li>`).join('')}
      </ul>
    </div>
  `;
  details.querySelectorAll('input[data-outcome-key]').forEach((checkbox) => {
    checkbox.addEventListener('change', (event) => {
      const { outcomeKey } = event.currentTarget.dataset;
      if (event.currentTarget.checked) teacherObservedOutcomes.add(outcomeKey);
      else teacherObservedOutcomes.delete(outcomeKey);
      renderCurriculumProgress();
    });
  });
  renderCurriculumProgress();
}

function confidenceBar(value) {
  const confidence = Math.max(0, Math.min(1, Number(value) || 0));
  return `
    <div class="flex items-center gap-2" aria-label="Confidence ${confidence.toFixed(2)}">
      <div class="w-20 h-1.5 bg-ink-800 rounded-full overflow-hidden">
        <div class="h-full bg-brand-400 rounded-full" style="width:${confidence * 100}%"></div>
      </div>
      <span class="font-mono text-xs text-ink-400">${confidence.toFixed(2)}</span>
    </div>
  `;
}

function traceCard(step, isLast) {
  const colors = layerColors[step.layer] || layerColors.Atomizer;
  const iconName = layerIcons[step.layer] || 'check';
  return `
    <article class="relative animate-trace">
      ${!isLast ? '<div class="absolute left-[18px] top-14 bottom-0 w-px bg-gradient-to-b from-ink-700 to-transparent"></div>' : ''}
      <div class="flex gap-4 pb-6">
        <div class="w-9 h-9 rounded-lg flex items-center justify-center shrink-0 border ${colors.bg} ${colors.border}">
          ${icon(iconName, 18, colors.text)}
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 mb-1">
            <span class="text-xs font-mono uppercase tracking-wider ${colors.text}">${escapeHtml(step.layer)}</span>
            <span class="text-xs text-ink-600">·</span>
            <span class="text-xs text-ink-500">${escapeHtml(step.label)}</span>
          </div>
          <pre class="bg-ink-950/60 border border-ink-800/40 rounded-lg p-3.5 text-xs font-mono text-ink-300 overflow-x-auto whitespace-pre-wrap leading-relaxed">${escapeHtml(step.content)}</pre>
          <div class="flex items-center justify-between gap-4 mt-2.5">
            <p class="text-xs text-ink-500 leading-relaxed flex-1">${escapeHtml(step.detail)}</p>
            ${step.confidence === null ? '' : confidenceBar(step.confidence)}
          </div>
        </div>
      </div>
    </article>
  `;
}

function setBackendStatus(connected) {
  const element = document.getElementById('backend-status');
  if (!element) return;
  element.textContent = connected === true
    ? '· Education Unit responded'
    : connected === false
      ? '· Education Unit request failed'
      : '· Service status not checked';
  element.className = connected === false
    ? 'inline-flex items-center gap-1.5 ml-1 text-rose-300'
    : 'inline-flex items-center gap-1.5 ml-1 text-brand-400/70';
}

function setRequestStatus(message, isError = false) {
  const element = document.getElementById('request-status');
  if (!element) return;
  element.textContent = message;
  element.className = isError ? 'text-xs text-rose-300' : 'text-xs text-ink-500';
}

async function requestJson(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...options.headers,
    },
  });
  let payload;
  try {
    payload = await response.json();
  } catch {
    throw new Error(`The API returned an unreadable response (${response.status}).`);
  }
  if (!response.ok) {
    const detail = typeof payload.detail === 'string' ? payload.detail : 'Request failed.';
    throw new Error(`${detail} (HTTP ${response.status})`);
  }
  return payload;
}

function setBusy(busy) {
  isProcessing = busy;
  const button = document.getElementById('play-btn');
  const label = document.getElementById('play-label');
  if (button) button.disabled = busy;
  if (label) label.textContent = busy ? 'Grounding response…' : 'Ask the co-tutor';
  ['curriculum-grade', 'curriculum-step', 'reset-btn'].forEach((id) => {
    const control = document.getElementById(id);
    if (control) control.disabled = busy;
  });
  const previous = document.getElementById('curriculum-previous');
  const next = document.getElementById('curriculum-next');
  if (previous) previous.disabled = busy || selectedStepIndex === 0;
  if (next) next.disabled = busy || selectedStepIndex === gradeSteps(selectedGrade).length - 1;
}

function renderPipeline(completedSteps) {
  PIPELINE.forEach((layer, index) => {
    const row = document.querySelector(`#pipeline-progress [data-step="${index}"]`);
    if (!row) return;
    const indicator = row.querySelector('.step-indicator');
    const label = row.querySelector('.step-label');
    const done = index < completedSteps;
    const colors = layerColors[layer] || layerColors.Atomizer;
    const iconName = layerIcons[layer] || 'check';

    if (done) {
      indicator.className = `step-indicator w-7 h-7 rounded-full flex items-center justify-center shrink-0 border transition-all duration-300 ${colors.bg} ${colors.border}`;
      indicator.innerHTML = icon(iconName, 14, colors.text);
      label.className = 'step-label text-sm transition-colors text-ink-200';
    } else {
      indicator.className = 'step-indicator w-7 h-7 rounded-full flex items-center justify-center shrink-0 border bg-ink-800/40 border-ink-700 transition-all duration-300';
      indicator.innerHTML = '<div class="w-1.5 h-1.5 rounded-full bg-ink-600"></div>';
      label.className = 'step-label text-sm transition-colors text-ink-600';
    }
  });
}

function renderAnalysis(result) {
  const intent = result.intent;
  const groundedLink = result.grounded_link;
  const steps = [
    {
      layer: 'Reasoning',
      label: `MeTTa selected ${intent.schematic_id}`,
      content: `Move: ${intent.move}\nGoal: ${intent.goal}\nDemand score: ${intent.demand_score}\nSupport request: ${intent.support_request}\nTurn: ${intent.turn}\nCurriculum step: ${intent.curriculum_step_id}`,
      detail: 'The MeTTa selector scores hard-coded pedagogical schematics from the explicit support choice and turn-based default. No emotions, engagement, or mastery are inferred. Groq does not choose the action.',
      confidence: null,
    },
    {
      layer: 'Action',
      label: 'GroundedLink returned to AtomSpace',
      content: groundedLink.atomese,
      detail: 'Python supplied the selected intent and synthetic learner input to Groq as a grounding function. The returned text is attached to the intent as a GroundedLink.',
      confidence: null,
    },
    {
      layer: 'Audit',
      label: 'Session-local episode',
      content: result.episode.atomese,
      detail: 'STI and LTI are explicit Atomese metadata links, not Classic AtomSpace attention values. Episodes are in memory and cleared when this lesson session ends.',
      confidence: null,
    },
    {
      layer: 'Action',
      label: 'Learner-facing response',
      content: result.response,
      detail: 'This is model-grounded text, not a proof or a mastery judgment.',
      confidence: null,
    },
  ];

  const container = document.getElementById('trace-steps');
  const empty = document.getElementById('trace-empty');
  if (container && empty) {
    empty.classList.add('hidden');
    container.classList.remove('hidden');
    container.classList.add('flex');
    container.innerHTML = steps.map((step, index) => traceCard(step, index === steps.length - 1)).join('');
  }
  renderPipeline(PIPELINE.length);
  const content = document.getElementById('approval-content');
  if (content) {
    content.innerHTML = `
      <p class="text-sm text-ink-200 whitespace-pre-wrap">${escapeHtml(result.response)}</p>
      <p class="mt-3 text-xs text-ink-500">MeTTa move: ${escapeHtml(intent.move)} · turn ${intent.turn}</p>
    `;
  }
}

async function ensureActiveLesson(curriculumStep) {
  await sessionTransition;
  const lessonKey = `${selectedGrade}:${curriculumStep.id}`;
  if (activeLessonKey === lessonKey) return;

  if (activeLessonKey) {
    await requestJson('/api/end-session', { method: 'POST' });
  }
  activeLessonKey = null;
  await requestJson('/api/lesson', {
    method: 'POST',
    body: JSON.stringify({
      lesson_id: `demo_${Date.now()}`,
      student_ids: [DEMO_STUDENT_ID],
      course: `AI Literacy - Grade ${selectedGrade}`,
      lesson: curriculumStep.name,
      learning_objectives: curriculumStep.learning_outcomes,
      grade_level: Number(selectedGrade),
      curriculum_step_id: curriculumStep.id,
    }),
  });
  activeLessonKey = lessonKey;
}

async function endDemoSession() {
  if (!activeLessonKey) return;
  activeLessonKey = null;
  await requestJson('/api/end-session', { method: 'POST' });
}

function scheduleSessionEnd() {
  sessionTransition = sessionTransition
    .then(() => endDemoSession())
    .catch((error) => setRequestStatus(error.message, true));
  return sessionTransition;
}

async function runTrace() {
  if (isProcessing) return;
  const statement = document.getElementById('evidence-input')?.value.trim();
  const curriculumStep = currentCurriculumStep();
  if (!statement) {
    setRequestStatus('Enter a synthetic statement first.', true);
    return;
  }

  resetResult();
  setBusy(true);
  setRequestStatus('Preparing a synthetic lesson turn…');
  try {
    await ensureActiveLesson(curriculumStep);
    setRequestStatus('MeTTa selected the teaching move; Groq is grounding it…');
    const result = await requestJson('/api/events', {
      method: 'POST',
      body: JSON.stringify({
        student_id: DEMO_STUDENT_ID,
        timestamp: new Date().toISOString(),
        text: statement,
        source: 'chat',
        support_request: document.getElementById('support-request')?.value || 'auto',
      }),
    });
    renderAnalysis(result);
    setBackendStatus(true);
    setRequestStatus(`MeTTa selected ${result.intent.schematic_id}; the grounded response and episode are recorded.`);
  } catch (error) {
    setBackendStatus(null);
    setRequestStatus(error.message, true);
  } finally {
    setBusy(false);
  }
}

function resetResult() {
  const container = document.getElementById('trace-steps');
  const empty = document.getElementById('trace-empty');
  if (container) {
    container.innerHTML = '';
    container.classList.add('hidden');
    container.classList.remove('flex');
  }
  if (empty) empty.classList.remove('hidden');
  renderPipeline(0);
  const content = document.getElementById('approval-content');
  if (content) {
    content.innerHTML = '<p class="text-xs text-ink-600 leading-relaxed">The response appears here after MeTTa selects a teaching move.</p>';
  }
}

export function initInferenceDemo() {
  document.getElementById('play-btn')?.addEventListener('click', runTrace);
  const restartSessionForSelection = () => {
    scheduleSessionEnd();
  };
  document.getElementById('curriculum-grade')?.addEventListener('change', (event) => {
    restartSessionForSelection();
    selectedGrade = event.currentTarget.value;
    selectedStepIndex = 0;
    renderCurriculumStep();
  });
  document.getElementById('curriculum-step')?.addEventListener('change', (event) => {
    restartSessionForSelection();
    const steps = gradeSteps(selectedGrade);
    selectedStepIndex = steps.findIndex((step) => step.id === event.currentTarget.value);
    if (selectedStepIndex >= 0) renderCurriculumStep();
  });
  document.getElementById('curriculum-previous')?.addEventListener('click', () => {
    if (selectedStepIndex > 0) {
      restartSessionForSelection();
      selectedStepIndex -= 1;
      renderCurriculumStep();
    }
  });
  document.getElementById('curriculum-next')?.addEventListener('click', () => {
    if (selectedStepIndex < gradeSteps(selectedGrade).length - 1) {
      restartSessionForSelection();
      selectedStepIndex += 1;
      renderCurriculumStep();
    }
  });
  document.getElementById('reset-btn')?.addEventListener('click', () => {
    scheduleSessionEnd();
    resetResult();
    setRequestStatus('');
  });

  renderCurriculumStep();
  setBackendStatus(false);
  setRequestStatus('Ask the co-tutor to begin the selected curriculum step.');
}
