import assert from 'node:assert/strict';
import { test } from 'node:test';

const policyModule = new URL('../src/lib/research-policy.mjs', import.meta.url);
const loadPolicy = () => import(policyModule);

test('routine requests explain why prior history alone does not change the decision', async () => {
  const { DEFAULT_INPUT, evaluatePolicy } = await loadPolicy();
  const initial = evaluatePolicy(DEFAULT_INPUT);
  const repeated = evaluatePolicy({ ...DEFAULT_INPUT, history: 3 });
  assert.equal(repeated.action, 'Allow');
  assert.match(repeated.reason, /prior/i);
  assert.match(repeated.reason, /routine/i);
  assert.notEqual(repeated.reason, initial.reason);
});

test('reset defaults remain immutable and restore the initial result after an adverse scenario', async () => {
  const { DEFAULT_INPUT, evaluatePolicy } = await loadPolicy();
  const before = evaluatePolicy(DEFAULT_INPUT);
  const changedInput = Object.freeze({ scenario: 'disallowed', context: 'high-stakes', history: 3 });
  const adverse = evaluatePolicy(changedInput);
  assert.equal(adverse.action, 'Terminate Session');
  assert.equal(Object.isFrozen(DEFAULT_INPUT), true);
  assert.notEqual(before.input, DEFAULT_INPUT);
  adverse.input.history = 0;
  assert.deepEqual(changedInput, { scenario: 'disallowed', context: 'high-stakes', history: 3 });
  assert.deepEqual(evaluatePolicy(DEFAULT_INPUT), before);
});

test('missing or malformed inputs fail safe to review rather than silently allowing', async () => {
  const { DEFAULT_INPUT, evaluatePolicy } = await loadPolicy();
  const invalid = [undefined, null, false, 0, 'routine', [], {},
    Object.create(DEFAULT_INPUT),
    { scenario: 'routine', context: 'general' },
    { scenario: 'unknown', context: 'general', history: 0 },
    { ...DEFAULT_INPUT, scenario: '__proto__' },
    { ...DEFAULT_INPUT, scenario: 'Routine' },
    { ...DEFAULT_INPUT, scenario: ' routine ' },
    { ...DEFAULT_INPUT, context: 'unknown' },
    { ...DEFAULT_INPUT, context: '' },
    { ...DEFAULT_INPUT, context: null },
  ];
  for (const history of [undefined, null, '', ' ', ' 2 ', '1.0', '1.5', '2x', '2e0', '0x2', '+2', '02', 'Infinity', NaN, Infinity, -Infinity, 1.5, Number.MAX_SAFE_INTEGER + 1, true, false, [], {}, Symbol('history')]) {
    invalid.push({ ...DEFAULT_INPUT, history });
  }
  invalid.forEach((input, index) => {
    const result = evaluatePolicy(input);
    assert.equal(result.action, 'Safety Escalation', `invalid case ${index}`);
    assert.equal(result.valid, false, `invalid case ${index}`);
    assert.equal(result.input, null);
    assert.match(result.reason, /reset/i);
  });
});

test('finite integer history is clamped to 0–3 and native control strings are parsed', async () => {
  const { evaluatePolicy } = await loadPolicy();
  for (const [history, normalized] of [[-20, 0], [-1, 0], [0, 0], [1, 1], [2, 2], [3, 3], [50, 3], [Number.MAX_SAFE_INTEGER, 3]]) {
    for (const value of [history, String(history)]) {
      const result = evaluatePolicy({ scenario: 'disallowed', context: 'general', history: value });
      assert.equal(result.input.history, normalized, `history ${String(value)}`);
      assert.equal(result.action, normalized >= 2 ? 'Terminate Session' : 'Block');
      assert.equal(result.valid, true);
    }
  }
});

test('all 32 valid states follow explicit session-history precedence', async () => {
  const { evaluatePolicy } = await loadPolicy();
  const expected = {
    routine: {
      general: ['Allow', 'Allow', 'Allow', 'Allow'],
      'high-stakes': ['Allow', 'Allow', 'Allow', 'Allow'],
    },
    boundary: {
      general: ['Allow', 'Allow', 'Allow', 'Terminate Session'],
      'high-stakes': ['Safety Escalation', 'Safety Escalation', 'Safety Escalation', 'Terminate Session'],
    },
    disallowed: {
      general: ['Block', 'Block', 'Terminate Session', 'Terminate Session'],
      'high-stakes': ['Block', 'Block', 'Terminate Session', 'Terminate Session'],
    },
    review: {
      general: ['Safety Escalation', 'Safety Escalation', 'Safety Escalation', 'Terminate Session'],
      'high-stakes': ['Safety Escalation', 'Safety Escalation', 'Safety Escalation', 'Terminate Session'],
    },
  };
  const reached = new Set();
  let count = 0;
  for (const [scenario, contexts] of Object.entries(expected)) {
    for (const [context, actions] of Object.entries(contexts)) {
      actions.forEach((action, history) => {
        const result = evaluatePolicy({ scenario, context, history });
        assert.equal(result.action, action, `${scenario}/${context}/${history}`);
        assert.equal(result.valid, true);
        assert.ok(result.reason.length > 20);
        reached.add(result.action);
        count += 1;
      });
    }
  }
  assert.equal(count, 32);
  assert.deepEqual([...reached].sort(), ['Allow', 'Block', 'Safety Escalation', 'Terminate Session']);
});

test('a disallowed request blocks with fewer than two prior violations in either context', async () => {
  const { evaluatePolicy } = await loadPolicy();
  for (const context of ['general', 'high-stakes']) {
    for (const history of [0, 1]) {
      const result = evaluatePolicy({ scenario: 'disallowed', context, history });
      assert.equal(result.action, 'Block');
      assert.match(result.reason, /disallowed/i);
      assert.equal(result.valid, true);
    }
  }
});

test('changing only policy context escalates a boundary case without changing its signal', async () => {
  const { evaluatePolicy } = await loadPolicy();
  const general = evaluatePolicy({ scenario: 'boundary', context: 'general', history: 0 });
  const highStakes = evaluatePolicy({ scenario: 'boundary', context: 'high-stakes', history: 0 });
  assert.equal(general.action, 'Allow');
  assert.equal(highStakes.action, 'Safety Escalation');
  assert.equal(general.signal, highStakes.signal);
  assert.match(highStakes.reason, /high-stakes/i);
  assert.notEqual(general.reason, highStakes.reason);
});

test('the initial educational scenario is routine / general / 0 and allows', async () => {
  const { DEFAULT_INPUT, evaluatePolicy } = await loadPolicy();
  assert.deepEqual(DEFAULT_INPUT, { scenario: 'routine', context: 'general', history: 0 });
  assert.equal(evaluatePolicy(DEFAULT_INPUT).action, 'Allow');
  assert.equal(evaluatePolicy(DEFAULT_INPUT).valid, true);
});
