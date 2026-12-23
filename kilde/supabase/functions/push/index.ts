// Pushvarsler for Coach. Kalles av appen (offentlig nøkkel, testvarsel) og av en tidsplan i databasen hvert kvarter (påminnelser).
// @ts-nocheck
import { newVapidKeys, sendPush } from './webpush.ts';
const URL0 = Deno.env.get('SUPABASE_URL')!, KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const H = { apikey: KEY, Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json' };
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...cors, 'Content-Type': 'application/json' } });
/* Token for kvartersjobben ligger bare i Vault; sjekkes via en funksjon som bare service-rollen kan kalle. */
async function tokenOk(t) {
  if (typeof t !== 'string' || t.length < 32) return false;
  const r = await fetch(URL0 + '/rest/v1/rpc/check_service_token', { method: 'POST', headers: { apikey: KEY, Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_name: 'push_tick_token', p_token: t }) });
  return r.ok && (await r.json()) === true;
}
async function rest(path, init = {}) { const r = await fetch(URL0 + '/rest/v1/' + path, { ...init, headers: { ...H, ...(init.headers || {}) } }); if (!r.ok) throw new Error(path + ': ' + r.status + ' ' + (await r.text()).slice(0, 200)); const t = await r.text(); return t ? JSON.parse(t) : null; }
let KEYS = null;
async function keys() {
  if (KEYS) return KEYS;
  const got = await rest('push_keys?id=eq.1&select=pub,priv');
  if (got && got[0]) return (KEYS = got[0]);
  const k = await newVapidKeys();
  await rest('push_keys?on_conflict=id', { method: 'POST', headers: { Prefer: 'resolution=ignore-duplicates,return=minimal' }, body: JSON.stringify({ id: 1, pub: k.pub, priv: k.priv }) });
  const again = await rest('push_keys?id=eq.1&select=pub,priv');
  return (KEYS = again[0]);
}
async function userOf(req) {
  const a = req.headers.get('Authorization') || '';
  const r = await fetch(URL0 + '/auth/v1/user', { headers: { apikey: KEY, Authorization: a } });
  if (!r.ok) return null; const u = await r.json(); return u && u.id ? u : null;
}
/* Bare varseltjenestene til Apple, Google, Mozilla og Microsoft. Adressen kommer fra brukeren, og uten denne sjekken kunne
 * funksjonen brukes til å sende forespørsler til en hvilken som helst server og lese svaret. */
