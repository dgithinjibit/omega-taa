import assert from 'node:assert/strict';
import test from 'node:test';
import { createServer } from 'vite';

function makeClassList(initial = '') {
  const classes = new Set(initial.split(/\s+/).filter(Boolean));
  return {
    add: (...tokens) => tokens.forEach((token) => classes.add(token)),
    remove: (...tokens) => tokens.forEach((token) => classes.delete(token)),
    toggle: (token, force) => {
      if (force === undefined) {
        if (classes.has(token)) {
          classes.delete(token);
          return false;
        }
        classes.add(token);
        return true;
      }
      if (force) classes.add(token);
      else classes.delete(token);
      return force;
    },
    contains: (token) => classes.has(token),
    toString: () => Array.from(classes).join(' '),
  };
}

function createFakeDom() {
  const elementsById = new Map();
  const mobileLinks = [];
  const windowListeners = new Map();

  function makeElement(id, initialClass = '', value = '') {
    const listeners = new Map();
    const attrs = new Map();
    let html = '';
    const element = {
      id,
      value,
      disabled: false,
      textContent: '',
      style: {},
      dataset: {},
      parentElement: null,
      classList: makeClassList(initialClass),
      set className(next) {
        element.classList = makeClassList(next);
      },
      get className() {
        return element.classList.toString();
      },
      set innerHTML(next) {
        html = String(next);
        registerElementsFromHtml(html);
      },
      get innerHTML() {
        return html;
      },
      setAttribute: (name, attrValue) => attrs.set(name, String(attrValue)),
      getAttribute: (name) => attrs.get(name) ?? null,
      addEventListener: (type, handler) => {
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(handler);
      },
      click: async () => {
        for (const handler of listeners.get('click') ?? []) {
          await handler({ currentTarget: element, target: element });
        }
      },
      querySelectorAll: () => [],
      querySelector: () => null,
    };
    return element;
  }

  function registerElementsFromHtml(html) {
    const tagPattern = /<([a-z0-9-]+)\b([^>]*)>/gi;
    let match;
    while ((match = tagPattern.exec(html)) !== null) {
      const attrs = match[2];
      const idMatch = /\bid="([^"]+)"/.exec(attrs);
      const classMatch = /\bclass="([^"]*)"/.exec(attrs);
      if (idMatch) {
        const id = idMatch[1];
        const existing = elementsById.get(id);
        const elem = existing ?? makeElement(id, classMatch ? classMatch[1] : '');
        if (!existing && classMatch) {
          elem.classList = makeClassList(classMatch[1]);
        }
        if (id === 'evidence-input') {
          const textMatch = /<textarea[^>]*id="evidence-input"[^>]*>([\s\S]*?)<\/textarea>/.exec(html);
          if (textMatch) elem.value = textMatch[1];
        }
        if (id === 'support-request') {
          elem.value = 'auto';
        }
        elementsById.set(id, elem);
      }
      if (classMatch && classMatch[1].split(/\s+/).includes('mobile-link')) {
        mobileLinks.push(makeElement('', classMatch[1]));
      }
    }
    const bar = elementsById.get('curriculum-evidence-bar');
    if (bar && !bar.parentElement) {
      bar.parentElement = makeElement('curriculum-evidence-progress');
    }
  }

  const app = makeElement('app');
  elementsById.set('app', app);

  const document = {
    getElementById: (id) => elementsById.get(id) ?? null,
    querySelectorAll: (selector) => (selector === '.mobile-link' ? mobileLinks : []),
    querySelector: () => null,
  };
  const window = {
    scrollY: 0,
    addEventListener: (type, handler) => {
      if (!windowListeners.has(type)) windowListeners.set(type, []);
      windowListeners.get(type).push(handler);
    },
  };

  return { document, window, elementsById, windowListeners };
}

test('mobile menu toggles cleanly and backend status reports accurate lifecycle states', async () => {
  const dom = createFakeDom();
  const originalDocument = globalThis.document;
  const originalWindow = globalThis.window;
  const originalFetch = globalThis.fetch;

  globalThis.document = dom.document;
  globalThis.window = dom.window;

  let fetchMode = 'fail';
  globalThis.fetch = async (path) => {
    if (fetchMode === 'fail') {
      return {
        ok: false,
        status: 503,
        json: async () => ({ detail: 'Synthetic backend offline.' }),
      };
    }
    if (path === '/api/lesson') {
      return { ok: true, status: 200, json: async () => ({ lesson_id: 'demo' }) };
    }
    return {
      ok: true,
      status: 200,
      json: async () => ({
        response: 'Synthetic grounded response.',
        intent: {
          move: 'question',
          goal: 'invite-a-response',
          schematic_id: 'follow-session-scaffold',
          demand_score: 0.4,
          support_request: 'auto',
          turn: 1,
          curriculum_step_id: '1.1',
        },
        grounded_link: { atomese: '(GroundedLink ...)' },
        episode: { atomese: '(InteractionEpisode ...)' },
      }),
    };
  };

  const server = await createServer({
    server: { middlewareMode: true, hmr: false },
    appType: 'custom',
    logLevel: 'silent',
  });

  try {
    await server.ssrLoadModule('/src/main.js');

    // C2: Clicking the mobile menu toggle opens then closes the menu (not double-toggled).
    const toggle = dom.document.getElementById('menu-toggle');
    const mobileMenu = dom.document.getElementById('mobile-menu');
    assert.equal(mobileMenu.classList.contains('hidden'), true);
    await toggle.click();
    assert.equal(mobileMenu.classList.contains('hidden'), false);
    await toggle.click();
    assert.equal(mobileMenu.classList.contains('hidden'), true);
    assert.equal(dom.windowListeners.get('scroll')?.length, 1);

    // C3: Startup status is unchecked, error marks failure, success marks responded.
    const backendStatus = dom.document.getElementById('backend-status');
    assert.equal(backendStatus.textContent, '· Service status not checked');

    const playBtn = dom.document.getElementById('play-btn');
    await playBtn.click();
    assert.equal(backendStatus.textContent, '· Education Unit request failed');

    fetchMode = 'ok';
    await playBtn.click();
    assert.equal(backendStatus.textContent, '· Education Unit responded');
  } finally {
    await server.close();
    globalThis.document = originalDocument;
    globalThis.window = originalWindow;
    globalThis.fetch = originalFetch;
  }
});

