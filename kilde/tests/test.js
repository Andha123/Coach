/* Automatiserte tester for ernæringsmotoren og domenelogikken. Kjør: node --test tests/ */
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('path');
const E = require('../src/engine.js');
globalThis.Engine = E;
const C = require('../src/core.js');
const seed = require('./testdata.js'); // syntetiske data, se testdata.js

const close = (a, b, eps = 0.01) => assert.ok(Math.abs(a - b) < eps, `${a} ≈ ${b}`);

function memRepo() {
  const store = new Map();
  return {
    store,
    async get(p) { return store.has(p) ? JSON.parse(JSON.stringify(store.get(p))) : null; },
    async set(p, o) { store.set(p, JSON.parse(JSON.stringify(o))); },
    async list(col) { return [...store.entries()].filter(([k]) => k.startsWith(col + '/') && k.split('/').length === 2).map(([, v]) => JSON.parse(JSON.stringify(v))); }
  };
}
function makeCtx(now = '2026-11-01T08:00:00+01:00') {
  const repo = memRepo();
  const products = new Map(seed.products.map(p => [p.id, Object.assign({ version: 1 }, p)]));
  const recipes = new Map(seed.recipes.map(r => [r.id, r]));
  products.forEach((p, id) => repo.store.set('products/' + id, p));
  recipes.forEach((r, id) => repo.store.set('recipes/' + id, r));
  repo.store.set('meta/profile', seed.profile);
  let t = Date.parse(now);
  return { repo, products, recipes, now: () => new Date(t), advance: (ms) => { t += ms; } };
}

/* ---------- Motor ---------- */
test('gram regnes riktig fra per-100-g-data', () => {
  const p = { name: 'X', basis: 'g', per100: { kcal: 413, protein: 65, carbs: 14, fat: 11, fiber: 1.1 } };
  const c = E.calcItem(p, 30, 'g');
  close(c.values.kcal, 123.9); close(c.values.protein, 19.5); close(c.values.carbs, 4.2); close(c.values.fat, 3.3); close(c.values.fiber, 0.33);
});

test('kg og porsjon konverteres', () => {
  const p = { name: 'X', basis: 'g', servingSize: 30, per100: { kcal: 100, protein: 10, carbs: 0, fat: 0 } };
  close(E.calcItem(p, 0.5, 'kg').values.kcal, 500);
  close(E.calcItem(p, 2, 'porsjon').values.kcal, 60);
});

test('ml krever tetthet når basis er gram', () => {
  const p = { name: 'Olje', basis: 'g', per100: { kcal: 900, protein: 0, carbs: 0, fat: 100 } };
  assert.throws(() => E.calcItem(p, 10, 'ml'), /tetthet/);
  p.density = 0.92;
  close(E.calcItem(p, 10, 'ml').values.kcal, 82.8);
});

test('per 100 ml-produkter regnes i ml', () => {
  const p = { name: 'Melk', basis: 'ml', per100: { kcal: 40, protein: 3.5, carbs: 4.5, fat: 0.5 } };
  close(E.calcItem(p, 2.5, 'dl').values.kcal, 100);
});

test('manglende verdier behandles ikke som null', () => {
  const s = E.sum([{ kcal: 100, fiber: 2 }, { kcal: 50, fiber: null }]);
  assert.equal(s.values.kcal, 150);
  assert.equal(s.values.fiber, 2);
  assert.equal(s.missing.fiber, 1);
  assert.equal(s.missing.kcal, 0);
  const c = E.calcItem({ name: 'Ost', per100: { kcal: 398, protein: 32, carbs: 0, fat: 30, fiber: null } }, 60, 'g');
  assert.equal(c.values.fiber, null);
});

test('egg med skall bruker spiselig andel', () => {
  const egg = seed.products.find(p => p.id === 'egg-ra');
  const c = E.calcItem(egg, 235, 'g_med_skall');
  close(c.qty, 206.8);
  close(c.values.kcal, 308.13, 0.05);
  close(c.values.protein, 26.88, 0.05);
});

test('rå og kokt ris gir ulike tall for samme vekt', () => {
  const dry = seed.products.find(p => p.id === 'jasminris-torr');
  const cooked = seed.products.find(p => p.id === 'jasminris-kokt');
  const a = E.calcItem(dry, 62.5, 'g').values.kcal, b = E.calcItem(cooked, 62.5, 'g').values.kcal;
  close(a, 221.875); close(b, 71.875);
  assert.notEqual(Math.round(a), Math.round(b));
});

test('energi og makroer blandes ikke', () => {
  const c = E.calcItem({ name: 'X', per100: { kcal: 200, protein: 10, carbs: 20, fat: 5 } }, 50, 'g');
  assert.equal(c.values.kcal, 100); assert.equal(c.values.protein, 5); assert.equal(c.values.carbs, 10); assert.equal(c.values.fat, 2.5);
});

test('validering avviser umulige etikettverdier', () => {
  assert.equal(E.validateProduct({ name: 'Feil', per100: { kcal: 950, protein: 10, carbs: 10, fat: 10 } }).ok, false);
  assert.equal(E.validateProduct({ name: 'Feil', per100: { kcal: 300, protein: 60, carbs: 50, fat: 10 } }).ok, false);
  assert.equal(E.validateProduct({ name: 'Feil', per100: { kcal: 300, protein: 10, carbs: 5, sugars: 9, fat: 10 } }).ok, false);
  assert.equal(E.validateProduct({ name: 'Mangler', per100: { kcal: 300 } }).ok, false);
  const ok = E.validateProduct(seed.products.find(p => p.id === 'testmerke-karamellsaus'));
  assert.equal(ok.ok, true);
  assert.equal(ok.warnings.length, 0, 'polyoler skal regnes med 2,4 kcal/g: ' + ok.warnings.join());
});

test('alle startprodukter er gyldige', () => {
  for (const p of seed.products) {
    const v = E.validateProduct(p);
    assert.equal(v.ok, true, p.id + ': ' + v.errors.join(' '));
  }
});

test('per porsjon omregnes til per 100', () => {
  const per = E.perServingTo100({ kcal: 114, protein: 21.4 }, 30);
  close(per.kcal, 380); close(per.protein, 71.333);
});

test('Mifflin-St Jeor stemmer med ekstern kalkulator (1 811 kcal)', () => {
  close(E.mifflin('mann', 76, 185, 22), 1811.25);
});

/* ---------- Oppskrifter ---------- */
test('yoghurtbowl standard summeres riktig', () => {
  const ctx = makeCtx();
  const r = ctx.recipes.get('yoghurtbowl');
  const calc = E.calcRecipe(r.versions[0], id => ctx.products.get(id));
  close(calc.total.kcal, 508.0, 0.1);
  close(calc.total.protein, 57.72, 0.05);
  close(calc.total.carbs, 45.66, 0.05);
  close(calc.total.fat, 10.66, 0.05);
});

test('kyllingpasta fordeles på 5 porsjoner', () => {
  const ctx = makeCtx();
  const r = ctx.recipes.get('kyllingpasta');
  const calc = E.calcRecipe(r.versions[0], id => ctx.products.get(id));
  close(calc.total.kcal, 3113.7, 0.1);
  close(calc.perPortion.kcal, 622.74, 0.05);
  close(calc.perPortion.protein, 64.6, 0.05);
});

