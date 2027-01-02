import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { censor, contains, normalize } from '../src/index.js';

const cases = JSON.parse(readFileSync(new URL('../../core/evasion-cases.json', import.meta.url), 'utf8'));

describe('evasion', () => {
  for (const t of cases.blocked) it(`blocked: ${t}`, () => assert.equal(contains(t, { lang: cases.lang }), true));
  for (const t of cases.clean) it(`clean: ${t}`, () => assert.equal(contains(t, { lang: cases.lang }), false));
  it('normalize', () => {
    assert.equal(normalize('741 b4b1! (4njing)'), '741 babi! (anjing)');
    assert.equal(normalize('кontol привет'), 'kontol привет');
  });
  it('censor', () => {
    assert.equal(censor('dasar @nj1ng!', '*', { lang: ['id'] }), 'dasar ******!');
    assert.equal(censor('ba🔥bi kau', '*', { lang: ['id'] }), '****** kau'); // panjang dihitung per unit UTF-16
    assert.equal(censor('анjiiing lu k*ntol', '*', { lang: ['id'] }).endsWith(' lu ******'), true);
  });
  it('long-input', () => {
    const start = Date.now();
    contains('a'.repeat(20000), { lang: cases.lang });
    contains('a*'.repeat(10000), { lang: cases.lang });
    assert.ok(Date.now() - start < 3000);
  });
});
