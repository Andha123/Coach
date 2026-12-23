/* Synk mot databasen (src/standalone.js) med en falsk Supabase: forsinkelse, omkastet rekkefølge, sanntidsekko og nettbrudd.
 * Uten nett og uten nettleser. Klokka går 20 ganger fortere, så testene tar et par sekunder.
 * Kjøres sammen med tests/test.js. STANDALONE=<fil> og CORE=<fil> prøver en annen utgave av koden. */
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs'), path = require('path'), vm = require('vm');
const FAST = 20, T0 = Date.now();
const SRC = fs.readFileSync(process.env.STANDALONE || path.join(__dirname, '../src/standalone.js'), 'utf8');
globalThis.Engine = globalThis.Engine || require('../src/engine.js');
const Core = require(process.env.CORE ? path.resolve(process.env.CORE) : '../src/core.js');
const wait = (ms) => new Promise((r) => setTimeout(r, ms / FAST));
const copy = (o) => (o === undefined ? undefined : JSON.parse(JSON.stringify(o)));
/* jsonb gir feltene tilbake i en annen rekkefølge enn de ble skrevet */
const jsonb = (o) => (Array.isArray(o) ? o.map(jsonb) : o && typeof o === 'object' ? Object.fromEntries(Object.keys(o).sort((a, b) => a.length - b.length || (a < b ? -1 : 1)).map((k) => [k, jsonb(o[k])])) : o);

