/* Kontrollerer alt i appstore/ mot Apples grenser, og at det som må fylles inn av eieren, er fylt inn.
 *   node appstore/sjekk.js            feil i tekst og bilder gir kode 1; det som mangler fra eieren, listes
 *   node appstore/sjekk.js --innsending   også manglende kontaktadresse og ansvarlig gir kode 1 */
'use strict';
const fs = require('fs'), path = require('path');
const H = (...p) => path.join(__dirname, ...p), feil = [], mangler = [], lages = [];
const les = (l, f) => { try { return fs.readFileSync(H('metadata', l, f + '.txt'), 'utf8').trim(); } catch (e) { feil.push(l + '/' + f + ' mangler'); return ''; } };
const tegn = (s) => [...s].length, byte = (s) => Buffer.byteLength(s);
const MAKS = { name: 30, subtitle: 30, promotional_text: 170, description: 4000, release_notes: 4000 };
for (const l of ['no', 'en-US']) {
  for (const f in MAKS) { const t = les(l, f), n = tegn(t); console.log(l.padEnd(6), f.padEnd(17), n + ' / ' + MAKS[f] + ' tegn');
    if (!n || n > MAKS[f]) feil.push(`${l}/${f}: ${n} tegn (maks ${MAKS[f]})`);
    if (/\p{Extended_Pictographic}/u.test(t)) feil.push(`${l}/${f}: emoji`);
    if (/<[a-z]+[ >]/i.test(t)) feil.push(`${l}/${f}: HTML støttes ikke`);
    if (/myfitnesspal|lifesum|yazio|strava|garmin|android|google play/i.test(t)) feil.push(`${l}/${f}: navn på andre apper eller plattformer`); }
  if (tegn(les(l, 'name')) < 2) feil.push(l + '/name: minst 2 tegn');
  const k = les(l, 'keywords'), ord = k.split(','); console.log(l.padEnd(6), 'keywords'.padEnd(17), byte(k) + ' / 100 byte (æøå teller 2)');
  if (byte(k) > 100) feil.push(`${l}/keywords: ${byte(k)} byte (maks 100)`);
  if (/, | ,/.test(k)) feil.push(l + '/keywords: mellomrom rundt komma kaster bort plass');
  if (new Set(ord).size !== ord.length) feil.push(l + '/keywords: samme ord to ganger');
  const brukt = (les(l, 'name') + ' ' + les(l, 'subtitle')).toLowerCase().split(/[^\p{L}\d]+/u);
  ord.forEach(o => { if (tegn(o) < 3) feil.push(`${l}/keywords: «${o}» er for kort`); if (brukt.includes(o)) feil.push(`${l}/keywords: «${o}» står allerede i navn eller undertittel`); });
}
const n = les('review', 'notes'); console.log('review notes'.padEnd(24), byte(n) + ' / 4000 byte'); if (byte(n) > 4000) feil.push('review/notes er for lang');
// Skjermbilder: PNG 1320 × 2868 uten gjennomsiktighet, 1–10 per språk
for (const l of ['no', 'en-US']) { const d = H('skjermbilder', l), b = fs.existsSync(d) ? fs.readdirSync(d).filter(f => f.endsWith('.png')) : [];
  console.log('skjermbilder', l, b.length); if (b.length > 10) feil.push(`skjermbilder/${l}: ${b.length} bilder (maks 10)`); if (!b.length) lages.push(l);
  b.forEach(f => { const x = Buffer.alloc(33), fd = fs.openSync(path.join(d, f)); fs.readSync(fd, x, 0, 33, 0); fs.closeSync(fd);
    if (x.readUInt32BE(16) !== 1320 || x.readUInt32BE(20) !== 2868) feil.push(`${l}/${f}: feil størrelse`); if (x[25] !== 2) feil.push(`${l}/${f}: må være RGB uten alfakanal`); }); }
// Tallet på øvelser i teksten skal stemme med appen
const w = { window: {} }; new Function('window', fs.readFileSync(H('..', 'src', 'exercises-art.js'), 'utf8'))(w.window);
const ant = Object.keys(w.window.COACH_EX_CANVA).length;
for (const l of ['no', 'en-US']) for (const m of les(l, 'description').matchAll(/(\d+) (?:øvelser|exercises)/g)) if (+m[1] !== ant) feil.push(`${l}/description sier ${m[1]} øvelser, appen har ${ant}`);
const c = JSON.parse(fs.readFileSync(H('..', 'web.config.json'), 'utf8'));
if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c.kontaktEpost || '')) mangler.push('kontaktEpost i web.config.json');
if (!c.ansvarlig) mangler.push('ansvarlig i web.config.json (navn på behandlingsansvarlig)');
if (mangler.length) console.log('\nMANGLER FRA EIEREN:\n- ' + mangler.join('\n- '));
if (lages.length) console.log('\nSkjermbilder er ikke laget (' + lages.join(', ') + '): kjør appstore/skjermbilder.py');
if (feil.length) console.log('\nFEIL:\n- ' + feil.join('\n- '));
if (!feil.length) console.log('\nAlle grenser er holdt.');
process.exit(feil.length || ((mangler.length || lages.length) && process.argv.includes('--innsending')) ? 1 : 0);