test('ukjent ingrediens i endring gir feil', () => {
  assert.throws(() => E.applyMods([{ key: 'a', productId: 'x', amount: 1 }], { set: { b: 2 } }), /Fant ikke/);
});

/* ---------- Test 1: Yoghurtbowl med endringer ---------- */
test('Test 1: vanlig bowl, 40 g havregryn og ingen bær – registreres én gang', async () => {
  const ctx = makeCtx();
  const res = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'frokost', recipe: { id: 'yoghurtbowl', mods: { set: { havregryn: 40 }, remove: ['baer'] } } });
  const items = res.meal.items;
  assert.equal(items.length, 4);
  assert.ok(!items.some(i => i.productId === 'baermiks-fryst'));
  assert.equal(items.find(i => i.recipeKey === 'havregryn').amount, 40);
  assert.equal(items.find(i => i.recipeKey === 'yoghurt').amount, 300);
  assert.equal(items.find(i => i.recipeKey === 'proteinpulver').amount, 30);
  const t = C.mealTotals(res.meal).values;
  close(t.kcal, 508.0 - 47 + 36.9, 0.1);
  // oppskriften er uendret
  assert.equal(ctx.recipes.get('yoghurtbowl').versions[0].items.find(i => i.key === 'havregryn').amount, 30);
  // ny melding med samme innhold blir ikke registrert på nytt
  await assert.rejects(C.logMeal(ctx, { date: '2026-11-01', meal_type: 'frokost', recipe: { id: 'yoghurtbowl', mods: { set: { havregryn: 40 }, remove: ['baer'] } } }), /identisk/);
  const day = await C.getDay(ctx, '2026-11-01');
  assert.equal(day.meals.length, 1);
});

test('variant og overstyring kan kombineres (variant uten bær + 50 g bær)', async () => {
  const ctx = makeCtx();
  const r = C.recipeItems(ctx, { id: 'yoghurtbowl', variant: '47 g protein, 41 g havre, uten bær', mods: { set: { baer: 50 } } });
  assert.equal(r.rows.find(x => x.recipeKey === 'baer').amount, 50);
  assert.equal(r.rows.find(x => x.recipeKey === 'proteinpulver').amount, 47);
});

test('oppskrift kan finnes via alias', () => {
  const ctx = makeCtx();
  assert.equal(C.findRecipe(ctx, 'vanlig bowl').id, 'yoghurtbowl');
});

/* ---------- Test 2: Mealprep ---------- */
test('Test 2: kyllingpasta til lunsj bruker lagret oppskrift, én porsjon, ingen ny oppskrift', async () => {
  const ctx = makeCtx();
  const before = ctx.recipes.size;
  const res = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'lunsj', recipe: { id: 'kyllingpasta' } });
  close(C.mealTotals(res.meal).values.kcal, 622.74, 0.05);
  close(res.meal.items.find(i => i.recipeKey === 'kylling').amount, 212);
  assert.equal(ctx.recipes.size, before);
  const s = await C.daySummary(ctx, '2026-11-01');
  assert.equal(s.totals.kcal, 623);
  assert.equal(s.remaining.kcal, 2100 - 623);
});

test('mealprep etter gram krever ferdigvekt', async () => {
  const ctx = makeCtx();
  await assert.rejects(C.logMeal(ctx, { date: '2026-11-01', meal_type: 'middag', recipe: { id: 'kyllingpasta', portion_grams: 400 } }), /Ferdigvekt/);
});

test('ny oppskriftsversjon endrer ikke historiske måltider', async () => {
  const ctx = makeCtx();
  await C.logMeal(ctx, { date: '2026-10-30', meal_type: 'lunsj', recipe: { id: 'kyllingpasta' } });
  const r = ctx.recipes.get('kyllingpasta');
  const items = r.versions[0].items.map(i => ({ product_id: i.productId, amount: i.key === 'pasta' ? 500 : i.amount, unit: i.unit, key: i.key }));
  const res = await C.saveRecipe(ctx, { id: 'kyllingpasta', items, portions: 5 });
  assert.equal(res.recipe.currentVersion, 2);
  assert.equal(res.recipe.versions.length, 2);
  const old = await C.getDay(ctx, '2026-10-30');
  close(C.mealTotals(old.meals[0]).values.kcal, 622.74, 0.05);
  ctx.advance(60 * 60 * 1000);
  const neu = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'lunsj', recipe: { id: 'kyllingpasta' } });
  close(C.mealTotals(neu.meal).values.kcal, 622.74 + 347 / 5, 0.05);
});

/* ---------- Test 5: endringer uten dobbeltregistrering ---------- */
test('endring av mengde oppdaterer eksisterende måltid', async () => {
  const ctx = makeCtx();
  const res = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'middag', items: [{ product_id: 'karbonadedeig-5', amount: 200 }, { product_id: 'jasminris-torr', amount: 62.5 }, { product_id: 'thousand-island-3', amount: 40 }] });
  const rice = res.meal.items.find(i => i.productId === 'jasminris-torr');
  const dressing = res.meal.items.find(i => i.productId === 'thousand-island-3');
  await C.updateMeal(ctx, { date: '2026-11-01', meal_id: res.meal.id, set_amounts: [{ item_id: rice.id, amount: 80 }], remove_item_ids: [dressing.id] });
  const day = await C.getDay(ctx, '2026-11-01');
  assert.equal(day.meals.length, 1);
  assert.equal(day.meals[0].items.length, 2);
  close(C.mealTotals(day.meals[0]).values.kcal, 246 + 284, 0.1);
  assert.equal(day.meals[0].status, 'estimat');
});

test('stekefett telles med', async () => {
  const ctx = makeCtx();
  const res = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'middag', items: [{ product_id: 'smor', amount: 10 }] });
  close(C.mealTotals(res.meal).values.kcal, 74.4);
});

test('ukjent produkt avvises – ingen gjetting', async () => {
  const ctx = makeCtx();
  await assert.rejects(C.logMeal(ctx, { date: '2026-11-01', meal_type: 'kvelds', items: [{ product_id: 'oreo', amount: 11 }] }), /Ukjent produkt/);
  assert.equal((await C.getDay(ctx, '2026-11-01')).meals.length, 0);
});

test('sletting kan angres', async () => {
  const ctx = makeCtx();
  const res = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'frokost', recipe: { id: 'yoghurtbowl' } });
  const del = await C.deleteMeal(ctx, { date: '2026-11-01', meal_id: res.meal.id });
  assert.equal(del.day.meals.length, 0);
  const back = await C.restoreMeal(ctx, '2026-11-01', del.removed);
  assert.equal(back.meals.length, 1);
});