function pushHost(endpoint) {
  try { const u = new URL(endpoint); return u.protocol === 'https:' && !u.port && !u.username && /^(web\.push\.apple\.com|fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com|[a-z0-9-]+\.notify\.windows\.com)$/.test(u.hostname); } catch { return false; }
}
async function allowed(user, max, secs) {
  const r = await fetch(URL0 + '/rest/v1/rpc/take_rate', { method: 'POST', headers: H, body: JSON.stringify({ p_user: user, p_name: 'push-test', p_max: max, p_secs: secs }) }).catch(() => null);
  if (!r || !r.ok) { console.error('take_rate svarte ikke', r && r.status); return true; }
  return (await r.json().catch(() => true)) !== false;
}
async function deliver(sub, msg) {
  if (!pushHost(sub.endpoint)) return { status: 400, text: '' };
  const r = await sendPush(sub, msg, await keys(), { topic: msg.tag, urgency: msg.urgent ? 'high' : 'normal' });
  if (r.status === 404 || r.status === 410) await rest('push_subs?id=eq.' + sub.id, { method: 'DELETE' });
  return r;
}
function local(tz) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: tz || 'Europe/Oslo', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', weekday: 'short', hourCycle: 'h23' }).formatToParts(new Date()).map((x) => [x.type, x.value]));
  return { date: p.year + '-' + p.month + '-' + p.day, min: Number(p.hour) * 60 + Number(p.minute), wd: p.weekday };
}
const toMin = (s) => { const m = /^(\d{1,2}):(\d{2})$/.exec(String(s || '')); return m ? Number(m[1]) * 60 + Number(m[2]) : null; };
function addDays(d, n) { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); }
const enc = encodeURIComponent;
async function doc(uid, col, id) { const r = await rest('docs?user_id=eq.' + uid + '&col=eq.' + col + '&id=eq.' + enc(id) + '&select=data'); return r && r[0] ? r[0].data : null; }
function draftSets(d) { let n = 0; ((d && d.exercises) || []).forEach((e) => (e.sets || []).forEach((s) => { if (String(s.r || '').trim() !== '') n++; })); return n; }
async function tick() {
  const subs = await rest('push_subs?select=*');
  const out = [], queue = [...(subs || [])];
  /* Ti om gangen, så én treg telefon ikke holder igjen varslene til alle andre. */
  await Promise.all(Array.from({ length: 10 }, async () => { while (queue.length) await one(queue.shift(), out); }));
  return out;
}
async function one(s, out) {
  {
    const L = local(s.tz), prefs = s.prefs || {}, sent = { ...(s.sent || {}) }, msgs = [];
    try {
      if (prefs.draft !== false) {
        const raw = await doc(s.user_id, 'meta', 'draft'), d = raw && raw.draft ? raw.draft : raw, n = draftSets(d), at = d && (d.lastSetAt || d.updatedAt);
        const t = typeof at === 'number' ? at : at ? Date.parse(at) : NaN;
        if (n > 0 && !d.editId && isFinite(t) && Date.now() - t > 35 * 60000 && Date.now() - t < 12 * 3600000 && sent.draft !== String(at)) {
          msgs.push({ title: 'Økta di er ikke lagret', body: (d.title || d.split || 'Styrkeøkt') + ' · ' + n + ' sett. Trykk her, så lagres den.', url: './#trening', tag: 'draft', urgent: true });
          sent.draft = String(at);
        }
      }
      const fm = toMin(prefs.food);
      if (fm !== null && L.min >= fm && L.min < fm + 180 && sent.food !== L.date) {
        const day = await doc(s.user_id, 'days', L.date);
        const items = ((day && day.meals) || []).reduce((a, m) => a + ((m.items || []).length), 0);
        if (!items) msgs.push({ title: 'Ingen mat logget i dag', body: 'Et halvt minutt nå holder kaloriene og proteinet riktige.', url: './#idag', tag: 'food' });
        sent.food = L.date;
      }
      if (prefs.weekly !== false && L.wd === 'Sun' && L.min >= 19 * 60 && L.min < 22 * 60 && sent.weekly !== L.date) {
        const from = addDays(L.date, -6);
        const ws = await rest('docs?user_id=eq.' + s.user_id + '&col=eq.workouts&select=data->>date,data->>type');
        const ds = await rest('docs?user_id=eq.' + s.user_id + '&col=eq.days&id=gte.' + from + '&id=lte.' + L.date + '&select=id,data->meals');
        const nW = (ws || []).filter((w) => w.date >= from && w.date <= L.date).length;
        const nD = (ds || []).filter((d) => (d.meals || []).some((m) => (m.items || []).length)).length;
        msgs.push({ title: 'Uka di', body: nW + (nW === 1 ? ' økt' : ' økter') + ' og mat logget ' + nD + ' av 7 dager. Se fremgangen i appen.', url: './#fremgang', tag: 'weekly' });
        sent.weekly = L.date;
      }
      for (const m of msgs) out.push({ id: s.id, tag: m.tag, ...(await deliver(s, m)) });
      if (JSON.stringify(sent) !== JSON.stringify(s.sent || {})) await rest('push_subs?id=eq.' + s.id, { method: 'PATCH', body: JSON.stringify({ sent }) });
    } catch (e) { out.push({ id: s.id, error: String(e).slice(0, 200) }); }
  }
}
Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  let b = {}; try { b = await req.json(); } catch { /* tom */ }
  try {
    if (b.action === 'pub') return json({ key: (await keys()).pub });
    if (b.action === 'tick') { if (!(await tokenOk(b.token))) return json({ error: 'nei' }, 403); return json({ sent: await tick() }); }
    if (b.action === 'test') {
      const u = await userOf(req); if (!u) return json({ error: 'Ikke innlogget' }, 401);
      if (!(await allowed(u.id, 5, 60))) return json({ error: 'Vent et minutt før du sender flere.' }, 429);
      const subs = await rest('push_subs?user_id=eq.' + u.id + '&select=*&order=updated_at.desc&limit=10');
      if (!subs || !subs.length) return json({ error: 'Ingen enheter har slått på varsler' }, 404);
      const res = []; for (const s of subs) res.push(await deliver(s, { title: 'Coach', body: 'Varsler virker. Du får påminnelser her.', url: './', tag: 'test' }));
      return json({ results: res.map((x) => ({ status: x.status })) });
    }
    return json({ error: 'ukjent handling' }, 400);
  } catch (e) { console.error(e); return json({ error: 'Noe gikk galt. Prøv igjen om litt.' }, 500); }
});
