/* Laster ned tredjepartsfilene Coach bruker til kilde/vendor/, slik at appen (nettsiden og iOS-appen) ikke henter kode fra
 * jsDelivr eller fonter fra Google mens den kjører. Apple krever at koden ligger i appen (retningslinje 2.5.2).
 *
 *   node tools/vendor.js            # last ned det som mangler og kontroller alt mot tools/vendor-lock.json
 *   node tools/vendor.js --update   # etter versjonsbytte: last ned på nytt og skriv nye sjekksummer
 *
 * vendor/ er ikke i git (se .gitignore); build.js kopierer innholdet til dist/web/. */
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = path.join(__dirname, '..');
const OUT = path.join(ROOT, 'vendor');
const LOCK = path.join(__dirname, 'vendor-lock.json');
const UPDATE = process.argv.includes('--update');
const CDN = 'https://cdn.jsdelivr.net/npm/';

/* Filer med kjent SRI-hash fra før (samme som sto i koden) kontrolleres i tillegg mot den. */
const FILES = [
  { to: 'lib/supabase.js', from: CDN + '@supabase/supabase-js@2.117.3/dist/umd/supabase.js', sri: 'sha384-BWcjm9OdFth9TbhCxZPdm+gAOUMAzQy9nmTs12ioXdCcbVnJaPMn+fMUoQCLt60R' },
  { to: 'lib/zxing.min.js', from: CDN + '@zxing/library@0.21.3/umd/index.min.js', sri: 'sha384-BzBxP10ZE72aitqj5UMmUsbKFliP/DZqA8Wq+BNNhlIJDGoEd1tpkMYXOg9+n6sB' },
  { to: 'lib/tesseract/tesseract.min.js', from: CDN + 'tesseract.js@6.0.1/dist/tesseract.min.js', sri: 'sha384-r1ru3tcf6FhnCFR4B7pIFG+BhFF9LlFtz/P1y4pblWn3AGs9y3lBx5SKLNf4+rED' },
  { to: 'lib/tesseract/worker.min.js', from: CDN + 'tesseract.js@6.0.1/dist/worker.min.js' },
  { to: 'lib/tesseract/core/tesseract-core-lstm.wasm.js', from: CDN + 'tesseract.js-core@6.0.0/tesseract-core-lstm.wasm.js' },
  { to: 'lib/tesseract/core/tesseract-core-simd-lstm.wasm.js', from: CDN + 'tesseract.js-core@6.0.0/tesseract-core-simd-lstm.wasm.js' },
  { to: 'lib/tesseract/lang/nor.traineddata.gz', from: CDN + '@tesseract.js-data/nor@1.0.0/4.0.0_best_int/nor.traineddata.gz' }
];

/* Temafontene: én CSS-fil per tema (fonts/<tema>.css) med bare latin og latin-ext, og woff2-filene ved siden av. */
function themeFonts() {
  const src = fs.readFileSync(path.join(ROOT, 'src', 'app.js'), 'utf8');
  const out = [];
  const rx = /\{ id: '([a-z0-9-]+)'[^\n]*?font: '([^']+)'/g;
  let m;
  while ((m = rx.exec(src))) out.push({ id: m[1], q: m[2] });
  if (!out.length) throw new Error('Fant ingen temafonter i src/app.js');
  return out;
}

const sha = (alg, buf) => alg + '-' + crypto.createHash(alg).update(buf).digest('base64');

async function get(url, headers) {
  const r = await fetch(url, { headers });
  if (!r.ok) throw new Error(url + ': HTTP ' + r.status);
  return Buffer.from(await r.arrayBuffer());
}

function write(rel, buf) {
  const p = path.join(OUT, rel);
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, buf);
}

async function main() {
  const lock = fs.existsSync(LOCK) ? JSON.parse(fs.readFileSync(LOCK, 'utf8')) : {};
  const next = {};
  const have = rel => fs.existsSync(path.join(OUT, rel));
  const check = (rel, buf) => {
    const h = sha('sha256', buf);
    if (!UPDATE && lock[rel] && lock[rel] !== h) throw new Error(rel + ': sjekksummen stemmer ikke (' + h + ' ≠ ' + lock[rel] + '). Kjør med --update bare hvis versjonen er endret med vilje.');
    next[rel] = h;
  };

  for (const f of FILES) {
    const buf = !UPDATE && have(f.to) ? fs.readFileSync(path.join(OUT, f.to)) : await get(f.from);
    if (f.sri && sha('sha384', buf) !== f.sri) throw new Error(f.to + ': SRI-hashen stemmer ikke med ' + f.sri);
    check(f.to, buf);
    write(f.to, buf);
    console.log('ok', f.to, Math.round(buf.length / 1024) + ' KB');
  }

  /* Google gir woff2 bare til nyere nettlesere; derfor en vanlig Chrome-UA (ikke brukerens data). */
  const UA = { 'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36' };
  for (const t of themeFonts()) {
    const rel = 'fonts/' + t.id + '.css';
    let css;
    if (!UPDATE && have(rel)) css = fs.readFileSync(path.join(OUT, rel), 'utf8');
    else {
      const raw = (await get('https://fonts.googleapis.com/css2?' + t.q + '&display=swap', UA)).toString('utf8');
      /* Behold bare blokkene for latin og latin-ext (norske bokstaver ligger i latin). */
      const blocks = raw.split(/(?=\/\* )/).filter(b => /^\/\* latin(-ext)? \*\//.test(b));
      if (!blocks.length) throw new Error(t.id + ': fant ingen latin-fonter');
      css = '';
      for (const b of blocks) {
        const u = (b.match(/url\((https:\/\/fonts\.gstatic\.com\/[^)]+\.woff2)\)/) || [])[1];
        if (!u) throw new Error(t.id + ': mangler woff2-adresse');
        const name = 'files/' + crypto.createHash('sha1').update(u).digest('hex').slice(0, 16) + '.woff2';
        if (!have('fonts/' + name)) write('fonts/' + name, await get(u));
        css += b.replace(u, name);
      }
    }
    check(rel, Buffer.from(css));
    write(rel, css);
    for (const f of css.match(/files\/[0-9a-f]+\.woff2/g) || []) check('fonts/' + f, fs.readFileSync(path.join(OUT, 'fonts', f)));
    console.log('ok', rel);
  }

  const sorted = Object.fromEntries(Object.keys(next).sort().map(k => [k, next[k]]));
  if (UPDATE || !fs.existsSync(LOCK)) fs.writeFileSync(LOCK, JSON.stringify(sorted, null, 2) + '\n');
  else {
    const missing = Object.keys(lock).filter(k => !next[k]);
    if (missing.length) throw new Error('Filer i vendor-lock.json som ikke ble laget: ' + missing.join(', '));
  }
  console.log('Ferdig:', Object.keys(next).length, 'filer i vendor/');
}

main().catch(e => { console.error('Feil:', e.message); process.exit(1); });