/* ---------- Test 3/4: produkter og varig lagring ---------- */
test('Test 3: nytt etikettprodukt valideres, lagres og kan korrigeres med historikk', async () => {
  const ctx = makeCtx();
  const res = await C.saveProduct(ctx, { name: 'Oreo', brand: 'Oreo', status: 'etikett', per100: { kcal: 480, protein: 5, carbs: 69, sugars: 38, fat: 20, fiber: 2.5, salt: 0.75 }, unitWeights: { stk: 11 } });
  assert.equal(res.created, true);
  await assert.rejects(C.saveProduct(ctx, { name: 'Oreo', brand: 'Oreo', status: 'etikett', per100: { kcal: 480, protein: 5, carbs: 69, fat: 20 } }), /finnes allerede/);
  const up = await C.saveProduct(ctx, { name: 'Oreo', brand: 'Oreo', status: 'etikett', per100: { kcal: 482, protein: 5.1, carbs: 69, fat: 20 } }, { id: res.product.id, reason: 'ny etikett' });
  assert.equal(up.product.version, 2);
  assert.equal(up.product.history.length, 1);
  await assert.rejects(C.saveProduct(ctx, { name: 'Oreo', brand: 'Oreo', status: 'estimat', per100: { kcal: 470, protein: 5, carbs: 70, fat: 19 } }, { id: res.product.id }), /sterkere kilde/);
  const log = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'kvelds', items: [{ product_id: res.product.id, amount: 1, unit: 'stk' }] });
  close(C.mealTotals(log.meal).values.kcal, 53.02, 0.01);
});

test('produkt med ugyldige tall lagres ikke', async () => {
  const ctx = makeCtx();
  await assert.rejects(C.saveProduct(ctx, { name: 'Tull', status: 'etikett', per100: { kcal: 2000, protein: 1, carbs: 1, fat: 1 } }), /Kan ikke lagre/);
  assert.equal(ctx.products.has('tull'), false);
});

test('Test 4: data overlever ny økt (nytt ctx fra samme lager)', async () => {
  const ctx = makeCtx();
  const res = await C.saveProduct(ctx, { name: 'Testyoghurt', brand: 'Test', status: 'etikett', per100: { kcal: 60, protein: 10, carbs: 4, fat: 0.5 } });
  await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'kvelds', items: [{ product_id: res.product.id, amount: 200 }] });
  const products = new Map((await ctx.repo.list('products')).map(p => [p.id, p]));
  const ctx2 = { repo: ctx.repo, products, recipes: new Map((await ctx.repo.list('recipes')).map(r => [r.id, r])), now: ctx.now };
  assert.equal(ctx2.products.get(res.product.id).per100.kcal, 60);
  assert.equal((await C.daySummary(ctx2, '2026-11-01')).totals.kcal, 120);
  assert.ok(ctx2.recipes.get('yoghurtbowl'));
});

test('produktsøk finner riktig proteinpulver via alias', () => {
  const ctx = makeCtx();
  assert.equal(C.findProducts(ctx, 'alfamerke whey')[0].id, 'alfamerke-whey');
  assert.equal(C.findProducts(ctx, 'betamerke')[0].id, 'betamerke-whey');
  const both = C.findProducts(ctx, 'proteinpulver').map(p => p.id);
  assert.ok(both.includes('alfamerke-whey') && both.includes('betamerke-whey'));
});

/* ---------- Test 6: trening ---------- */
test('Test 6: treningshistorikk skiller utført og planlagt', async () => {
  const ctx = makeCtx('2026-11-01T18:00:00+01:00');
  await C.logWorkout(ctx, { date: '2026-10-28', type: 'styrke', title: 'Overkropp', exercises: [{ name: 'Benkpress', sets: [{ reps: 8, weight_kg: 70, rir: 2 }, { reps: 8, weight_kg: 72.5, rir: 1 }] }] });
  await C.logWorkout(ctx, { date: '2026-10-30', type: 'kondisjon', cardio: { duration_min: 30, speed_kmh: 5.5, incline_pct: 8 } });
  await C.logWorkout(ctx, { date: '2026-10-31', type: 'kondisjon', planned: true, cardio: { duration_min: 30 } });
  const h = await C.trainingHistory(ctx, { days: 7 });
  assert.equal(h.sessions.length, 3);
  const wk = Object.values(h.countByWeek).reduce((a, w) => a + w.styrke + w.kondisjon + w.annet, 0);
  assert.equal(wk, 2);
  assert.equal(h.bestSets.Benkpress.weightKg, 72.5);
  await assert.rejects(C.logWorkout(ctx, { type: 'styrke', exercises: [{ name: 'X', sets: [{ reps: 5, weight_kg: 900 }] }] }), /belastning/);
});

test('Garmin-økter registreres bare én gang (external_id)', async () => {
  const ctx = makeCtx();
  const a = { date: '2026-10-31', type: 'kondisjon', title: 'Tredemølle', external_id: 'garmin:123', cardio: { duration_min: 32, avg_hr: 141 } };
  const w1 = await C.logWorkout(ctx, a);
  const w2 = await C.logWorkout(ctx, a);
  assert.equal(w1.id, w2.id);
  assert.equal(w2.duplicate, true);
  assert.equal((await ctx.repo.list('workouts')).length, 1);
  assert.equal(w1.cardio.avgHr, 141);
});

test('daglige Garmin-tall valideres og slås sammen', async () => {
  const ctx = makeCtx();
  await C.saveDailyMetrics(ctx, { date: '2026-11-01', steps: 8432, restingHr: 52 });
  const r = await C.saveDailyMetrics(ctx, { date: '2026-11-01', sleepSeconds: 26000 });
  assert.equal(r.doc.steps, 8432); assert.equal(r.doc.sleepSeconds, 26000);
  await assert.rejects(C.saveDailyMetrics(ctx, { date: '2026-11-01', restingHr: 300 }), /Urimelig/);
});

test('ukesoppsummering og vekt', async () => {
  const ctx = makeCtx('2026-11-01T20:00:00+01:00');
  for (let i = 0; i < 7; i++) {
    const d = C.addDays('2026-11-01', -i);
    await C.logMeal(ctx, { date: d, meal_type: 'lunsj', recipe: { id: 'kyllingpasta' }, force: true });
    await C.logWeight(ctx, { date: d, kg: 76 - i * 0.05 });
  }
  const w = await C.weekSummary(ctx, '2026-11-01');
  assert.equal(w.loggedDays, 7);
  assert.equal(w.avgKcal, 623);
  assert.equal(w.weight.weighIns, 7);
  assert.equal(w.adaptiveTdee, null, 'for lite data for adaptivt estimat');
  await assert.rejects(C.logWeight(ctx, { kg: 7 }), /Ugyldig/);
});

test('adaptivt energiestimat når nok data', () => {
  const days = [], weights = [];
  for (let i = 0; i < 21; i++) {
    const d = C.addDays('2026-10-11', i);
    days.push({ date: d, kcal: 2100, complete: true });
    if (i % 2 === 0) weights.push({ date: d, kg: 77 - i * (0.5 / 7) });
  }
  const r = E.adaptiveTdee(days, weights, { minDays: 14 });
  assert.ok(r);
  close(r.kgPerWeek, -0.5, 0.01);
  close(r.tdee, 2650, 1);
});

test('profilendring validerer kalorimål', async () => {
  const ctx = makeCtx();
  await assert.rejects(C.updateProfile(ctx, { kcalTarget: 800 }), /mellom/);
  const r = await C.updateProfile(ctx, { kcalTarget: 2200 });
  assert.equal(r.profile.kcalTarget, 2200);
});

