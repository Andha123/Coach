/* Import fra Strong og Hevy. Kolonner, datoformat og varighet er som i ekte eksporter (kilder i docs/GITHUB-FUNN.md); innholdet er oppdiktet. */
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs'), path = require('path');
const I = require('../src/import-csv.js');
const w = {};
for (const f of ['exercises-db.js', 'exercises-art.js', 'exercises.js']) new Function('window', fs.readFileSync(path.join(__dirname, '..', 'src', f), 'utf8'))(w);
const bank = w.COACH_EXERCISES.list, idag = '2026-12-01';
const tolk = (t, o) => I.tolk(t, Object.assign({ bank, idag }, o));

const HEVY = '"title","start_time","end_time","description","exercise_title","superset_id","exercise_notes","set_index","set_type","weight_kg","reps","distance_km","duration_seconds","rpe"\n';
const hevy = [
  '"Push","21 May 2026, 20:44","21 May 2026, 22:03","","Bench Press (Barbell)",,"",0,"warmup",40,8,,,',
  '"Push","21 May 2026, 20:44","21 May 2026, 22:03","","Bench Press (Barbell)",,"",1,"normal",82.5,5,,,8.5',
  '"Push","21 May 2026, 20:44","21 May 2026, 22:03","","Bench Press (Barbell)",,"",2,"dropset",60,9,,,',
  '"Push","21 May 2026, 20:44","21 May 2026, 22:03","","Kosmisk trekk, ""tung""",,"",0,"normal",,12,,,',
  '"Push","21 May 2026, 20:44","21 May 2026, 22:03","","Plank",,"",0,"normal",,,,60,'
].join('\n');
const STRONG = 'Date,Workout Name,Duration,Exercise Name,Set Order,Weight,Reps,Distance,Seconds,Notes,Workout Notes,RPE\n';
const strong = '2026-04-30 18:51:52,"Evening Workout",2h 38m,"Squat (Barbell)",1,100.0,5,0,0,"","",\n2026-04-30 18:51:52,"Evening Workout",2h 38m,"Push Up",1,0,15,0,0,,,\n';
const SEMI = '"Workout #";"Date";"Workout Name";"Duration (sec)";"Exercise Name";"Set Order";"Weight (kg)";"Reps";"RPE";"Distance (meters)";"Seconds";"Notes";"Workout Notes"\r\n';

test('import: Hevy-fil med oppvarming, dropsett, anførselstegn, planke og ukjent øvelse', () => {
  const r = tolk('\uFEFF' + HEVY + hevy);
  assert.equal(r.kilde, 'Hevy'); assert.equal(r.okter.length, 1); assert.equal(r.oppvarming, 1); assert.deepEqual(r.hoppet, []);
  const o = r.okter[0];
  assert.deepEqual([o.dato, o.kl, o.min, o.type], ['2026-05-21', '20:44', 79, 'styrke']);
  assert.deepEqual(o.ovelser.map(e => e.navn), ['Bench press', 'Kosmisk trekk, "tung"', 'Plank']);
  assert.deepEqual(o.ovelser[0].sett, [{ reps: 5, weightKg: 82.5, rir: null, rpe: 8.5 }, { reps: 9, weightKg: 60, rir: null, rpe: null }]);
  assert.equal(o.ovelser[1].sett[0].weightKg, null);
  assert.equal(o.ovelser[2].sett[0].reps, 60); // sekunder, som ellers i Coach
  assert.equal(o.notat, 'Oppvarming, Bench press: 40 × 8');
  assert.equal(r.navn.find(n => /Kosmisk/.test(n.fra)).kjent, false);
});

test('import: Hevy i pund og med amerikansk 12-timers klokke', () => {
  const r = tolk(HEVY.replace('weight_kg', 'weight_lbs') + '"A","Oct 7, 2026, 8:30 AM","Oct 7, 2026, 12:05 PM","","Squat (Barbell)",,"",0,"normal",225,5,,,\n"B","Oct 8, 2026, 12:10 AM","Oct 8, 2026, 1:00 AM","","Squat (Barbell)",,"",0,"normal",135,5,,,');
  assert.deepEqual(r.okter.map(o => [o.dato, o.kl, o.min, o.ovelser[0].sett[0].weightKg]), [['2026-10-07', '08:30', 215, 102.06], ['2026-10-08', '00:10', 50, 61.23]]);
});

