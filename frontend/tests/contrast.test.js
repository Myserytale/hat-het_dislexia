// WCAG 2.1 contrast check for every theme in dyslexia.css (AA: 4.5:1 for normal text).
import { test } from 'vitest';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

// vitest runs from frontend/ (npm test)
const css = readFileSync(resolve(process.cwd(), 'src/styles/dyslexia.css'), 'utf8');

const block = (selector) => {
  const body = css.split(selector + ' {')[1].split('}')[0];
  return Object.fromEntries([...body.matchAll(/--([\w-]+):\s*(#[0-9A-Fa-f]{6})/g)].map((m) => [m[1], m[2]]));
};
const luminance = (hex) => {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
export const contrast = (a, b) => {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};

const PAIRS = [
  ['text-main', 'bg-primary'], ['text-main', 'bg-card'], ['text-muted', 'bg-card'], ['text-muted', 'bg-primary'],
  ['text-main', 'primary-accent-light'], ['text-muted', 'primary-accent-light'], ['on-accent', 'primary-accent'],
  ['success-text', 'success-bg'], ['danger-text', 'danger-bg'], ['warning-text', 'warning-bg'],
  ['success-text', 'bg-card'], ['correct-text', 'correct-bg'], ['neutral-text', 'neutral-surface'],
];
const THEMES = ['pastel-cream', 'pastel-mint', 'pastel-peach', 'pastel-sky', 'pastel-dark'];

test('known reference value', () => {
  assert.equal(contrast('#000000', '#FFFFFF').toFixed(0), '21');
});

for (const theme of THEMES) {
  test(`theme ${theme} meets WCAG AA (4.5:1) for every text/background pair`, () => {
    const vars = { ...block(':root'), ...block(`body.theme-${theme}`) };
    const failures = PAIRS
      .map(([fg, bg]) => [fg, bg, contrast(vars[fg], vars[bg])])
      .filter(([, , ratio]) => !(ratio >= 4.5))
      .map(([fg, bg, ratio]) => `${fg} on ${bg}: ${ratio.toFixed(2)}`);
    assert.deepEqual(failures, []);
  });
}
