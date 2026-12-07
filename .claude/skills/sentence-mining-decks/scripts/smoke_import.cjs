// Import finished decks into the real Flashi and Flashlet pages on a phone-sized screen and report what arrived.
//
//   node smoke_import.cjs --apkg A.apkg [--apkg B.apkg] --zip X.flashlet.zip [--shots DIR]
//                        [--flashi http://127.0.0.1:4177/dist-pwa/] [--flashlet http://127.0.0.1:4174/]
//
// Serve the apps first, from the flashi repo root:
//   npm run build && python3 -m http.server 4177 --directory . &            # Flashi at /dist-pwa/
//   python3 -m http.server 4174 --directory public/flashlet &               # Flashlet at /
// Exit code 1 when an import shows an error.
let pw; try { pw = require('playwright'); } catch { pw = require('@playwright/test'); }
const { chromium, devices } = pw;
const args = process.argv.slice(2), get = k => args.flatMap((x, i) => x === k ? [args[i + 1]] : []);
const flashi = get('--flashi')[0] || 'http://127.0.0.1:4177/dist-pwa/', flashlet = get('--flashlet')[0] || 'http://127.0.0.1:4174/';
const shots = get('--shots')[0] || '.';
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  let failed = false;
  if (get('--apkg').length) {
    const page = await (await b.newContext({ ...devices['iPhone 15'] })).newPage();
    page.on('pageerror', e => { failed = true; console.log('Flashi page error:', e.message); });
    await page.goto(flashi);
    for (const f of get('--apkg')) { await page.locator('#import-file').setInputFiles(f); await page.waitForTimeout(5000); }
    const rows = (await page.locator('.deck-row').allInnerTexts()).map(s => s.replace(/\n+/g, ' '));
    console.log('Flashi decks (name, new, learning, due):\n  ' + rows.join('\n  '));
    if (!rows.length) failed = true;
    await page.screenshot({ path: shots + '/flashi_home.png', fullPage: true });
  }
  if (get('--zip').length) {
    const page = await (await b.newContext({ ...devices['iPhone 15'] })).newPage();
    page.on('pageerror', e => { failed = true; console.log('Flashlet page error:', e.message); });
    for (const f of get('--zip')) {
      await page.goto(flashlet); await page.waitForTimeout(1200);                  // a fresh page for each: a second import in one session can stall
      await page.getByRole('button', { name: 'Import', exact: true }).click();     // the round + button opens a menu; it exists with or without decks
      const chooser = page.waitForEvent('filechooser');
      await page.getByText('Import file', { exact: true }).last().click();
      await (await chooser).setFiles(f); await page.waitForTimeout(5000);
      const notes = await page.locator('.error-box').allInnerTexts();
      if (notes.length) { failed = true; console.log('Flashlet import errors for ' + f + ':', notes); await page.getByRole('button', { name: 'OK' }).click().catch(() => {}); }
    }
    const text = (await page.locator('main, body').first().innerText()).split('\n').filter(s => /cards?\b/.test(s));
    console.log('Flashlet library lines with card counts:\n  ' + text.join('\n  '));
    await page.screenshot({ path: shots + '/flashlet_home.png', fullPage: true });
  }
  await b.close();
  process.exit(failed ? 1 : 0);
})();
