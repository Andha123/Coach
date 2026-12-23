// Slår opp matvarer i flere kilder og returnerer næringsinnhold per 100 g/ml.
//  { ean }  -> én vare på strekkode: Kassalapp (krever hemmeligheten KASSALAPP_KEY) -> Open Food Facts (norsk og global).
//  { q }    -> søk etter butikkvarer på norsk (Open Food Facts), med bilde og pakningsstørrelse.
// Energi kontrolleres mot makroene, fordi kildene av og til har feil kcal (f.eks. kJ lagt inn som kcal).
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
};

type Food = {
  name: string; brand: string; basis: 'g' | 'ml'; packageSize: number | null; servingSize: number | null; barcode: string;
  per100: Record<string, number | null>; source: { type: string; name: string; url?: string }; kcalCorrected?: boolean; image?: string;
};

function num(v: unknown): number | null {
  if (typeof v === 'number' && isFinite(v)) return v;
  if (typeof v === 'string' && v.trim() !== '') { const n = Number(v.replace(',', '.')); return isFinite(n) ? n : null; }
  return null;
}
/* «160 g», «1,5 l», «4 x 125 g» -> gram/ml i hele pakningen. */
function qty(v: unknown): number | null {
  const m = String(v || '').toLowerCase().replace(',', '.').match(/(?:(\d+)\s*x\s*)?(\d+(?:\.\d+)?)\s*(kg|g|ml|cl|dl|l)\b/);
  if (!m) return null;
  const f: Record<string, number> = { kg: 1000, g: 1, ml: 1, cl: 10, dl: 100, l: 1000 };
  const n = (m[1] ? Number(m[1]) : 1) * Number(m[2]) * f[m[3]];
  return isFinite(n) && n > 0 && n < 20000 ? Math.round(n) : null;
}
/* Bare vanlige https-adresser slipper videre til appen. */
function https(v: unknown): string | undefined { return typeof v === 'string' && /^https:\/\/[^\s"'<>]+$/.test(v) && v.length < 400 ? v : undefined; }
function complete(f: Food | null) { return !!f && !!f.name && f.per100.kcal !== null && f.per100.protein !== null && f.per100.carbs !== null && f.per100.fat !== null; }

/* Velg den energiverdien som stemmer med makroene; mangler alle, regn ut fra makroene. */
function fixKcal(f: Food, candidates: Array<number | null>) {
  const p = f.per100;
  const haveMacros = p.protein !== null && p.carbs !== null && p.fat !== null;
  const est = haveMacros ? (p.protein as number) * 4 + (p.carbs as number) * 4 + (p.fat as number) * 9 + ((p.fiber as number) || 0) * 2 : null;
  const c = candidates.filter((x): x is number => x !== null && x >= 0);
  if (est === null) { p.kcal = c.length ? Math.round(c[0]) : null; return; }
  const ok = c.filter((x) => Math.abs(x - est) <= Math.max(15, est * 0.2));
  if (ok.length) { p.kcal = Math.round(ok[0]); return; }
  p.kcal = Math.round(est); f.kcalCorrected = c.length > 0;
}

async function fetchJson(url: string, headers: Record<string, string> = {}, ms = 8000) {
  const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(url, { headers: { 'User-Agent': 'Coach/1.0 (personlig matlogg)', ...headers }, signal: ctl.signal });
    if (!r.ok) return null;
    return await r.json();
  } catch { return null; } finally { clearTimeout(t); }
}

/* Merker kommer ofte som «rema-1000» eller «xx:bodyfuel»: gjør dem lesbare. */
function brandName(v: unknown): string {
  let b = (Array.isArray(v) ? String(v[0] || '') : String(v || '').split(',')[0]).trim().replace(/^[a-z]{2}:/, '');
  if (/^[a-z0-9æøåäöé-]+$/.test(b)) b = b.replace(/-/g, ' ').replace(/(^|\s)(\p{L})/gu, (_m, s, c) => s + c.toUpperCase());
  return b;
}

const OFF_FIELDS = 'code,product_name,product_name_nb,product_name_no,generic_name,brands,quantity,product_quantity,product_quantity_unit,serving_quantity,nutriments,image_front_small_url';
function offToFood(o: any, ean: string): Food {
  const n = o.nutriments || {};
  const g = (k: string) => num(n[k + '_100g']);
  const ml = /ml|cl|^l$/i.test(o.product_quantity_unit || '') || /\d\s*(ml|cl|l)\b/i.test(o.quantity || '');
  const f: Food = {
    name: String(o.product_name_nb || o.product_name_no || o.product_name || o.generic_name || '').trim(), brand: brandName(o.brands),
    basis: ml ? 'ml' : 'g', packageSize: num(o.product_quantity) ?? qty(o.quantity), servingSize: num(o.serving_quantity), barcode: ean,
    per100: { kcal: null, protein: g('proteins'), carbs: g('carbohydrates'), sugars: g('sugars'), fat: g('fat'), satFat: g('saturated-fat'), fiber: g('fiber'), salt: g('salt') },
    source: { type: 'nett', name: 'Open Food Facts', url: `https://world.openfoodfacts.org/product/${ean}` },
  };
  if (typeof o.image_front_small_url === 'string' && o.image_front_small_url.startsWith('https://')) f.image = o.image_front_small_url;
  const kj = g('energy-kj') ?? (n.energy_unit === 'kJ' ? g('energy') : null);
  fixKcal(f, [g('energy-kcal'), kj !== null ? kj / 4.184 : null, g('energy') !== null ? (g('energy') as number) / 4.184 : null]);
  return f;
}

async function fromOff(ean: string, host: string): Promise<Food | null> {
  const j = await fetchJson(`https://${host}/api/v2/product/${ean}.json?fields=${OFF_FIELDS}`);
  if (!j || j.status !== 1 || !j.product) return null;
  return offToFood(j.product, ean);
}

async function fromKassal(ean: string, key: string): Promise<Food | null> {
  const j = await fetchJson(`https://kassal.app/api/v1/products/ean/${ean}`, { Authorization: `Bearer ${key}`, Accept: 'application/json' });
  const d = j && j.data; if (!d) return null;
  const prods = Array.isArray(d.products) ? d.products : [];
  const p = prods.find((x: any) => Array.isArray(x.nutrition) && x.nutrition.length) || prods[0] || {};
  const nut: Record<string, number | null> = {};
  const map: Record<string, string> = { energi_kcal: 'kcal', energi_kj: 'kj', protein: 'protein', karbohydrater: 'carbs', sukkerarter: 'sugars', fett: 'fat', mettet_fett: 'satFat', kostfiber: 'fiber', salt: 'salt' };
  (p.nutrition || d.nutrition || []).forEach((x: any) => { const k = map[x.code]; if (k) nut[k] = num(x.amount); });
  const prod = d.product || p;
  const unit = String(prod.weight_unit || '').toLowerCase();
  const f: Food = {
    name: String(prod.name || p.name || '').trim().slice(0, 160), brand: String(prod.brand || p.brand || '').trim().slice(0, 80), basis: unit === 'ml' || unit === 'l' ? 'ml' : 'g',
    packageSize: num(prod.weight), servingSize: null, barcode: ean,
    per100: { kcal: null, protein: nut.protein ?? null, carbs: nut.carbs ?? null, sugars: nut.sugars ?? null, fat: nut.fat ?? null, satFat: nut.satFat ?? null, fiber: nut.fiber ?? null, salt: nut.salt ?? null },
    source: { type: 'nett', name: 'Kassalapp', url: https(p.url) },
  };
  const img = https(prod.image || p.image); if (img) f.image = img;
  fixKcal(f, [nut.kcal ?? null, nut.kj != null ? (nut.kj as number) / 4.184 : null]);
  return f;
}

/* Søk etter butikkvarer på norsk. Open Food Facts-søket kan ikke lenger filtrere på land, så det filtreres på
 * varer registrert på norsk (bokmål/nynorsk). Appen søker i tillegg i sin egen kopi av norske varer (off_foods). */
async function searchOff(q: string): Promise<Food[]> {
  const words = q.replace(/[^\p{L}\p{N} ]+/gu, ' ').trim().split(/\s+/).filter((w) => w.length > 1).slice(0, 5);
  if (!words.length) return [];
  const url = `https://search.openfoodfacts.org/search?q=${encodeURIComponent(words.join(' ') + ' AND (lang:nb OR lang:no OR lang:nn)')}&page_size=60&fields=${OFF_FIELDS}`;
  const a = await fetchJson(url, {}, 8000);
  const hits = (a && a.hits) || [];
  const seen = new Set<string>(), out: Food[] = [];
  for (const o of hits) {
    const code = String(o.code || '').replace(/\D/g, '');
    const f = offToFood(o, code);
    if (!complete(f)) continue;
    const k = code || (f.name + '|' + f.brand).toLowerCase();
    if (seen.has(k)) continue; seen.add(k);
    out.push(f);
    if (out.length >= 40) break;
  }
  return out;
}

function json(body: unknown, status = 200) { return new Response(JSON.stringify(body), { status, headers: { ...CORS, 'Content-Type': 'application/json' } }); }

/* verify_jwt slipper også inn den offentlige «anon»-nøkkelen, som ligger åpent i appen. Derfor sjekkes det her at det er en
 * innlogget bruker, og at brukeren ikke spør for ofte (oppslagene bruker av en felles kvote hos Kassalapp og Open Food Facts). */
async function userOf(req: Request): Promise<string | null> {
  const r = await fetch(Deno.env.get('SUPABASE_URL') + '/auth/v1/user', { headers: { apikey: Deno.env.get('SUPABASE_ANON_KEY') || '', Authorization: req.headers.get('Authorization') || '' } }).catch(() => null);
  if (!r || !r.ok) return null;
  const u = await r.json().catch(() => null); return u && typeof u.id === 'string' ? u.id : null;
}
async function allowed(user: string, max: number, secs: number): Promise<boolean> {
  const key = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || '';
  const r = await fetch(Deno.env.get('SUPABASE_URL') + '/rest/v1/rpc/take_rate', { method: 'POST', headers: { apikey: key, Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ p_user: user, p_name: 'food-lookup', p_max: max, p_secs: secs }) }).catch(() => null);
  if (!r || !r.ok) { console.error('take_rate svarte ikke', r && r.status); return true; } // telleren er et vern mot misbruk, ikke et krav for å søke
  return (await r.json().catch(() => true)) !== false;
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: CORS });
  const user = await userOf(req);
  if (!user) return json({ error: 'Ikke innlogget' }, 401);
  if (!(await allowed(user, 300, 600))) return json({ error: 'For mange søk på kort tid. Vent litt.' }, 429);
  let ean = '', q = '';
  try {
    if (req.method === 'GET') { const u = new URL(req.url); ean = u.searchParams.get('ean') || ''; q = u.searchParams.get('q') || ''; }
    else { const b = await req.json(); ean = typeof b?.ean === 'string' || typeof b?.ean === 'number' ? String(b.ean) : ''; q = typeof b?.q === 'string' ? b.q : ''; }
  } catch { /* tom */ }

  if (q && !ean) {
    q = q.slice(0, 80);
    if (q.trim().length < 2) return json({ results: [] });
    return json({ results: await searchOff(q) });
  }

  ean = ean.replace(/\D/g, '');
  if (ean.length < 8 || ean.length > 14) return json({ error: 'Ugyldig strekkode' }, 400);

  const key = Deno.env.get('KASSALAPP_KEY') || '';
  let best: Food | null = null, partial: Food | null = null;
  const sources: Array<() => Promise<Food | null>> = [];
  if (key) sources.push(() => fromKassal(ean, key));
  sources.push(() => fromOff(ean, 'no.openfoodfacts.org'), () => fromOff(ean, 'world.openfoodfacts.org'));
  for (const s of sources) {
    const f = await s();
    if (f) { if (complete(f)) { best = f; break; } if (!partial && f.name) partial = f; }
  }
  const out = best || partial;
  return json({ found: !!out, complete: complete(out), product: out, kassalapp: !!key });
});

