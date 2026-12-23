// Prøver edge-funksjonene i Node (22.18+) med etterlignet Deno og nett. Ingenting sendes ut.   node supabase/test/funksjoner.mjs
import assert from 'node:assert/strict';
let handler = null, kall = [], svar = () => new Response('{}', { status: 404 });
globalThis.Deno = { env: { get: (k) => ({ SUPABASE_URL: 'https://sb.test', SUPABASE_ANON_KEY: 'anon', SUPABASE_SERVICE_ROLE_KEY: 'service', KASSALAPP_KEY: 'k' })[k] }, serve: (f) => { handler = f; } };
globalThis.fetch = async (u, o = {}) => { kall.push([String(u), o]); return svar(String(u), o); };
const J = (o, status = 200) => new Response(JSON.stringify(o), { status });
const post = async (body, auth) => { kall = []; const r = await handler(new Request('https://f.test', { method: 'POST', headers: auth ? { Authorization: 'Bearer ' + auth } : {}, body: JSON.stringify(body) })); return { s: r.status, b: await r.json() }; };
const auth = (o) => (o.headers.Authorization === 'Bearer bruker' ? J({ id: 'u1' }) : J({ msg: 'invalid' }, 401));
let rate = () => J(true);

await import('../functions/food-lookup/index.ts');
svar = (u, o) => u.endsWith('/auth/v1/user') ? auth(o) : u.includes('take_rate') ? rate() : u.includes('kassal.app') ? J({ data: { products: [{ name: 'Test', brand: { x: 1 }, url: 'javascript:alert(1)', image: 'http://x/y.png', nutrition: [{ code: 'energi_kcal', amount: 100 }, { code: 'protein', amount: 10 }, { code: 'karbohydrater', amount: 10 }, { code: 'fett', amount: 2 }] }] } }) : J({ hits: [] });
let r = await post({ ean: '7039610000318' }, 'anon'); assert.equal(r.s, 401); assert.ok(!kall.some(([u]) => /kassal|openfoodfacts/.test(u)), 'anon når ikke kildene');
r = await post({ ean: '7039610000318' }, 'bruker'); assert.equal(r.s, 200); assert.equal(r.b.product.name, 'Test'); assert.equal(r.b.product.source.url, undefined); assert.equal(r.b.product.image, undefined); assert.equal(typeof r.b.product.brand, 'string');
rate = () => J(false); assert.equal((await post({ q: 'melk' }, 'bruker')).s, 429);
rate = () => J({}, 404); assert.equal((await post({ q: 'melk' }, 'bruker')).s, 200); // før migreringen er kjørt
rate = () => J(true); assert.equal((await post({ ean: { a: 1 }, q: ['x'] }, 'bruker')).s, 400);
assert.equal((await post(null, 'bruker')).s, 400);

await import('../functions/push/index.ts');
const { newVapidKeys, b64u } = await import('../functions/push/webpush.ts');
const vapid = await newVapidKeys(), ec = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
const sub = (id, endpoint) => ({ id, user_id: 'u' + id, endpoint, p256dh: P256, auth: b64u(new Uint8Array(16)), prefs: { food: null, weekly: false }, sent: {}, tz: 'Europe/Oslo' });
const P256 = b64u(await crypto.subtle.exportKey('raw', ec.publicKey));
let subs = [sub(1, 'https://web.push.apple.com/a'), sub(2, 'https://169.254.169.254/latest'), sub(3, 'https://web.push.apple.com.ond.no/a')];
svar = (u, o) => u.endsWith('/auth/v1/user') ? auth(o) : u.includes('take_rate') ? rate() : u.includes('check_service_token') ? J(JSON.parse(o.body).p_token === 't'.repeat(32)) : u.includes('push_keys') ? J([vapid]) : u.includes('push_subs') ? (o.method === 'PATCH' ? new Response(null, { status: 204 }) : J(subs))
  : u.includes('rest/v1/docs') ? J([{ data: { draft: { exercises: [{ sets: [{ r: '8' }] }], lastSetAt: Date.now() - 3600000 } } }]) : new Response('hemmelig svar', { status: 500 });
assert.equal((await post({ action: 'test' }, 'anon')).s, 401);
r = await post({ action: 'test' }, 'bruker'); assert.deepEqual(r.b.results, [{ status: 500 }, { status: 400 }, { status: 400 }]);
const ute = kall.map(([u]) => u).filter((u) => !u.startsWith('https://sb.test')); assert.deepEqual(ute, ['https://web.push.apple.com/a'], 'bare varseltjenester får forespørsler');
rate = () => J(false); assert.equal((await post({ action: 'test' }, 'bruker')).s, 429);
assert.equal((await post({ action: 'tick', token: 'feil' })).s, 403);
subs = Array.from({ length: 25 }, (_, i) => sub(i + 1, 'https://web.push.apple.com/' + i));
r = await post({ action: 'tick', token: 't'.repeat(32) }); assert.equal(r.b.sent.length, 25); assert.ok(r.b.sent.every((x) => x.tag === 'draft'), JSON.stringify(r.b.sent[0]));

await import('../functions/off-import/index.ts');
kall = []; const nei = await handler(new Request('https://f.test', { method: 'POST', body: '{}' })); assert.equal(nei.status, 403); assert.equal(kall.length, 0);
console.log('edge-funksjoner: alt ok');