/* ---------- Energi, mål og tilpasning ---------- */
test('Test F: energibehov beregnes med synlige komponenter og antakelser', () => {
  const en = E.estimateEnergy({ sex: 'mann', age: 22, heightCm: 185, weightKg: 76, job: null, steps: null, strength: { sessionsPerWeek: 3, minutes: 60 }, cardio: { minutesPerWeek: 60, intensity: 'moderat' } });
  close(en.bmr, 1811.25);
  // 1811,25×1,2 + (5000−3000)×0,00035×76 + 3×1×3,5×76/7 + 1×5×76/7
  close(en.tdee, 2173.5 + 53.2 + 114 + 54.29, 0.1);
  assert.ok(en.assumptions.some(a => /Skritt/.test(a)));
  assert.ok(en.assumptions.some(a => /Jobbtype/.test(a)));
  assert.ok(en.low < en.tdee && en.high > en.tdee);
});

test('mål for fettreduksjon: kcal, protein, fett, karbo og fiber henger sammen', () => {
  const en = E.estimateEnergy({ sex: 'mann', age: 22, heightCm: 185, weightKg: 76, job: 'sittende', steps: { avg: 8000, source: 'klokke' }, strength: { sessionsPerWeek: 3, minutes: 60 }, cardio: { minutesPerWeek: 60, intensity: 'moderat', walking: true } });
  const t = E.computeTargets(en, { weightKg: 76, goal: 'fettreduksjon', pace: 'moderat', trainingDaysPerWeek: 5 });
  assert.equal(t.kcal % 50, 0);
  close(t.kgPerWeek, -0.38, 0.001);
  assert.equal(t.protein, 165);
  assert.ok(t.fat >= 60 && t.fat * 9 <= t.kcal * 0.35 + 1);
  close(t.protein * 4 + t.fat * 9 + t.carbs * 4, t.kcal, 12);
  assert.ok(t.fiber >= 25);
  assert.ok(t.kcal < en.tdee && t.kcal >= en.bmr * 1.1);
});

test('mål for vektøkning og fiber følger forskningen (10–20 % overskudd, 0,25–0,5 %/uke, fiber ≥ 3 g/MJ)', () => {
  const en = E.estimateEnergy({ sex: 'mann', age: 25, heightCm: 180, weightKg: 80, strength: { sessionsPerWeek: 4, minutes: 60 }, cardio: { minutesPerWeek: 0 } });
  const g = E.computeTargets(en, { weightKg: 80, goal: 'muskelvekst', pace: 'moderat', sex: 'mann' });
  assert.ok(g.adjust >= en.tdee * 0.1 - 10 && g.adjust <= en.tdee * 0.2 + 10);
  close(g.kgPerWeek, 0.28, 0.001);
  assert.equal(g.protein, 145);
  assert.ok(g.fiber >= 35);
  const k = E.computeTargets(en, { weightKg: 80, goal: 'vedlikehold', sex: 'kvinne' });
  assert.ok(k.fiber >= 25 && k.fiber === Math.max(25, Math.round(k.kcal * 4.184 / 1000 * 3)));
});

test('stk: typisk vekt for frukt, én pakning for ferdigvarer, lagret vekt vinner', () => {
  close(E.calcItem({ name: 'Banan, rå', per100: { kcal: 89 } }, 2, 'stk').qty, 240, 0.01);
  const isk = E.calcItem({ name: 'Iskaffe', basis: 'ml', packageSize: 230, per100: { kcal: 60 } }, 1, 'stk');
  assert.equal(isk.basis, 'ml'); close(isk.qty, 230, 0.01);
  close(E.calcItem({ name: 'Banan', unitWeights: { stk: 100 }, per100: { kcal: 89 } }, 1, 'stk').qty, 100, 0.01);
  assert.throws(() => E.calcItem({ name: 'Ris', per100: { kcal: 350 } }, 1, 'stk'));
});

test('mål går aldri under gulvet, og underskudd er maks 25 %', () => {
  const en = E.estimateEnergy({ sex: 'kvinne', age: 40, heightCm: 160, weightKg: 55, strength: { sessionsPerWeek: 0 }, cardio: { minutesPerWeek: 0 } });
  const t = E.computeTargets(en, { weightKg: 55, goal: 'fettreduksjon', pace: 'raskere' });
  assert.ok(t.kcal >= Math.round(en.bmr * 1.1 / 50) * 50);
  assert.ok(t.warnings.length >= 1);
});

test('Test G: justering foreslås bare etter nok data, og aldri automatisk', () => {
  assert.equal(E.recommendAdjustment({ adaptive: null }).action, 'vent');
  const ad = (kgPerWeek, days) => ({ tdee: 2500, kgPerWeek, days, weighIns: 12, avgIntake: 2100 });
  assert.equal(E.recommendAdjustment({ adaptive: ad(-0.1, 14), targetKcal: 2100, targetKgPerWeek: -0.38 }).action, 'behold');
  const slow = E.recommendAdjustment({ adaptive: ad(-0.1, 28), targetKcal: 2100, targetKgPerWeek: -0.38 });
  assert.equal(slow.action, 'reduser'); assert.equal(slow.newKcal, 2000);
  assert.equal(E.recommendAdjustment({ adaptive: ad(-0.1, 28), targetKcal: 2100, targetKgPerWeek: -0.38, checkin: { energy: 2 } }).action, 'behold');
  assert.equal(E.recommendAdjustment({ adaptive: ad(-0.8, 28), targetKcal: 2100, targetKgPerWeek: -0.38 }).action, 'øk');
  assert.equal(E.recommendAdjustment({ adaptive: ad(-0.35, 28), targetKcal: 2100, targetKgPerWeek: -0.38 }).action, 'behold');
});

test('målplan bruker Garmin-skritt og registrerte økter når de finnes', async () => {
  const ctx = makeCtx('2026-11-01T12:00:00+01:00');
  for (let i = 1; i <= 7; i++) await C.saveDailyMetrics(ctx, { date: C.addDays('2026-11-01', -i), steps: 10000 });
  for (let i = 0; i < 20; i += 3) await C.logWorkout(ctx, { date: C.addDays('2026-11-01', -i), type: 'styrke', title: 'Økt', exercises: [{ name: 'Knebøy', sets: [{ reps: 5, weight_kg: 100 }] }] });
  const plan = await C.targetPlan(ctx);
  assert.equal(plan.ok, true);
  assert.equal(plan.inputs.steps.source, 'klokke');
  close(plan.inputs.steps.avg, 10000);
  assert.match(plan.inputs.strength.source, /registrert/);
  assert.ok(plan.targets.kcal > 1800 && plan.targets.kcal < 3200);
  const p = await C.applyTargets(ctx, plan.targets, { reason: 'test' });
  assert.equal(p.kcalTarget, plan.targets.kcal);
  assert.equal(p.targetHistory.length, 1);
});

/* ---------- Test D/J: korrigering og feilhåndtering ---------- */
test('«jeg spiste bare halvparten» halverer måltidet uten dobbeltregistrering', async () => {
  const ctx = makeCtx();
  const r = await C.logMeal(ctx, { date: '2026-11-01', meal_type: 'lunsj', recipe: { id: 'kyllingpasta' } });
  await C.updateMeal(ctx, { date: '2026-11-01', meal_id: r.meal.id, scale: 0.5 });
  const day = await C.getDay(ctx, '2026-11-01');
  assert.equal(day.meals.length, 1);
  close(C.mealTotals(day.meals[0]).values.kcal, 622.74 / 2, 0.2);
  await assert.rejects(C.updateMeal(ctx, { date: '2026-11-01', meal_id: r.meal.id, scale: -1 }), /Ugyldig/);
});

