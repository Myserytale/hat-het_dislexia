// End-to-end smoke test + axe-core WCAG 2.1 AA audit in all 5 themes.
// Needs the app running (backend :8000 + `npm run dev`, or the Docker image) and a local Chrome/Chromium.
//   BASE_URL=http://localhost:5173 CHROME_PATH=/usr/bin/google-chrome npm run e2e
import { chromium } from 'playwright-core';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const BASE_URL = process.env.BASE_URL || 'http://localhost:5173';
const THEMES = ['pastel-cream', 'pastel-mint', 'pastel-peach', 'pastel-sky', 'pastel-dark'];
const axeSource = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');

let failures = 0;
const step = async (name, fn) => {
  try {
    await fn();
    console.log(`  ✓ ${name}`);
  } catch (error) {
    failures += 1;
    console.log(`  ✗ ${name}\n      ${String(error.message).split('\n')[0]}`);
  }
};
const expect = (ok, message) => { if (!ok) throw new Error(message); };

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : { channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const consoleErrors = [];
page.on('pageerror', (e) => consoleErrors.push(String(e)));
page.on('console', (m) => m.type() === 'error' && consoleErrors.push(m.text()));
page.on('dialog', (d) => { consoleErrors.push(`native dialog: ${d.message()}`); d.dismiss(); });
const chatRequests = [];
page.on('request', (r) => r.url().includes('/api/ai/chat') && chatRequests.push(r));

console.log(`E2E smoke flow against ${BASE_URL}`);
await page.goto(BASE_URL);

await step('Home loads', async () => {
  await page.getByRole('heading', { name: 'Hát-Hét Dislexia' }).waitFor();
});

await step('Accessibility preferences apply', async () => {
  await page.getByRole('button', { name: /Culori, Font/ }).click();
  await page.getByLabel('🔤 Font prietenos cu dislexia').selectOption('OpenDyslexic');
  await page.getByLabel('🎨 Paletă pastel').selectOption('pastel-sky');
  await page.getByRole('button', { name: /Mărește fontul/ }).click();
  expect(await page.evaluate(() => document.body.className) === 'theme-pastel-sky', 'theme not applied');
  await page.getByRole('button', { name: /Culori, Font/ }).click();
});

await step('Learning mode: open lesson, quiz, mind map', async () => {
  await page.getByRole('button', { name: '📘 Învățare' }).click();
  await page.locator('.card', { hasText: 'Substantivul: Gen, Număr și Cazuri' }).getByRole('button', { name: /Deschide lecția/ }).click();
  await page.locator('.chunk-card').waitFor();
  await page.locator('.schema-node').first().click();
  await page.locator('#schema-node-details').waitFor();
});

await step('Lumi answers inside a lesson', async () => {
  await page.getByRole('button', { name: /Asistent AI Lumi/ }).click();
  await page.getByLabel('Întrebarea ta pentru Lumi').fill('Ce este genitivul?');
  await page.getByRole('button', { name: 'Trimite' }).click();
  await page.locator('.chat-bubble.ai').nth(1).waitFor();
  expect(JSON.parse(chatRequests[0].postData()).context_id === 'substantivul-si-cazurile', 'lesson context missing');
});

await step('Exam mode has no AI and submits', async () => {
  await page.getByRole('button', { name: '🎓 Examen' }).click();
  await page.getByLabel('2. Numele tău').fill('E2E');
  await page.getByRole('button', { name: /Încep simularea|Continuă simularea/ }).click();
  expect(await page.getByRole('button', { name: /Lumi/ }).count() === 0, 'Lumi visible during exam');
  await page.locator('.option-label').first().click();
  await page.getByRole('button', { name: '📨 Trimite lucrarea' }).click();
  await page.getByRole('button', { name: 'Da, trimit lucrarea' }).click();
  await page.locator('.score-display').waitFor();
});

await step('Results redirect to a recommended lesson', async () => {
  await page.getByRole('button', { name: /Deschide lecția/ }).first().click();
  await page.locator('.chunk-card').waitFor();
});

await step('No console errors or native alert/confirm dialogs', async () => {
  expect(consoleErrors.length === 0, consoleErrors.join(' | '));
});

// ---------------- WCAG audit ----------------
console.log('\naxe-core WCAG 2.1 A/AA audit (serious + critical violations fail the run)');
const VIEWS = {
  home: async (p) => p.getByRole('button', { name: '🏠 Acasă' }).click(),
  learning: async (p) => { await p.getByRole('button', { name: '📘 Învățare' }).click(); await p.locator('h3').first().waitFor(); },
  exam: async (p) => { await p.getByRole('button', { name: '🎓 Examen' }).click(); await p.locator('input[name=exam-select]').first().waitFor(); },
  results: async (p) => { await p.getByRole('button', { name: '📈 Rezultatele mele' }).click(); await p.waitForTimeout(400); },
};
const audit = await browser.newPage({ viewport: { width: 1280, height: 900 } });
await audit.goto(BASE_URL);
for (const theme of THEMES) {
  await audit.evaluate((t) => {
    localStorage.setItem('dyslexia_preferences', JSON.stringify({ ...JSON.parse(localStorage.getItem('dyslexia_preferences') || '{}'), color_theme: t }));
  }, theme);
  const panel = audit.getByRole('button', { name: /Culori, Font/ });
  if ((await panel.getAttribute('aria-expanded')) !== 'true') await panel.click();
  await audit.getByLabel('🎨 Paletă pastel').selectOption(theme);
  await audit.mouse.move(0, 0);
  for (const [view, open] of Object.entries(VIEWS)) {
    await step(`${theme} / ${view}`, async () => {
      await open(audit);
      await audit.mouse.move(0, 0);
      await audit.waitForTimeout(250); // let colour transitions settle
      await audit.evaluate(axeSource);
      const result = await audit.evaluate(() => window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] },
      }));
      const bad = result.violations.filter((v) => ['serious', 'critical'].includes(v.impact));
      expect(bad.length === 0, bad.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(' ')).join(', ')}`).join('; '));
    });
  }
}

await browser.close();
console.log(failures ? `\n${failures} check(s) failed` : '\nAll checks passed');
process.exit(failures ? 1 : 0);
