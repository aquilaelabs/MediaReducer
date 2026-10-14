// Quality bias on Filtering & Scoring: the fourth card in Scoring & Ordering.
//
// What a person sees and does with it:
//   • the row is four cards side by side, like Eligibility Filters below it —
//     the score balance no longer spans two columns;
//   • with File size optimization unchecked the slider is locked, ghosted, and
//     says what unlocks it; checking the box hands it back;
//   • a moved slider offers Save, and the value survives a save and a reload;
//   • on a phone the row stacks to one column and the page never scrolls
//     sideways.
//
// The page is put back the way it was found, since later tests share the app.
const BASE = process.env.MR_BASE_URL || 'http://127.0.0.1:7474';
const PW = process.env.PLAYWRIGHT_MODULE || 'playwright';
const { chromium } = await import(PW);
const b = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});

let ok = true;
function check(name, cond, extra) {
  console.log((cond ? 'PASS ' : 'FAIL ') + name + (cond ? '' : '   ' + JSON.stringify(extra ?? '')));
  ok = ok && cond;
}

const errs = [];
const p = await b.newPage({ viewport: { width: 1400, height: 900 } });
p.on('pageerror', e => errs.push(e.message));

async function open() {
  for (let i = 0; i < 5; i++) {
    try { await p.goto(BASE + '/explorer', { waitUntil: 'load', timeout: 45000 }); break; }
    catch (_) { await p.waitForTimeout(1000); }
  }
  await p.evaluate(() => document.querySelectorAll('.modal.show')
    .forEach(m => window.bootstrap && bootstrap.Modal.getInstance(m)?.hide()));
  await p.waitForTimeout(300);
  if (!(await p.evaluate(() => document.getElementById('fs-scoring')?.classList.contains('show')))) {
    await p.click('[data-bs-target="#fs-scoring"]');
    await p.waitForFunction(() => document.getElementById('fs-scoring')?.classList.contains('show')
      && !document.getElementById('fs-scoring')?.classList.contains('collapsing'));
  }
}

async function save() {
  await p.click('#btn-cfg-save');
  await p.waitForFunction(() => {
    const s = document.getElementById('btn-cfg-save');
    return s && s.textContent.trim() === 'Save' && s.disabled;
  }, null, { timeout: 30000 });
}

const lockState = () => p.evaluate(() => ({
  disabled: document.getElementById('c-qbias').disabled,
  ghosted: document.getElementById('qbias-card').classList.contains('connection-ghost'),
  note: !document.getElementById('qbias-unlock-note').hidden,
  noteText: document.getElementById('qbias-unlock-note').textContent.trim(),
}));

await open();
const original = await p.evaluate(() => ({
  tie: document.getElementById('c-tie-on').checked,
  bias: document.getElementById('c-qbias').value,
}));

// ── Four even cards ─────────────────────────────────────────────────────────
const row = await p.evaluate(() => [...document.querySelectorAll('#fs-scoring .score-order-grid > .filter-score-card')]
  .map(c => { const r = c.getBoundingClientRect(); return { top: Math.round(r.top), w: Math.round(r.width) }; }));
check('Scoring & Ordering holds four cards', row.length === 4, row);
check('...side by side in one row', new Set(row.map(r => r.top)).size === 1, row);
check('...of equal width', Math.max(...row.map(r => r.w)) - Math.min(...row.map(r => r.w)) <= 1, row);
const last = await p.evaluate(() =>
  document.querySelector('#fs-scoring .score-order-grid > .filter-score-card:last-child')?.id);
check('Quality bias is the last card in the row', last === 'qbias-card', last);

// ── Locked until File size optimization is on ───────────────────────────────
if (original.tie) await p.click('#c-tie-on');
let s = await lockState();
check('with File size optimization off the slider is locked and ghosted',
      s.disabled && s.ghosted, s);
check('...and says what unlocks it', s.note && /File size optimization/.test(s.noteText), s);
await p.click('#c-tie-on');
s = await lockState();
check('turning File size optimization on hands the slider back', !s.disabled && !s.ghosted && !s.note, s);

// ── Save and reload ─────────────────────────────────────────────────────────
await p.evaluate(() => {
  const el = document.getElementById('c-qbias');
  el.value = '70';
  el.dispatchEvent(new Event('input', { bubbles: true }));
});
check('moving the slider offers Save',
      await p.evaluate(() => !document.getElementById('btn-cfg-save').disabled));
await save();
await open();
check('the value survives a save and a reload',
      await p.evaluate(() => document.getElementById('c-qbias').value) === '70');
check('...and reads as saved, not as an edit',
      await p.evaluate(() => document.getElementById('btn-cfg-save').disabled));

// Put it back the way it was found.
await p.evaluate(o => {
  const el = document.getElementById('c-qbias');
  el.value = o.bias;
  el.dispatchEvent(new Event('input', { bubbles: true }));
}, original);
if (!original.tie) await p.click('#c-tie-on');
if (await p.evaluate(() => !document.getElementById('btn-cfg-save').disabled)) await save();

// ── Phone ───────────────────────────────────────────────────────────────────
await p.setViewportSize({ width: 390, height: 844 });
await p.waitForTimeout(300);
const phone = await p.evaluate(() => ({
  lefts: [...document.querySelectorAll('#fs-scoring .score-order-grid > .filter-score-card')]
    .map(c => Math.round(c.getBoundingClientRect().left)),
  overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
}));
check('on a phone the four cards stack in one column', new Set(phone.lefts).size === 1, phone);
check('...and the page does not scroll sideways', phone.overflow <= 0, phone);

check('no page errors', errs.length === 0, errs.join(' | '));
console.log('RESULT:', ok ? 'PASS' : 'FAIL');
await b.close();
process.exit(ok ? 0 : 1);
