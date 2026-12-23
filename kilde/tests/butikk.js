// App Store-tekstene, personvernerklæringen og demodataene. Kjøres fra test.js.
const { test } = require('node:test');
const assert = require('assert'), fs = require('fs'), path = require('path');
const { spawnSync } = require('child_process');
const K = path.join(__dirname, '..');
const kjor = (...a) => spawnSync(process.execPath, a, { cwd: K, encoding: 'utf8' });

test('App Store-tekstene holder Apples grenser', () => {
  const r = kjor('appstore/sjekk.js'); assert.strictEqual(r.status, 0, r.stdout + r.stderr);
});
test('Demodataene er syntetiske, like hver gang og uten merker', () => {
  const a = kjor('appstore/demodata.js', '--json', '--dato', '2027-02-10'), b = kjor('appstore/demodata.js', '--json', '--dato', '2027-02-10');
  assert.strictEqual(a.status, 0, a.stderr); assert.strictEqual(a.stdout, b.stdout);
  const d = JSON.parse(a.stdout); assert.strictEqual(d.meta.profile.name, '');
  assert.ok(Object.values(d.products).every(p => p.brand === '')); assert.ok(Object.keys(d.days).every(x => x <= '2027-02-10'));
});
test('Personvernerklæringen nevner det koden lagrer og sender', () => {
  const w = { window: {} }; new Function('window', fs.readFileSync(path.join(K, 'src', 'policy.js'), 'utf8'))(w.window);
  const p = w.window.COACH_POLICY;
  // meta/diag (trykk og feil), push_subs, matoppslag og innlogging: står de i koden, skal de stå i erklæringen.
  for (const ord of ['Feilsøking', 'trykk på knapper', 'varslingsadresse', 'Supabase', 'Open Food Facts', 'Kassalapp', 'Apple', 'GitHub', 'IP-adresse', 'samtykke', 'Datatilsynet', 'Hvor lenge']) assert.ok(p.includes(ord), ord);
  assert.ok(p.includes('@@KONTAKT@@') && p.includes('@@ANSVARLIG@@') && w.window.COACH_SUPPORT.includes('@@KONTAKT@@'), 'adressen settes inn av build.js fra web.config.json');
  assert.doesNotMatch(p + w.window.COACH_SUPPORT, /kommer snart/);
  const l = w.window.COACH_LICENSES; for (const ord of ['Z-Anatomy', 'BodyParts3D', 'by-sa/4.0', 'Endret av Coach', 'ODbL', 'creativecommons.org/licenses/by/4.0', 'Mattilsynet']) assert.ok(l.includes(ord), ord);
});
