// Henter butikkvarer fra Open Food Facts (norske strekkoder og norskspråklige varer) inn i tabellen off_foods,
// så appen kan søke raskt i dem. Kalles bare av vedlikehold (krever eget token), ikke av appen.
const FIELDS = 'code,product_name,product_name_nb,product_name_no,generic_name,brands,quantity,product_quantity,product_quantity_unit,serving_quantity,nutriments,image_front_small_url,lang';
function num(v: unknown): number | null {
  if (typeof v === 'number' && isFinite(v)) return v;
  if (typeof v === 'string' && v.trim() !== '') { const n = Number(v.replace(',', '.')); return isFinite(n) ? n : null; }
  return null;
}
function qty(v: unknown): number | null {
  const m = String(v || '').toLowerCase().replace(',', '.').match(/(?:(\d+)\s*x\s*)?(\d+(?:\.\d+)?)\s*(kg|g|ml|cl|dl|l)\b/);
  if (!m) return null;
  const f: Record<string, number> = { kg: 1000, g: 1, ml: 1, cl: 10, dl: 100, l: 1000 };
  const n = (m[1] ? Number(m[1]) : 1) * Number(m[2]) * f[m[3]];
  return isFinite(n) && n > 0 && n < 20000 ? Math.round(n) : null;
}
/* Merker kommer ofte som «rema-1000» eller «xx:bodyfuel»: gjør dem lesbare. */
function brandName(v: unknown): string {
  let b = (Array.isArray(v) ? String(v[0] || '') : String(v || '').split(',')[0]).trim().replace(/^[a-z]{2}:/, '');
  if (/^[a-z0-9æøåäöé-]+$/.test(b)) b = b.replace(/-/g, ' ').replace(/(^|\s)(\p{L})/gu, (_m, s, c) => s + c.toUpperCase());
  return b.slice(0, 80);
}
function row(o: any) {
  const n = o.nutriments || {}, g = (k: string) => { const v = num(n[k + '_100g']); return v === null || v < 0 ? null : Math.round(v * 100) / 100; };
  const code = String(o.code || '').replace(/\D/g, '');
  const name = String(o.product_name_nb || o.product_name_no || o.product_name || o.generic_name || '').replace(/\s+/g, ' ').trim();
  if (!code || code.length < 8 || !name || name.length < 2) return null;
  const p = { protein: g('proteins'), carbs: g('carbohydrates'), fat: g('fat'), fiber: g('fiber') };
  if (p.protein === null || p.carbs === null || p.fat === null) return null;
  if (p.protein > 100 || p.carbs > 100 || p.fat > 100 || p.protein + p.carbs + p.fat > 101) return null;
  const est = p.protein * 4 + p.carbs * 4 + p.fat * 9 + (p.fiber || 0) * 2;
  const kj = g('energy-kj') ?? (n.energy_unit === 'kJ' ? g('energy') : null);
  const cands = [g('energy-kcal'), kj !== null ? kj / 4.184 : null, g('energy') !== null ? (g('energy') as number) / 4.184 : null].filter((x): x is number => x !== null);
  const ok = cands.find((x) => Math.abs(x - est) <= Math.max(15, est * 0.2));
  const kcal = Math.round(ok !== undefined ? ok : est);
  if (kcal > 900) return null;
  const ml = /ml|cl|^l$/i.test(o.product_quantity_unit || '') || /\d\s*(ml|cl|l)\b/i.test(o.quantity || '');
  const sug = g('sugars'), sat = g('saturated-fat');
  return {
    code, name: name.slice(0, 160), brand: brandName(o.brands), basis: ml ? 'ml' : 'g',
    package_size: num(o.product_quantity) ?? qty(o.quantity), serving_size: num(o.serving_quantity),
    kcal, protein: p.protein, carbs: p.carbs, fat: p.fat, fiber: p.fiber,
    sugars: sug !== null && sug <= p.carbs + 0.1 ? sug : null, sat_fat: sat !== null && sat <= p.fat + 0.1 ? sat : null, salt: g('salt'),
    image: typeof o.image_front_small_url === 'string' && o.image_front_small_url.startsWith('https://') ? o.image_front_small_url.slice(0, 380) : null,
    lang: String(o.lang || '').slice(0, 5), updated_at: new Date().toISOString(),
  };
}
async function getJson(url: string) {
  for (let i = 0; i < 3; i++) {
    try { const r = await fetch(url, { headers: { 'User-Agent': 'Coach/1.0 (personlig matlogg)' } }); if (r.ok) return await r.json(); } catch { /* prøv igjen */ }
    await new Promise((r) => setTimeout(r, 800 * (i + 1)));
  }
  return null;
}
Deno.serve(async (req) => {
  let b: any = {};
  try { b = await req.json(); } catch { /* tom */ }
  const url = Deno.env.get('SUPABASE_URL')!, key = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
  /* Token ligger bare i Vault (off_import_token); sjekkes via en funksjon som bare service-rollen kan kalle. */
  const t = typeof b.token === 'string' ? b.token : '';
  const ok = t.length >= 32 && await fetch(`${url}/rest/v1/rpc/check_service_token`, { method: 'POST', headers: { apikey: key, Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_name: 'off_import_token', p_token: t }) }).then(async (r) => r.ok && (await r.json()) === true).catch(() => false);
  if (!ok) return new Response('nei', { status: 403 });
  const q = String(b.q || ''), from = Math.max(1, Number(b.from) || 1), to = Math.min(100, Number(b.to) || from);
  let seen = 0, kept = 0, pages = 0, last = 0;
  for (let page = from; page <= to; page++) {
    const j = await getJson(`https://search.openfoodfacts.org/search?q=${encodeURIComponent(q)}&page_size=100&page=${page}&fields=${FIELDS}`);
    if (!j || !Array.isArray(j.hits)) break;
    last = j.page_count || 0; pages++;
    const rows = j.hits.map(row).filter(Boolean);
    seen += j.hits.length; kept += rows.length;
    const uniq = Object.values(Object.fromEntries(rows.map((r: any) => [r.code, r])));
    if (uniq.length) {
      const r = await fetch(`${url}/rest/v1/off_foods?on_conflict=code`, { method: 'POST', headers: { apikey: key, Authorization: `Bearer ${key}`, 'Content-Type': 'application/json', Prefer: 'resolution=merge-duplicates,return=minimal' }, body: JSON.stringify(uniq) });
      if (!r.ok) return new Response(JSON.stringify({ error: await r.text(), page }), { status: 500 });
    }
    if (page >= last) break;
  }
  await fetch(`${url}/rest/v1/off_import_log`, { method: 'POST', headers: { apikey: key, Authorization: `Bearer ${key}`, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify({ q, from_page: from, to_page: to, pages, seen, kept, page_count: last }) }).catch(() => {});
  return new Response(JSON.stringify({ q, from, to, pages, seen, kept, page_count: last }), { headers: { 'Content-Type': 'application/json' } });
});