function server(seed) {
  const s = { rows: new Map(), subs: new Set(), online: true, lat: () => 100, reads: 0, writes: 0, hook: null, reject: null, skew: 0 };
  s.now = () => new Date(Date.now()).toISOString();
  s.write = (col, id, data, at) => { const row = { col, id, data: jsonb(copy(data)), updated_at: at || s.now() }; s.rows.set(col + '/' + id, row); s.echo('UPDATE', row); };
  s.del = (col, id) => { if (s.rows.delete(col + '/' + id)) s.echo('DELETE', { col, id }); };
  s.echo = (ev, row) => s.mute || s.subs.forEach((f) => setTimeout(() => f({ eventType: ev, new: ev === 'DELETE' ? {} : copy(row), old: ev === 'DELETE' ? { col: row.col, id: row.id } : {} }), 60 / FAST));
  s.get = (k) => copy((s.rows.get(k) || {}).data);
  Object.keys(seed || {}).forEach((k) => s.rows.set(k, { col: k.split('/')[0], id: k.split('/')[1], data: seed[k], updated_at: '2026-01-01T00:00:00Z' }));
  return s;
}
function device(srv, local) {
  const ls = local || new Map(), ev = {}, dev = { ls, offset: 0 };
  class D extends Date { constructor(...a) { super(...(a.length ? a : [D.now()])); } static now() { return T0 + (Date.now() - T0) * FAST + dev.offset; } }
  function run(q) {
    const kind = q.op, n = kind === 'read' ? ++srv.reads : ++srv.writes;
    /* Les databasen midt i forespørselen, svar senere: slik kan et svar være eldre enn en skriving som alt er bekreftet. */
    const [d1, d2] = [].concat(srv.lat(kind, q, n)).concat([0]);
    return new Promise((res) => {
      if (d1 === Infinity) return;
      if (!srv.online) { setTimeout(() => res({ data: null, error: { message: 'TypeError: Failed to fetch', code: '' }, status: 0 }), 1); return; }
      setTimeout(() => {
        let r;
        if (srv.reject && kind !== 'read' && srv.reject(q)) r = { data: null, error: { message: 'avvist', code: '42501' }, status: 403 };
        else if (dev.anon) r = { data: q.single ? null : [], error: null, status: 200 }; // uten innlogging: radreglene gir tomt svar, ikke feil
        else if (kind === 'upsert' && q.ignore && srv.rows.has(q.row.col + '/' + q.row.id)) r = { data: [], error: null, status: 200 };
        else if (kind === 'update') { const x = srv.rows.get(q.f.col + '/' + q.f.id), hit = x && (!q.f.updated_at || Date.parse(x.updated_at) === Date.parse(q.f.updated_at)); if (hit) srv.write(q.f.col, q.f.id, q.row.data, q.row.updated_at); r = { data: hit ? [{ id: q.f.id }] : [], error: null, status: 200 }; }
        else if (kind === 'upsert') { srv.write(q.row.col, q.row.id, q.row.data, q.row.updated_at); r = { data: q.sel ? [{ id: q.row.id }] : null, error: null, status: 201 }; }
        else if (kind === 'delete') { srv.del(q.f.col, q.f.id); r = { data: null, error: null, status: 204 }; }
        else if (q.single) { const x = srv.rows.get(q.f.col + '/' + q.f.id); r = { data: x ? copy({ data: x.data, updated_at: x.updated_at }) : null, error: null, status: 200 }; }
        else r = { data: [...srv.rows.values()].filter((x) => x.col === q.f.col).map((x) => copy({ id: x.id, data: x.data, updated_at: x.updated_at })), error: null, status: 200 };
        setTimeout(() => res(r), d2 / FAST);
      }, d1 / FAST);
    });
  }
  function from() {
    const q = { op: 'read', f: {} };
    const b = { select: () => { q.sel = true; return b; }, eq: (k, v) => { q.f[k] = v; return b; }, order: () => b, range: () => b, maybeSingle: () => { q.single = true; return b; },
      upsert: (row, o) => { q.op = 'upsert'; q.row = copy(row); q.ignore = !!(o && o.ignoreDuplicates); return b; }, update: (row) => { q.op = 'update'; q.row = copy(row); return b; }, delete: () => { q.op = 'delete'; return b; }, then: (a, c) => run(q).then(a, c) };
    return b;
  }
  const on = (n, f) => (ev[n] = ev[n] || []).push(f);
  let auth = null;
  const session = { user: { id: 'u1', email: 'test@example.com' } };
  const sb = { from, auth: { onAuthStateChange: (f) => { auth = f; }, getSession: async () => ({ data: { session: dev.anon ? null : session } }), signOut: async () => ({}) },
    channel: () => { let h; const c = { on: (a, b2, f) => { h = f; return c; }, subscribe: (f) => { srv.subs.add(h); if (f) f('SUBSCRIBED'); return c; } }; return c; } };
  const document = { visibilityState: 'visible', addEventListener: on, getElementById: () => null };
  dev.reloads = 0;
  const window = { supabase: { createClient: () => sb }, addEventListener: on, localStorage: null };
  const localStorage = new Proxy({ getItem: (k) => (ls.has(k) ? ls.get(k) : null), setItem: (k, v) => { if (dev.full) throw new Error('QuotaExceededError'); ls.set(k, String(v)); }, removeItem: (k) => { ls.delete(k); } }, { ownKeys: () => [...ls.keys()], getOwnPropertyDescriptor: () => ({ enumerable: true, configurable: true }) });
  window.localStorage = localStorage;
  const timers = new Set();
  vm.runInNewContext(SRC, { window, document, localStorage, console, Date: D, navigator: {}, location: { reload: () => { dev.reloads++; } }, Promise, setTimeout: (f, ms) => { const t = setTimeout(() => { timers.delete(t); if (!dev.dead) f(); }, (ms || 0) / FAST); timers.add(t); return t; }, clearTimeout });
  dev.show = (v) => { document.visibilityState = v ? 'visible' : 'hidden'; (ev.visibilitychange || []).forEach((f) => f()); };
  dev.fire = (n) => (ev[n] || []).forEach((f) => f());
  dev.auth = (e, s) => auth(e, s === undefined ? session : s);
  dev.kill = () => { dev.dead = true; srv.subs.clear(); timers.forEach(clearTimeout); };
  dev.window = window;
  return window.claude.use('db').then((db) => {
    dev.db = db;
    dev.repo = { get: async (p) => { const s = await db.doc(p).get(); return s.exists ? s.data() : null; }, set: (p, o) => db.doc(p).set(o), list: async (c) => (await db.collection(c).get()).docs.map((d) => d.data()) };
    dev.seen = {}; dev.n = {};
    dev.watch = (c) => { dev.n[c] = 0; db.collection(c).onSnapshot((s) => { dev.n[c]++; dev.seen[c] = s.docs.map((d) => d.data()); }, () => {}); };
    dev.watchDoc = (p) => { dev.n[p] = 0; db.doc(p).onSnapshot((s) => { dev.n[p]++; dev.seen[p] = s.data(); }, () => {}); };
    return dev;
  });
}
const vare = (id) => ({ id, name: id, status: 'bruker', basis: 'g', per100: { kcal: 100, protein: 10, carbs: 5, fat: 2, fiber: 1 } });
function coach(dev, extra) { return Object.assign({ repo: dev.repo, products: new Map(['a', 'b', 'c'].map((x) => [x, vare(x)])), recipes: new Map(), now: () => new Date('2026-11-01T08:00:00+01:00'), logInBackground: true }, extra); }
const mat = (id) => ({ date: '2026-11-01', meal_type: 'lunsj', items: [{ product_id: id, amount: 100, unit: 'g' }] });
const navn = (d) => ((d && d.meals) || []).map((m) => m.name).sort().join();

