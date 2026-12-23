/* Lager SYNTETISKE eksempeldata til demokontoen for App Review og til skjermbildene. Ingen ekte personer, merker eller brukerdata.
 *
 *   node appstore/demodata.js --json                 skriver dokumentene som JSON (brukes av skjermbilder.py)
 *   node appstore/demodata.js --sql > demo.sql       SQL som legger dem inn på en konto som FINNES fra før
 *   valgfritt: --dato 2027-02-10 (siste dag i dataene, standard i dag)
 *
 * Skriptet oppretter ingen konto, skriver ikke noe passord og kobler seg ikke til noe. Fremgangsmåten står i DEMOKONTO.md. */
'use strict';
const arg = (n) => { const i = process.argv.indexOf(n); return i < 0 ? null : process.argv[i + 1]; };
const DATO = arg('--dato') || new Date().toISOString().slice(0, 10);
if (!/^\d{4}-\d{2}-\d{2}$/.test(DATO)) { console.error('Ugyldig dato'); process.exit(1); }
const dag = (n) => { const d = new Date(DATO + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() - n); return d.toISOString().slice(0, 10); };
/* Fast tilfeldighet, så samme dato alltid gir samme data. */
let fro = 7; const rnd = () => { fro = (fro * 16807) % 2147483647; return fro / 2147483647; };
const r1 = (x) => Math.round(x * 10) / 10;

// navn, kategori, kcal, protein, karbo, fett, fiber, sukker, mettet, salt (per 100 g)
const VARER = [
  ['Havregryn', 'korn', 370, 13, 59, 7, 10, 1, 1.2, 0], ['Lettmelk', 'meieri', 38, 3.5, 4.5, 0.5, 0, 4.5, 0.3, 0.1],
  ['Grovbrød', 'brød', 240, 9, 40, 3.5, 7, 3, 0.6, 1], ['Gulost', 'ost', 350, 27, 0, 27, 0, 0, 17, 1.3],
  ['Kyllingfilet', 'kjøtt', 106, 23, 0, 1.5, 0, 0, 0.4, 0.1], ['Laksefilet', 'fisk', 200, 20, 0, 13, 0, 0, 2.5, 0.1],
  ['Ris, kokt', 'ris', 130, 2.7, 28, 0.3, 0.4, 0, 0.1, 0], ['Pasta, kokt', 'pasta', 150, 5.5, 30, 1, 1.8, 0.5, 0.2, 0],
  ['Egg', 'egg', 140, 12.5, 0.5, 10, 0, 0.5, 2.8, 0.3], ['Banan', 'frukt', 90, 1.1, 20, 0.3, 1.9, 15, 0.1, 0],
  ['Blåbær', 'bær', 45, 0.7, 9, 0.5, 3, 9, 0, 0], ['Brokkoli', 'grønn', 35, 3, 4, 0.4, 3, 1.5, 0.1, 0],
  ['Skyr naturell', 'meieri', 60, 11, 4, 0.2, 0, 4, 0.1, 0.1], ['Poteter, kokte', 'grønn', 75, 1.9, 16, 0.1, 1.6, 0.8, 0, 0],
  ['Mandler', 'nøtter', 600, 21, 6, 51, 11, 4, 4, 0]
];
const products = {};
VARER.forEach((v, i) => { const id = 'p-demo-' + String(i).padStart(2, '0');
  products[id] = { id, name: v[0], brand: '', category: v[1], basis: v[0] === 'Lettmelk' ? 'ml' : 'g', state: 'ferdig', status: 'ok',
    per100: { kcal: v[2], protein: v[3], carbs: v[4], fat: v[5], fiber: v[6], sugars: v[7], satFat: v[8], salt: v[9] }, source: { type: 'manuell', name: 'Eksempel' } }; });
const pid = (navn) => Object.keys(products).find((k) => products[k].name === navn);
const rad = (navn, g, n) => { const p = products[pid(navn)], v = {}; for (const k in p.per100) v[k] = r1(p.per100[k] * g / 100);
  return { id: 'i-' + p.id + '-' + n, productId: p.id, name: navn, qty: g, unit: p.basis, amount: g, values: v }; };

const MENY = [
  [['frokost', 'Frokost', [['Havregryn', 80], ['Lettmelk', 250], ['Blåbær', 60]]], ['lunsj', 'Lunsj', [['Grovbrød', 120], ['Egg', 120], ['Gulost', 30]]], ['middag', 'Middag', [['Kyllingfilet', 200], ['Ris, kokt', 250], ['Brokkoli', 150]]], ['kvelds', 'Kvelds', [['Skyr naturell', 250], ['Banan', 120], ['Mandler', 25]]]],
  [['frokost', 'Frokost', [['Skyr naturell', 250], ['Havregryn', 60], ['Banan', 120]]], ['lunsj', 'Lunsj', [['Grovbrød', 140], ['Gulost', 50]]], ['middag', 'Middag', [['Laksefilet', 180], ['Poteter, kokte', 300], ['Brokkoli', 120]]], ['kvelds', 'Kvelds', [['Grovbrød', 80], ['Egg', 120], ['Lettmelk', 250]]]]
];
const days = {};
for (let n = 0; n < 14; n++) {
  if (n === 9) continue;                                   // én dag uten mat, som i virkeligheten
  const d = dag(n), meny = MENY[n % 2];
  days[d] = { date: d, meals: meny.slice(0, n === 0 ? 3 : 4).map(([type, name, varer]) => ({ id: 'm-' + d + '-' + type, name, type, status: 'ferdig',
    items: varer.map(([v, g], x) => rad(v, n ? Math.round(g * (0.9 + rnd() * 0.2) / 5) * 5 : g, x)) })) };
}