test('hel pakke regnes fra pakningsstørrelse; strekkode gjenfinner produktet', async () => {
  const ctx = makeCtx();
  const r = await C.saveProduct(ctx, { name: 'Proteinbar', brand: 'Test', status: 'etikett', barcode: '7038010012345', packageSize: 60, per100: { kcal: 350, protein: 33, carbs: 30, fat: 10 } });
  close(E.calcItem(r.product, 1, 'pakke').values.kcal, 210);
  assert.equal(C.findProducts(ctx, '7038010012345')[0].id, r.product.id);
  await assert.rejects(C.saveProduct(ctx, { name: 'Annet navn', status: 'etikett', barcode: '7038010012345', per100: { kcal: 350, protein: 33, carbs: 30, fat: 10 } }), /finnes allerede/);
  assert.throws(() => E.calcItem(seed.products[0], 1, 'pakke'), /pakningsstørrelse/);
});

test('ugyldige mengder og enheter avvises', () => {
  const p = seed.products[0];
  assert.throws(() => E.calcItem(p, -5, 'g'), /Ugyldig mengde/);
  assert.throws(() => E.calcItem(p, 'mye', 'g'), /Ugyldig mengde/);
  assert.throws(() => E.calcItem(p, 5, 'kopp'), /Ukjent enhet/);
});

test('dagsform og midjemål lagres og valideres', async () => {
  const ctx = makeCtx();
  const c = await C.logCheckin(ctx, { date: '2026-11-01', hunger: 4, energy: 3 });
  assert.equal(c.hunger, 4);
  await assert.rejects(C.logCheckin(ctx, { date: '2026-11-01', energy: 9 }), /1–5/);
  const m = await C.logMeasurement(ctx, { date: '2026-11-01', waist_cm: 82.5 });
  assert.equal(m.waistCm, 82.5);
  await assert.rejects(C.logMeasurement(ctx, { waist_cm: 5 }), /Ugyldig/);
});

/* ---------- Test I: treningsprogresjon ---------- */
test('Test I: e1RM og dobbel progresjon bygger på registrerte sett', async () => {
  close(E.e1rm(100, 5), 116.67, 0.01);
  assert.equal(E.e1rm(100, 1), 100);
  const up = E.progressionSuggestion([{ reps: 10, weightKg: 60, rir: 2 }, { reps: 10, weightKg: 60, rir: 1 }], '6-10');
  assert.equal(up.action, 'øk vekt'); assert.equal(up.weightKg, 62.5);
  assert.equal(E.progressionSuggestion([{ reps: 8, weightKg: 60 }, { reps: 7, weightKg: 60 }], '6-10').action, 'flere reps');
  assert.equal(E.progressionSuggestion([{ reps: 4, weightKg: 60 }], '6-10').action, 'behold');
  assert.equal(E.progressionSuggestion([], '6-10').action, 'ingen data');
  const ctx = makeCtx('2026-11-01T18:00:00+01:00');
  await C.logWorkout(ctx, { date: '2026-10-25', type: 'styrke', exercises: [{ name: 'Benkpress', sets: [{ reps: 8, weight_kg: 70 }] }] });
  await C.logWorkout(ctx, { date: '2026-10-29', type: 'styrke', exercises: [{ name: 'Benkpress', sets: [{ reps: 8, weight_kg: 72.5 }] }] });
  const h = await C.trainingHistory(ctx, { days: 14 });
  assert.equal(h.e1rmTrend.Benkpress.length, 2);
  assert.ok(h.e1rmTrend.Benkpress[1].e1rm > h.e1rmTrend.Benkpress[0].e1rm);
  assert.equal((await C.lastSetsFor(ctx, 'benkpress')).date, '2026-10-29');
});

test('restitusjon fra Garmin brukes når dagsform ikke er rapportert', async () => {
  const ctx = makeCtx('2026-11-01T12:00:00+01:00');
  for (let i = 1; i <= 6; i++) await C.saveDailyMetrics(ctx, { date: C.addDays('2026-11-01', -i), sleepScore: 52, bodyBatteryHigh: 45 });
  const plan = await C.targetPlan(ctx);
  assert.equal(plan.recovery.sleepScore, 52);
  assert.equal(plan.recommendation.action, 'vent');
});

test('Notater: «Mandag 2 nov push» + «Shoulder press 50 x 6» tolkes som kg × reps', () => {
  const r = C.parseWorkoutNotes('Fredag 30 okt pull (volum)\nPulldown\t75 x  7\nPulldown\t75 x 6\nRear delts 9,1 x 10\n\nMandag 2 nov push\nIncline bench Smith 65 x 3,5\nSide delts', { today: '2026-11-02' });
  assert.equal(r.length, 2);
  assert.equal(r[0].date, '2026-10-30'); assert.equal(r[0].title, 'Pull (volum)');
  assert.deepEqual(r[0].exercises[0].sets, [{ weight_kg: 75, reps: 7 }, { weight_kg: 75, reps: 6 }]);
  assert.equal(r[0].exercises[1].sets[0].weight_kg, 9.1);
  assert.equal(r[1].date, '2026-11-02'); assert.equal(r[1].exercises[0].sets[0].reps, 3.5);
  // desember-notat skrevet i januar havner i fjor
  assert.equal(C.parseWorkoutNotes('30 des push\nDips 10 x 7', { today: '2027-01-05' })[0].date, '2026-12-30');
});

test('Styrkeøkt fyller Garmin-økten samme dag i stedet for å lage en ny', async () => {
  const ctx = makeCtx('2026-11-02T12:00:00+01:00');
  await C.logWorkout(ctx, { date: '2026-11-02', type: 'styrke', title: 'Styrketrening', external_id: 'garmin:1', duration_min: 76.7, avg_hr: 116 });
  const w = await C.logStrength(ctx, { date: '2026-11-02', title: 'Push', exercises: [{ name: 'Dips', sets: [{ weight_kg: 30, reps: 4 }] }] });
  const all = await ctx.repo.list('workouts');
  assert.equal(all.length, 1);
  assert.equal(w.merged, true); assert.equal(w.title, 'Push'); assert.equal(w.durationMin, 76.7);
  assert.equal(all[0].exercises[0].sets[0].weightKg, 30);
  // en dag uten Garmin-økt gir ny økt
  await C.logStrength(ctx, { date: '2026-11-01', title: 'Pull', exercises: [{ name: 'Rows', sets: [{ weight_kg: 79, reps: 7 }] }] });
  assert.equal((await ctx.repo.list('workouts')).length, 2);
  await assert.rejects(C.logStrength(ctx, { date: '2026-11-01', exercises: [] }));
});