test('import: Strong med komma: enheten er ukjent og velges, 0 kg er kroppsvekt', () => {
  const kg = tolk(STRONG + strong), lb = tolk(STRONG + strong, { enhet: 'lbs' });
  assert.equal(kg.enhetUkjent, true);
  assert.deepEqual(kg.okter[0].ovelser.map(e => [e.navn, e.sett[0].weightKg]), [['Back squat', 100], ['Push-up', null]]);
  assert.equal(kg.okter[0].min, 158);
  assert.equal(lb.okter[0].ovelser[0].sett[0].weightKg, 45.36);
  assert.equal(kg.okter[0].id, lb.okter[0].id);
});

test('import: Strong med semikolon, desimalkomma, linjeskift i notat og kondisjon i meter', () => {
  const r = tolk(SEMI + '"1";"2026-04-29 12:00:00";"Bryst";"600";"Bench Press (Dumbbell)";"1";"32,5";"10";"";"";"";"Rolig\nned";""\r\n"2";"2026-04-30 12:00:00";"Tur";"1800";"Running";"1";"";"";"";"5000";"1500";"";""\r\n"3";"tull";"X";"1";"Squat";"1";"1";"1";"";"";"";"";""\r\n');
  assert.equal(r.enhetUkjent, false);
  assert.deepEqual(r.okter[0].ovelser[0], { navn: 'Dumbbell bench press', sett: [{ reps: 10, weightKg: 32.5, rir: null, rpe: null }] });
  assert.equal(r.okter[0].min, 10); assert.equal(r.okter[0].notat, 'Dumbbell bench press: Rolig\nned');
  assert.deepEqual([r.okter[1].type, r.okter[1].kondisjon], ['kondisjon', { hva: 'Running', min: 25, km: 5 }]);
  assert.deepEqual(r.hoppet, [{ linje: 5, hvorfor: 'ukjent dato «tull»' }]);
  assert.equal(tolk('Weight (lbs);Date;Workout Name;Exercise Name;Set Order;Reps\n100;2026-04-01 10:00;A;X;1;5').okter[0].ovelser[0].sett[0].weightKg, 45.36);
});

test('import: datoer, tall og varighet', () => {
  for (const [s, d, k] of [['2026-05-11 18:30', '2026-05-11', '18:30'], ['2026-05-11T18:30:10Z', '2026-05-11', '18:30'], ['22 Dec 2025, 08:00', '2025-12-22', '08:00'], ['3. mai 2026, 07:05', '2026-05-03', '07:05'], ['13.12.2025 09:15', '2025-12-13', '09:15'], ['Oct 7, 2026, 12:05 PM', '2026-10-07', '12:05']])
    assert.deepEqual([I.tid(s).dato, I.tid(s).kl], [d, k], s);
  for (const s of ['', 'tull', '03/04/2026 10:00', '2026-02-30 10:00', '31 Foo 2026, 10:00']) assert.equal(I.tid(s), null, s);
  assert.deepEqual(['82,5', '82.5', '', '0'].map(I.tall), [82.5, 82.5, null, 0]); assert.ok(Number.isNaN(I.tall('1,234.5')));
  assert.deepEqual(['2h 38m', '2h', '45m', '01:02:00', '600', '', 'x'].map(I.varighet), [158, 120, 45, 62, 10, null, null]);
});

test('import: gale filer og rader gir tydelig beskjed, ikke gale tall', () => {
  assert.throws(() => tolk(''), /tom/); assert.throws(() => tolk('a,b\n1,2'), /ikke ut som/);
  assert.throws(() => tolk('exercise_title,start_time\nx,y'), /mangler kolonner/);
  const r = tolk(STRONG + '2026-04-30 18:00:00,A,1h,Squat (Barbell),1,9999,5,0,0,,,\n2026-04-30 18:00:00,A,1h,Squat (Barbell),2,abc,5,0,0,,,\n2027-04-30 18:00:00,A,1h,Squat (Barbell),3,100,5,0,0,,,\n2026-04-30 18:00:00,A,1h,Squat (Barbell),Rest Timer,,,,90,,,');
  assert.deepEqual(r.hoppet.map(x => x.linje), [2, 3, 4]); assert.equal(r.sett, 0);
});