const ØKTER = [
  ['Push', [['Bench press', 60, 8], ['Seated dumbbell shoulder press', 18, 10], ['Incline dumbbell press', 22, 10], ['Lateral raise', 8, 14], ['Triceps pushdown', 25, 12]]],
  ['Pull', [['Barbell row', 55, 9], ['Lat pulldown', 50, 10], ['Seated cable row', 50, 11], ['Face pull', 20, 14], ['Dumbbell curl', 12, 11]]],
  ['Bein', [['Back squat', 75, 7], ['Romanian deadlift', 70, 9], ['Leg press', 130, 11], ['Lying leg curl', 35, 12], ['Standing calf raise', 60, 14]]]
];
const workouts = {}; const N = 24;
for (let k = 0; k < N; k++) {                              // tre økter i uka i åtte uker, siste for to dager siden
  const i = N - 1 - k, d = dag(2 + Math.floor(i / 3) * 7 + [0, 2, 4][i % 3]), [title, ov] = ØKTER[k % 3], opp = 1 + 0.022 * Math.floor(k / 3), id = 'w-demo-' + String(k).padStart(2, '0');
  workouts[id] = { id, date: d, type: 'styrke', source: 'manuell', title, durationMin: 52 + (k * 7) % 14, exercises: ov.map(([name, kg, reps]) => {
    const w = Math.round(kg * opp / 2.5) * 2.5; return { name, notes: '', sets: [{ weightKg: w, reps }, { weightKg: w, reps: reps - (k % 2) }, { weightKg: w, reps: reps - 1 }] }; }) };
}
const weights = {};
for (let n = 56; n >= 0; n -= 7) { const d = dag(n); weights[d] = { date: d, kg: r1(80.2 + n * 0.045 + (rnd() - 0.5) * 0.3), note: '', source: 'manuell' }; }

const data = { meta: { profile: { name: '', sex: 'mann', age: 32, heightCm: 181, weightKg: weights[dag(0)].kg, goalType: 'fettreduksjon', jobActivity: 'sittende', avgSteps: 8000, strengthSessions: 3, strengthMinutes: 60,
  theme: '', onboarded: 1, kcalTarget: 2350, proteinTarget: 160, fatTarget: 75, carbTarget: 255, fiberTarget: 30 } }, products, days, workouts, weights };

if (process.argv.includes('--json')) process.stdout.write(JSON.stringify(data));
else if (process.argv.includes('--sql')) {
  const rader = []; for (const col in data) for (const id in data[col]) rader.push([col, id, data[col][id]]);
  const q = (s) => "'" + String(s).replace(/'/g, "''") + "'";
  process.stdout.write(`-- Eksempeldata til demokontoen (syntetiske, siste dag ${DATO}). Laget av appstore/demodata.js.
-- Bytt ut DEMO_EPOST med adressen til demokontoen. Kontoen må være opprettet i appen først.
-- Skriptet stopper hvis kontoen ikke finnes, eller hvis den allerede har økter eller mat som ikke er eksempeldata.
begin;
do $demo$
declare u uuid;
begin
  select id into u from auth.users where email = 'DEMO_EPOST';
  if u is null then raise exception 'Fant ingen konto med den adressen'; end if;
  if exists (select 1 from public.docs where user_id = u and ((col = 'workouts' and id not like 'w-demo-%') or col = 'recipes' or (col = 'products' and id not like 'p-demo-%')
      or (col = 'days' and data->'meals' @? '$[*].items[*] ? (!(@.productId starts with "p-demo-"))'))) then
    raise exception 'Kontoen har egne data. Bruk en ny konto som bare er til demo';
  end if;
  delete from public.docs where user_id = u and col in ('days', 'workouts', 'weights', 'products');
  insert into public.docs (user_id, col, id, data, updated_at) values
${rader.map(([c, i, d]) => `    (u, ${q(c)}, ${q(i)}, ${q(JSON.stringify(d))}::jsonb, now())`).join(',\n')}
  on conflict (user_id, col, id) do update set data = excluded.data, updated_at = excluded.updated_at;
end $demo$;
commit;
`);
} else { console.error('Bruk: node appstore/demodata.js --json | --sql [--dato ÅÅÅÅ-MM-DD]'); process.exit(1); }