test('Kalorier for løping: ACSM-fart, puls (Keytel) og MET', () => {
  // 10 km på 50 min (12 km/t), 75 kg: ACSM løping ≈ 0,2·200+3,5 = 43,5 ml/kg/min → 43,5·75/1000·5·50 ≈ 816 kcal
  const a = E.cardioKcal({ mod: 'løping', min: 50, km: 10, kg: 75 });
  assert.equal(a.method, 'fart'); close(a.kcal, 816, 2);
  // Uten distanse: moderat løping 9,8 MET · 75 kg · 0,5 t = 368
  const b = E.cardioKcal({ mod: 'løping', min: 30, kg: 75, intensity: 'moderat' });
  assert.equal(b.method, 'met'); assert.equal(b.kcal, 368);
  // Med puls 150, 30 år, mann, 75 kg i 30 min: Keytel ≈ (-55,0969+94,635+14,91+6,051)/4,184 ≈ 14,46 kcal/min → 434
  const c = E.cardioKcal({ mod: 'løping', min: 30, kg: 75, hr: 150, age: 30, sex: 'mann' });
  assert.equal(c.method, 'puls'); close(c.kcal, 434, 2);
  assert.equal(E.cardioKcal({ mod: 'løping', min: 0, kg: 75 }), null);
});

test('Navngitte størrelser: 2 stykker stor pizza regnes fra gram per stykke', async () => {
  const ctx = makeCtx('2026-11-30T18:00:00+01:00');
  const r = await C.saveProduct(ctx, { name: 'Drømmen (nr 3)', brand: 'Pizzabakeren', status: 'produsent', per100: { kcal: 229.1, protein: 11.73, carbs: 27.7, fat: 8.49 },
    portions: [{ key: 'stor-stk', label: 'stykke stor pizza (1/8)', short: 'stykke stor', g: 132 }, { key: 'bad key!', g: 5 }] });
  assert.equal(r.product.portions.length, 1);
  assert.equal(E.normUnit('p:stor-stk'), 'p:stor-stk');
  const c = E.calcItem(r.product, 2, 'p:stor-stk');
  close(c.qty, 264, 0.01); close(c.values.kcal, 604.8, 0.2);
  assert.throws(() => E.calcItem(r.product, 1, 'p:finnes-ikke'));
  const m = await C.logMeal(ctx, { date: '2026-11-30', meal_type: 'middag', items: [{ product_id: r.product.id, amount: 2, unit: 'p:stor-stk' }] });
  close(m.meal.items[0].values.kcal, 604.8, 0.2); assert.equal(m.meal.items[0].unit, 'p:stor-stk');
});

test('Næringstabell fra bilde: retter «g» lest som «9» og tapte komma ved å sjekke mot kcal', () => {
  const t1 = 'Næringsinnhold pr. 100 g pr. porsjon 30 g\nEnergi 1565 kJ / 374 kcab9 kJ / 112 kcal\nFett 12g 3,6g\n\nhvorav mettede fettsyrer 459 149g\nKarbohydrat 52g 16g\n\nhvorav sukkerarter 21g 6,3g\nKostfiber 3,19 0,9g\nProtein lg 3,39\nSalt 0,85g 0,26g';
  const a = C.parseNutritionLabel(t1);
  assert.equal(a.basis, 'g'); assert.equal(a.per100.kcal, 374); assert.equal(a.per100.fat, 12); assert.equal(a.per100.satFat, 4.5);
  assert.equal(a.per100.carbs, 52); assert.equal(a.per100.sugars, 21); assert.equal(a.per100.fiber, 3.1); assert.equal(a.per100.salt, 0.85);
  assert.equal(a.flags.protein, 'beregnet'); assert.ok(a.per100.protein > 10 && a.per100.protein < 14);
  const t2 = 'Næringsinnhold per 100 mi\nEnergi 272 kJ 65 kcal\nFett 15g\nhvorav mettede fettsyrer 109\nKarbohydrat 479\nhvorav sukkerarter 479\nProtein 809g\nSalt 0,19';
  const b = C.parseNutritionLabel(t2);
  assert.equal(b.basis, 'ml'); assert.equal(b.per100.kcal, 65);
  assert.deepEqual([b.per100.fat, b.per100.satFat, b.per100.carbs, b.per100.sugars, b.per100.protein, b.per100.salt], [1.5, 1, 4.7, 4.7, 8, 0.1]);
  const c = C.parseNutritionLabel('Energy 1700 kJ\nFat 20 g\nof which saturates 8 g\nCarbohydrate 45 g\nof which sugars 30 g\nProtein 6 g\nSalt 0.5 g');
  assert.equal(c.per100.kcal, 406); assert.equal(c.flags.kcal, 'fra kJ'); assert.equal(c.per100.satFat, 8); assert.equal(c.per100.sugars, 30);
});

test('Måltidsforslag: kylling dekker proteinet, potet fyller kaloriene, brokkoli får en vanlig porsjon', () => {
  const kyll = { kcal: 106, protein: 23, carbs: 0, fat: 1.5 }, potet = { kcal: 77, protein: 2, carbs: 16, fat: 0.1 }, brok = { kcal: 35, protein: 3, carbs: 4, fat: 0.4 };
  const r = E.suggestMeal([{ per100: kyll }, { per100: potet }, { per100: brok }], { kcal: 700, protein: 55 });
  assert.deepEqual(r.roles, ['protein', 'carb', 'veg']);
  assert.equal(r.grams[2], 150);
  const kc = r.grams[0] * 1.06 + r.grams[1] * 0.77 + r.grams[2] * 0.35, pr = r.grams[0] * 0.23 + r.grams[1] * 0.02 + r.grams[2] * 0.03;
  assert.ok(Math.abs(kc - 700) < 25, 'kcal ' + kc); assert.ok(Math.abs(pr - 55) < 3, 'protein ' + pr);
  // låst kylling (300 g) beholdes, potet fyller resten
  const l = E.suggestMeal([{ per100: kyll, locked: true, grams: 300 }, { per100: potet }, { per100: brok }], { kcal: 700, protein: 55 });
  assert.equal(l.grams[0], 300); assert.ok(l.grams[1] < r.grams[1]);
  // for lite kalorier igjen: alt skaleres ned
  const s = E.suggestMeal([{ per100: kyll }, { per100: potet }], { kcal: 200, protein: 60 });
  assert.ok(s.grams[0] * 1.06 + s.grams[1] * 0.77 < 215);
});

test('Karakter for dagen: treffer mål gir 6, halv dag gir maks 2', () => {
  const tg = { kcal: 2100, protein: 170, carbs: 265, fat: 60, fiber: 31 };
  const good = E.rateDay({ kcal: 2080, protein: 172, carbs: 250, fat: 62, fiber: 33, sugars: 40 }, tg);
  assert.equal(good.grade, 6);
  const meh = E.rateDay({ kcal: 2500, protein: 110, carbs: 330, fat: 95, fiber: 12, sugars: 110 }, tg);
  assert.ok(meh.grade <= 3, 'grade ' + meh.grade);
  const half = E.rateDay({ kcal: 900, protein: 80, carbs: 100, fat: 30, fiber: 15, sugars: 10 }, tg);
  assert.ok(half.grade <= 2 && half.low);
});