test('synk: to matvarer lagt til samtidig på samme dag blir begge lagret', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [] } }), d = await device(s); d.watch('days'); await wait(400);
  const c = coach(d);
  await Promise.all([Core.logMeal(c, mat('a')), Core.logMeal(c, mat('b')), Core.logMeal(c, mat('c'))]);
  await wait(1500); d.kill();
  assert.equal(navn(s.get('days/2026-11-01')), 'a,b,c'); assert.equal(navn(d.seen.days[0]), 'a,b,c');
  assert.equal(s.get('changes/2026-11-01').entries.length, 3);
});

test('synk: et gammelt svar fra databasen overskriver ikke en nyere egen endring', async () => {
  const s = server({ 'days/d': { date: 'd', v: 1 } }), d = await device(s); d.watch('days'); await wait(400);
  s.lat = (k, q) => (k === 'read' && !q.single ? [50, 900] : 100); // leser tidlig, svarer sent
  s.rows.set('days/e', { col: 'days', id: 'e', data: { date: 'e' }, updated_at: '2026-01-01T00:00:00Z' });
  const p = d.db.collection('days').get(); await wait(100);
  await d.db.doc('days/d').set({ date: 'd', v: 2 }); await p; await wait(200);
  assert.equal(d.seen.days.find((x) => x.date === 'd').v, 2);
  assert.ok(d.seen.days.find((x) => x.date === 'e')); d.kill();
});

test('synk: raske skrivinger til samme dokument ender med den siste, også når svarene bytter rekkefølge', async () => {
  const s = server(), d = await device(s); d.watch('days'); await wait(300);
  s.lat = (k, q, n) => (k !== 'read' ? (n === 1 ? 900 : 50) : 50);
  await Promise.all([1, 2, 3, 4].map((v) => d.db.doc('days/d').set({ date: 'd', v }))); await wait(1500); d.kill();
  assert.equal(s.get('days/d').v, 4); assert.equal(d.seen.days[0].v, 4); assert.ok(s.writes <= 2, 'bare siste utgave sendes');
});

test('synk: egne ekko henter ingenting og varsler ikke; kladden rører ikke profilen', async () => {
  const s = server({ 'meta/profile': { age: 30 } }), d = await device(s); d.watchDoc('meta/profile'); d.watch('days'); await wait(400);
  const r0 = s.reads, n0 = d.n['meta/profile'];
  for (let i = 0; i < 5; i++) { await d.db.doc('meta/draft').set({ draft: { b: i, aaa: 1 }, savedAt: String(i) }); await wait(700); }
  assert.equal(d.n['meta/profile'], n0); assert.equal(s.reads, r0);
  await d.db.doc('days/d').set({ date: 'd', meals: [] }); await wait(900); d.kill();
  assert.equal(d.n.days, 2); assert.equal(s.reads, r0);
});

test('synk: endring fra en annen enhet kommer inn, og sletting', async () => {
  const s = server({ 'weights/x': { date: 'x', kg: 80 } }), d = await device(s); d.watch('weights'); await wait(400);
  s.write('weights', 'y', { date: 'y', kg: 81 }); await wait(900); assert.equal(d.seen.weights.length, 2);
  s.del('weights', 'x'); await wait(900); d.kill(); assert.equal(d.seen.weights.map((w) => w.date).join(), 'y');
});