test('import: navnene det byttes til, finnes i banken, og assisterte øvelser blandes ikke med de vanlige', () => {
  const n = tolk(HEVY + ['Deadlift (Barbell)', 'Pull Up', 'Pull Up (Assisted)', 'Lateral Raise (Machine)', 'Squat (Smith Machine)', 'Triceps Rope Pushdown', 'Face Pull', 'Lunge (Band)'].map((x, i) => `"A","21 May 2026, 20:44","","","${x}",,"",${i},"normal",10,8,,,`).join('\n')).navn.map(x => x.til);
  assert.deepEqual(n, ['Deadlift', 'Pull-up', 'Pull Up (Assisted)', 'Machine lateral raise', 'Smith machine squat', 'Rope pushdown', 'Face pull', 'Lunge (Band)']);
  const navn = new Set(bank.map(x => x.name)), kilde = fs.readFileSync(path.join(__dirname, '..', 'src', 'import-csv.js'), 'utf8');
  const tabell = new Function('return ' + /var KJENT = (\{[\s\S]*?\n  \})/.exec(kilde)[1])();
  Object.values(tabell).forEach(x => assert.ok(navn.has(x), x));
});

function lager(docs) {
  const m = new Map((docs || []).map(d => ['workouts/' + d.id, d]));
  return { m, alle: () => [...m.values()], ctx: { now: () => new Date('2026-12-01T10:00:00Z'), repo: { get: async p => m.get(p) || null, set: async (p, d) => { m.set(p, JSON.parse(JSON.stringify(d))); }, del: async p => { m.delete(p); } } } };
}
test('import: lagre, hent samme fil igjen, fyll klokkeøkt, angre', async () => {
  const skall = { id: 'w-garmin-1', date: '2026-04-30', type: 'styrke', source: 'garmin', title: 'Styrketrening', planned: false, exercises: [], durationMin: 70, avgHr: 118, notes: '', createdAt: '2026-04-30T20:00:00Z' };
  const L = lager([skall]), okter = tolk(STRONG + strong).okter.concat(tolk(HEVY + hevy).okter);
  const p = I.planlegg(okter, L.alle()); assert.equal(p.ny.length, 2); assert.equal(p.ny[0].fyll.id, 'w-garmin-1');
  const r = await I.lagre(L.ctx, p.ny, 'Strong'); assert.equal(r.n, 2); assert.equal(r.feil, null);
  const g = L.m.get('workouts/w-garmin-1'); assert.deepEqual([g.title, g.avgHr, g.durationMin, g.exercises.length], ['Evening Workout', 118, 70, 2]);
  const igjen = I.planlegg(okter, L.alle()); assert.deepEqual([igjen.ny.length, igjen.dubletter.length], [0, 2]);
  await I.angre(L.ctx, I.sisteImport(L.alle())); assert.deepEqual(L.alle(), [skall]);
});
test('import: økt lagt inn for hånd er dublett, endret økt beholdes ved angring, og feil stopper uten å miste oversikten', async () => {
  const okter = tolk(STRONG + strong).okter;
  const hand = { id: 'w1', date: '2026-04-30', type: 'styrke', title: 'Bein', exercises: [{ name: 'Back squat', sets: [{ reps: 5, weightKg: 100 }] }, { name: 'Push-up', sets: [{ reps: 15, weightKg: null }] }] };
  assert.equal(I.planlegg(okter, [hand]).ny.length, 0);
  const L = lager([]); await I.lagre(L.ctx, I.planlegg(okter, []).ny, 'Strong');
  const d = L.alle()[0]; d.updatedAt = '2026-12-01T11:00:00Z';
  const s = I.sisteImport(L.alle()); assert.deepEqual([s.urort.length, s.endret], [0, 1]);
  const F = lager([]); F.ctx.repo.set = async () => { throw new Error('full'); };
  const r = await I.lagre(F.ctx, I.planlegg(okter, []).ny, 'Strong'); assert.equal(r.n, 0); assert.equal(r.feil.message, 'full');
});