test('rateSession: fremgang, volum, reps, innsats og tid gir karakter 1–6', () => {
  const base = { name: 'Lat pulldown', muscles: { 'Øvre rygg': 1, 'Biceps': 0.5 } };
  const good = E.rateSession({ durationMin: 60, exercises: [
    Object.assign({}, base, { sets: [{ weightKg: 40, reps: 10 }, { weightKg: 90, reps: 8 }, { weightKg: 90, reps: 7 }, { weightKg: 90, reps: 6 }], prev: [{ weightKg: 85, reps: 8 }], best: 100 }),
    { name: 'Barbell curl', muscles: { 'Biceps': 1 }, sets: [{ weightKg: 20, reps: 10 }, { weightKg: 20, reps: 9 }, { weightKg: 20, reps: 8 }], prev: [{ weightKg: 20, reps: 8 }], best: 25 },
    { name: 'Rows', muscles: { 'Øvre rygg': 1 }, sets: [{ weightKg: 80, reps: 8 }, { weightKg: 80, reps: 7 }, { weightKg: 80, reps: 6 }], prev: [{ weightKg: 80, reps: 7 }], best: 0 },
    { name: 'Rear delts', muscles: { 'Bakre skulder': 1 }, sets: [{ weightKg: 10, reps: 12 }, { weightKg: 10, reps: 10 }, { weightKg: 10, reps: 9 }], prev: null, best: 0 }
  ] });
  assert.ok(good.grade >= 5, 'god økt: ' + good.grade);
  assert.equal(good.sets, 12); // oppvarmingssettet (40 kg) telles ikke
  assert.ok(good.highlights.some(h => /rekord/i.test(h)));
  const poor = E.rateSession({ durationMin: 15, exercises: [
    Object.assign({}, base, { sets: [{ weightKg: 70, reps: 3 }], prev: [{ weightKg: 90, reps: 8 }], best: 110 })
  ] });
  assert.ok(poor.grade <= 2, 'svak økt: ' + poor.grade);
  assert.ok(poor.notes.some(n => n.tip));
  assert.equal(E.rateSession({ exercises: [] }), null);
});

test('rateSession: planke i sekunder regnes ikke som for mange reps', () => {
  const r = E.rateSession({ exercises: [{ name: 'Plank', timed: true, muscles: { Mage: 1 }, sets: [{ weightKg: null, reps: 60 }, { weightKg: null, reps: 60 }], prev: null, best: 0 }] });
  assert.ok(r && !r.notes.some(n => /reps/i.test(n.text)), JSON.stringify(r && r.notes));
});

test('recommendSets: dobbel progresjon, vektøkning ved toppen av området og lettere ved tilbakegang', () => {
  const T = '2026-12-15';
  const reps = E.recommendSets([{ date: '2026-12-08', same: true, sets: [{ weightKg: 90, reps: 6 }, { weightKg: 90, reps: 6 }, { weightKg: 90, reps: 4 }] }, { date: '2026-12-01', same: true, sets: [{ weightKg: 85, reps: 7 }] }], { compound: true, today: T });
  assert.equal(reps.kind, 'reps'); assert.equal(reps.weight, 90); assert.deepEqual(reps.reps, [7, 6, 5]);
  const up = E.recommendSets([{ date: '2026-12-10', same: true, sets: [{ weightKg: 130, reps: 9 }, { weightKg: 130, reps: 8 }, { weightKg: 130, reps: 8 }] }, { date: '2026-12-02', same: true, sets: [{ weightKg: 120, reps: 9 }] }], { compound: true, today: T });
  assert.equal(up.kind, 'up'); assert.equal(up.weight, 140); assert.ok(up.reps.every(r => r >= 4 && r <= 8));
  const down = E.recommendSets([80, 85, 90].map((w, i) => ({ date: '2026-12-1' + (4 - i), same: true, sets: [{ weightKg: w, reps: 6 }] })), { compound: true, today: T });
  assert.equal(down.kind, 'down'); assert.ok(down.weight < 80);
  const conv = E.recommendSets([{ date: '2026-12-02', same: false, sets: [{ weightKg: 90, reps: 6 }] }], { compound: true, volume: true, today: T });
  assert.equal(conv.kind, 'convert'); assert.ok(conv.reps[0] >= 8 && conv.weight < 90);
  assert.equal(E.recommendSets([], {}), null);
});

test('muscleLevels: 6 nivåer, Elite krever 120 % av Strength Levels «Elite» og jevn trening', () => {
  const L = E.muscleLevels([{ name: 'Lat pulldown', key: 'lat_pulldown', e1rm: 112 }, { name: 'Benk', key: 'bench', e1rm: 230 }], { Rygg: 5, Bryst: 8 }, 82, 'mann');
  const rygg = L.find(g => g.group === 'Rygg'), bryst = L.find(g => g.group === 'Bryst');
  assert.equal(rygg.name, 'Gull'); assert.ok(rygg.next && rygg.next.kg > 112);
  assert.equal(bryst.level, 6); assert.ok(bryst.elite);
  const lite = E.muscleLevels([{ name: 'Benk', key: 'bench', e1rm: 230 }], { Bryst: 1 }, 82, 'mann').find(g => g.group === 'Bryst');
  assert.equal(lite.level, 5); assert.ok(lite.eliteBlocked);
  assert.equal(E.stdKeyFor('Shoulder press', 'Overhead press'), 'ohp');
  assert.equal(E.stdKeyFor('Skulderpress maskin', 'Machine shoulder press'), 'machine_shoulder');
  assert.equal(E.stdKeyFor('Seated dumbbell shoulder press', ''), 'db_shoulder');
});

test('protein: referansevekt ved BMI over 25 og egne anbefalinger fra 65 år', () => {
  const en = E.estimateEnergy({ sex: 'mann', age: 72, heightCm: 176, weightKg: 84, strength: { sessionsPerWeek: 2, minutes: 45 }, cardio: { minutesPerWeek: 0 } });
  const old = E.computeTargets(en, { weightKg: 84, heightCm: 176, age: 72, goal: 'fettreduksjon', pace: 'moderat' });
  assert.ok(old.protein >= 100 && old.protein <= 125, 'eldre: ' + old.protein);
  const en2 = E.estimateEnergy({ sex: 'kvinne', age: 31, heightCm: 170, weightKg: 78, strength: { sessionsPerWeek: 2, minutes: 45 }, cardio: { minutesPerWeek: 0 } });
  const t = E.computeTargets(en2, { weightKg: 78, heightCm: 170, age: 31, goal: 'fettreduksjon', pace: 'moderat' });
  assert.equal(t.protein, 160); // 2,2 g/kg × 72,3 kg (BMI 25)
  const lean = E.computeTargets(en2, { weightKg: 60, heightCm: 170, age: 31, goal: 'fettreduksjon', pace: 'moderat' });
  assert.equal(lean.protein, 130);
});

require('./ovsok.js'); // øvelsessøk
require('./butikk.js'); // App Store-tekster, personvern og demodata
require('./synk.js'); // synk mot databasen (falsk Supabase)
require('./import-csv.js'); // import fra Strong og Hevy