test('synk: uten nett tas endringen vare på, og sendes når nettet er tilbake', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [] } }), d = await device(s); d.watch('days'); await wait(400);
  s.online = false;
  await Core.logMeal(coach(d), mat('a'));
  assert.equal(navn(d.seen.days[0]), 'a'); assert.equal(navn(s.get('days/2026-11-01')), '');
  s.online = true; d.fire('online'); await wait(1200); d.kill();
  assert.equal(navn(s.get('days/2026-11-01')), 'a'); assert.equal(d.ls.has('coach.outbox'), false);
});

test('synk: appen lukkes uten nett, og endringen slås sammen med det en annen enhet har lagret', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [{ id: 'm0', name: 'gammel', items: [] }] } });
  let d = await device(s); d.watch('days'); await wait(1500);
  s.online = false; const c = coach(d); await Core.logMeal(c, mat('a')); await Core.deleteMeal(c, { date: '2026-11-01', meal_id: 'm0' }); d.kill();
  s.online = true; const day = s.get('days/2026-11-01'); day.meals.push({ id: 'm9', name: 'fra pc', items: [] }); s.write('days', '2026-11-01', day);
  d = await device(s, d.ls); d.watch('days'); await wait(1500); d.kill();
  assert.equal(navn(s.get('days/2026-11-01')), 'a,fra pc'); assert.equal(navn(d.seen.days[0]), 'a,fra pc');
});

test('synk: en dag som aldri ble hentet, blir ikke overskrevet av en tom', async () => {
  const s = server({ 'days/d': { date: 'd', meals: [{ id: 'm1', name: 'x' }] } }); s.online = false;
  const d = await device(s); d.watch('days'); await wait(200);
  await d.db.doc('days/d').set({ date: 'd', meals: [], complete: true }); s.online = true; d.fire('online'); await wait(1500); d.kill();
  assert.equal(navn(s.get('days/d')), 'x'); assert.equal(s.get('days/d').complete, true); assert.equal(navn(d.seen.days[0]), 'x');
});

test('synk: nettet henger (ingen svar): lagringen går videre på telefonen, og alt er med når nettet svarer igjen', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [] } }), d = await device(s); d.watch('days'); await wait(400);
  s.lat = () => Infinity; const c = coach(d), t = Date.now();
  await Core.logMeal(c, mat('a')); await Core.logMeal(c, mat('b'));
  assert.ok((Date.now() - t) * FAST < 12000); assert.equal(navn(d.seen.days[0]), 'a,b');
  s.lat = () => 100; await wait(45000); d.kill();
  assert.equal(navn(s.get('days/2026-11-01')), 'a,b');
});

test('synk: avvist lagring gir feil og viser det som faktisk er lagret', async () => {
  const s = server({ 'days/d': { date: 'd', v: 1 } }), d = await device(s); d.watch('days'); await wait(400);
  s.reject = () => true;
  await assert.rejects(d.db.doc('days/d').set({ date: 'd', v: 2 }), (e) => e.code === 'not_granted'); await wait(400); d.kill();
  assert.equal(d.seen.days[0].v, 1); assert.equal(d.ls.has('coach.outbox'), false);
});

test('synk: rask tur ut av appen henter ingenting; en lang henter uten å varsle om uendrede data', async () => {
  const s = server({ 'days/d': { date: 'd', v: 1 } }), d = await device(s); d.watch('days'); await wait(400);
  const r0 = s.reads, n0 = d.n.days;
  d.show(false); await wait(1000); d.show(true); await wait(900); assert.equal(s.reads, r0);
  d.show(false); d.offset += 60000; d.show(true); await wait(900); d.kill();
  assert.equal(s.reads, r0 + 1); assert.equal(d.n.days, n0);
});

test('synk: ny token eller ny innlogging med samme bruker laster ikke siden på nytt', async () => {
  const s = server(), d = await device(s);
  d.auth('TOKEN_REFRESHED'); d.auth('SIGNED_IN'); assert.equal(d.reloads, 0); d.kill();
});

test('synk: en annen bruker på samme telefon får ikke endringer som venter fra den forrige', async () => {
  const s = server(), ls = new Map([['coach.owner', 'u0'], ['coach.outbox', JSON.stringify({ uid: 'u0', items: { 'days/d': { col: 'days', id: 'd', data: { date: 'd' }, st: [] } } })]]);
  const d = await device(s, ls); await wait(500); d.kill();
  assert.equal(s.writes, 0); assert.equal(ls.has('coach.outbox'), false);
});