test('treningsprogrammene bruker bare øvelser som finnes, og hver dag har et eget navn', () => {
  const fs = require('fs'), path = require('path'), w = {}; const les = f => fs.readFileSync(path.join(__dirname, '..', 'src', f), 'utf8');
  for (const f of ['exercises-db.js', 'exercises-art.js', 'exercises.js']) new Function('window', les(f))(w);
  const t = les('nytt.js'), a = t.indexOf('  function dag('), b = t.indexOf('  function aktivPlan');
  new Function('window', t.slice(a, b))(w);
  const navn = new Set(w.COACH_EXERCISES.list.map(x => x.name));
  assert.ok(w.COACH_PROGRAMMER.length >= 5);
  for (const p of w.COACH_PROGRAMMER) {
    assert.strictEqual(new Set(p.days.map(d => d.name)).size, p.days.length, p.name);
    for (const d of p.days) for (const e of d.exercises) { assert.ok(navn.has(e.name), e.name); assert.match(e.reps, /^\d+–\d+$/); assert.ok(e.sets >= 2 && e.sets <= 5); }
  }
});

/* ---------- Mat: rettinger fra gjennomgangen 23. desember 2026 ---------- */
function matCtx(products, days) {
  const D = { products: products || {}, days: days || {} };
  const repo = { get: async (p) => { const [a, b] = p.split('/'); return D[a] && D[a][b] ? JSON.parse(JSON.stringify(D[a][b])) : null; }, set: async (p, v) => { const [a, b] = p.split('/'); (D[a] = D[a] || {})[b] = JSON.parse(JSON.stringify(v)); } };
  return { D, ctx: { repo, products: new Map(Object.entries(D.products)), recipes: new Map(), now: () => new Date('2026-12-23T12:00:00') } };
}
const PER = { kcal: 200, protein: 10, carbs: 20, fat: 8 };

test('mengde i pakke og pizzastykker kan endres etterpå, og gammel mat følger ikke ny stk-vekt', async () => {
  const { ctx, D } = matCtx({ pz: { id: 'pz', name: 'Pizza', basis: 'g', per100: PER, portions: [{ key: 'stor', label: 'stor', short: 'stor', g: 120 }] }, bar: { id: 'bar', name: 'Bar', basis: 'g', per100: PER, unitWeights: { stk: 50 }, packageSize: 300 } });
  const a = await C.logMeal(ctx, { date: '2026-12-23', type: 'lunsj', items: [{ product_id: 'pz', amount: 1, unit: 'p:stor' }, { product_id: 'bar', amount: 1, unit: 'pakke' }, { product_id: 'bar', amount: 1, unit: 'stk' }] });
  const [i, j, k] = a.meal.items;
  ctx.products.set('bar', Object.assign({}, ctx.products.get('bar'), { unitWeights: { stk: 100 } }));
  await C.updateMeal(ctx, { date: '2026-12-23', meal_id: a.meal.id, set_amounts: [{ item_id: i.id, amount: 2 }, { item_id: j.id, amount: 0.5 }, { item_id: k.id, amount: 0 }] });
  await C.updateMeal(ctx, { date: '2026-12-23', meal_id: a.meal.id, set_amounts: [{ item_id: k.id, amount: 2 }] });
  assert.deepEqual(D.days['2026-12-23'].meals[0].items.map((x) => x.values.kcal), [480, 300, 200]);
});
test('drikke uten tetthet: porsjon og stk måles i ml', () => {
  const p = { name: 'Saft', basis: 'ml', per100: PER, servingSize: 250, unitWeights: { stk: 330 } };
  assert.equal(E.calcItem(p, 1, 'porsjon').qty, 250); assert.equal(E.calcItem(p, 2, 'stk').qty, 660);
  assert.equal(E.calcItem(Object.assign({ density: 1.25 }, p), 1, 'porsjon').qty, 200);
});
test('likt navn, ulik strekkode er to varer; tomme felt i skjemaet blir tomme', async () => {
  const { ctx } = matCtx();
  const a = (await C.saveProduct(ctx, { name: 'Kvarg', brand: 'Q', status: 'nett', per100: PER, barcode: '7038010009457', servingSize: 30, aliases: ['x'] })).product;
  const b = (await C.saveProduct(ctx, { name: 'Kvarg', brand: 'Q', status: 'nett', per100: PER, barcode: '7038010013966' })).product;
  assert.notEqual(a.id, b.id);
  await assert.rejects(C.saveProduct(ctx, { name: 'Kvarg', brand: 'Q', status: 'bruker', per100: PER }), /finnes allerede/);
  const c = (await C.saveProduct(ctx, { name: 'Kvarg', brand: 'Q', status: 'nett', per100: PER }, { id: a.id, override: true, clear: ['barcode', 'servingSize', 'aliases'] })).product;
  assert.equal(c.barcode, undefined); assert.equal(c.servingSize, undefined); assert.deepEqual(c.aliases, []);
});
test('samme måltid som sist: nye id-er, dagens tall, bare riktig måltid', async () => {
  const { ctx, D } = matCtx({ a: { id: 'a', name: 'A', basis: 'g', per100: PER } });
  await C.logMeal(ctx, { date: '2026-12-22', type: 'frokost', items: [{ product_id: 'a', amount: 100 }] });
  await C.logMeal(ctx, { date: '2026-12-22', type: 'lunsj', items: [{ product_id: 'a', amount: 50 }] });
  ctx.products.get('a').per100 = Object.assign({}, PER, { kcal: 210 });
  const r = await C.copyMeals(ctx, { date: '2026-12-23', from: '2026-12-22', type: 'frokost' });
  const m = D.days['2026-12-23'].meals; assert.equal(m.length, 1); assert.equal(r.kcal, 210);
  assert.notEqual(m[0].id, D.days['2026-12-22'].meals[0].id); assert.notEqual(m[0].items[0].id, D.days['2026-12-22'].meals[0].items[0].id);
  assert.equal(D.days['2026-12-22'].meals[0].items[0].values.kcal, 200);
});
test('planen: tempoet stemmer med kaloriene når de løftes, og lav vekt eller alder under 18 gir et råd uten å endre tallene', () => {
  const plan = (age, kg, goal) => { const en = E.estimateEnergy({ sex: 'kvinne', age, heightCm: 170, weightKg: kg, job: 'sittende', steps: null, strength: { sessionsPerWeek: 0, minutes: 60 }, cardio: { minutesPerWeek: 0, intensity: 'moderat' } });
    return { en, t: E.computeTargets(en, { weightKg: kg, heightCm: 170, age, goal, pace: 'raskere', sex: 'kvinne' }) }; };
  for (const [age, kg] of [[30, 75], [60, 60], [30, 110], [15, 60]]) {
    const { en, t } = plan(age, kg, 'fettreduksjon');
    assert.ok(Math.abs(t.kgPerWeek - Math.min(0, (t.kcal - en.tdee) * 7 / 7700)) < 0.04, age + ' år ' + kg + ' kg: ' + t.kgPerWeek);
  }
  assert.ok(plan(15, 60, 'fettreduksjon').t.warnings.some(x => /under 18/.test(x)));
  assert.ok(plan(30, 48, 'fettreduksjon').t.warnings.some(x => /lav for høyden/.test(x)));
  for (const p of [plan(30, 75, 'fettreduksjon'), plan(15, 60, 'vedlikehold'), plan(30, 48, 'muskelvekst')]) assert.ok(!p.t.warnings.some(x => /under 18|lav for/.test(x)));
});