/* Sanntidsmeldinger kan utebli (dødt nett i lomma, sperret på jobbnett) eller komme for sent. Da må databasen selv si fra. */
test('synk: to enheter logger på samme dag uten sanntid: begge måltidene blir med', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [{ id: 'm0', name: 'gammel', items: [] }] } }); s.mute = true;
  const a = await device(s), b = await device(s); a.watch('days'); b.watch('days'); await wait(500);
  await Core.logMeal(coach(a), mat('a')); await wait(400); await Core.logMeal(coach(b), mat('b')); await wait(800);
  await Core.deleteMeal(coach(b), { date: '2026-11-01', meal_id: 'm0' }); await wait(800);
  await Core.logMeal(coach(a), mat('c')); await wait(1200); a.kill(); b.kill();
  assert.equal(navn(s.get('days/2026-11-01')), 'a,b,c'); assert.equal(navn(a.seen.days[0]), 'a,b,c');
});

test('synk: to enheter lager en ny dag i samme øyeblikk: begge måltidene blir med', async () => {
  const s = server(), a = await device(s), b = await device(s); a.watch('days'); b.watch('days'); await wait(500);
  await Promise.all([Core.logMeal(coach(a), mat('a')), Core.logMeal(coach(b), mat('b'))]); await wait(1500); a.kill(); b.kill();
  assert.equal(navn(s.get('days/2026-11-01')), 'a,b');
});

test('synk: innlogging gått ut på tid: et tomt svar tolkes ikke som at alt er slettet', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [{ id: 'm0', name: 'x', items: [] }] } }), d = await device(s); d.watch('days'); await wait(500);
  d.anon = true; d.show(false); d.offset += 60000; d.show(true); await wait(1500);
  assert.equal(d.seen.days.length, 1); d.anon = false; d.kill();
});

test('synk: telefonen er full og uten nett: lagringen feiler tydelig, og med nett går den fint', async () => {
  const s = server({ 'days/d': { date: 'd', v: 1 } }), d = await device(s); d.watch('days'); await wait(400);
  d.full = true; s.online = false;
  await assert.rejects(d.db.doc('days/d').set({ date: 'd', v: 2 }), /ikke plass/); assert.equal(d.seen.days[0].v, 1);
  s.online = true; await d.db.doc('days/d').set({ date: 'd', v: 3 }); await wait(400); d.kill(); assert.equal(s.get('days/d').v, 3);
});

test('synk: slettinger hos andre brukere fører ikke til nye hentinger', async () => {
  const s = server({ 'days/2026-11-01': { date: '2026-11-01', meals: [] } }), d = await device(s); d.watch('days'); await wait(500);
  const r0 = s.reads; s.subs.forEach((f) => f({ eventType: 'DELETE', new: {}, old: { user_id: 'en-annen', col: 'days', id: '2026-11-01' } })); await wait(1000); d.kill();
  assert.equal(s.reads, r0);
});

test('synk: når kontoen er slettet, skrives ingenting tilbake', async () => {
  const s = server(), d = await device(s); await wait(300); const n = s.writes;
  d.window.coachGone(); await d.db.doc('meta/draft').set({ draft: {} }); await wait(800); d.kill();
  assert.equal(s.writes, n); assert.equal(d.ls.has('coach.outbox'), false);
});

test('ukenummer og dager over årsskiftet og sommertid, i flere tidssoner', () => {
  const { execFileSync } = require('child_process');
  const kode = "globalThis.Engine=require('./src/engine.js');const C=require('./src/core.js');console.log(['2026-12-27','2026-12-28','2026-12-31','2027-01-01','2027-01-03','2027-01-04','2027-03-28','2028-01-02'].map(C.isoWeek).join())";
  ['Europe/Oslo', 'UTC', 'America/Los_Angeles', 'Pacific/Auckland'].forEach((TZ) => assert.equal(execFileSync(process.execPath, ['-e', kode], { cwd: path.join(__dirname, '..'), env: { ...process.env, TZ } }).toString().trim(),
    '2026-U52,2026-U53,2026-U53,2026-U53,2026-U53,2027-U01,2027-U12,2027-U52'));
});
