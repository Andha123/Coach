// Prøver migreringene i en lokal Postgres (PGlite, Apache-2.0), med en etterligning av Supabase sine roller og auth.uid().
//   npm i --prefix /tmp/pg @electric-sql/pglite && PGLITE=/tmp/pg/node_modules/@electric-sql/pglite/dist/index.js node supabase/test/migrering.mjs
import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const { PGlite } = await import(process.env.PGLITE ? pathToFileURL(process.env.PGLITE).href : '@electric-sql/pglite');
const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), '../migrations'), db = new PGlite();
const A = '00000000-0000-4000-8000-00000000000a', B = '00000000-0000-4000-8000-00000000000b';
await db.exec(`create role anon; create role authenticated; create role service_role bypassrls;
  create schema auth; create table auth.users (id uuid primary key); grant usage on schema auth to anon, authenticated, service_role;
  create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('test.uid', true), '')::uuid $$;
  create table public.docs (user_id uuid not null default auth.uid(), col text not null, id text not null, data jsonb, updated_at timestamptz default now(), primary key (user_id, col, id));
  create table public.user_data (user_id uuid primary key, data jsonb);
  create table public.push_subs (id bigserial primary key, user_id uuid not null default auth.uid(), endpoint text unique not null, p256dh text, auth text);
  alter table docs enable row level security; alter table push_subs enable row level security; alter table user_data enable row level security;
  create policy for_vid on docs for all using (true) with check (true); create policy egne on push_subs for all using (auth.uid() = user_id);
  grant all on docs, push_subs, user_data to anon, authenticated, service_role; grant usage on all sequences in schema public to authenticated;
  create publication supabase_realtime for table docs;
  insert into auth.users values ('${A}'), ('${B}'); insert into docs values ('${A}','days','d','{"v":1}'), ('${B}','days','d','{"v":2}'), ('${B}','products','p','{}'); insert into user_data values ('${A}','{}');`);
const som = async (rolle, uid, sql) => { await db.exec(`select set_config('test.uid', '${uid || ''}', false); set role ${rolle}`); try { return (await db.query(sql)).rows; } finally { await db.exec('reset role'); } };
assert.equal((await som('authenticated', A, 'select * from docs')).length, 3); // den vide regelen åpner alt før migreringen
const filer = fs.readdirSync(dir).filter((f) => f.endsWith('.sql')).sort();
for (let i = 0; i < 2; i++) for (const f of filer) await db.exec(fs.readFileSync(path.join(dir, f), 'utf8')); // to ganger: skal tåle det
const nei = (p, re) => assert.rejects(p, re);
assert.equal((await som('authenticated', A, 'select * from docs')).length, 1);
assert.equal((await som('authenticated', A, "update docs set data = '{}' where col = 'products' returning id")).length, 0);
await nei(som('authenticated', A, `insert into docs values ('${B}','days','e','{}')`), /row-level security/);
await nei(som('anon', '', 'select * from docs'), /permission denied/);
await nei(som('authenticated', A, "insert into docs (col, id, data) values ('days','stor', to_jsonb((select string_agg(md5(i::text), '') from generate_series(1, 90000) i)))"), /docs_grenser/);
await som('authenticated', A, "insert into docs (col, id, data) values ('days','2026-12-23','{}') on conflict (user_id, col, id) do nothing");
await nei(som('authenticated', A, "insert into push_subs (endpoint) values ('https://127.0.0.1/x')"), /push_subs_adresse/);
await nei(som('authenticated', A, "insert into push_subs (endpoint) values ('https://web.push.apple.com.ond.no/x')"), /push_subs_adresse/);
await som('authenticated', A, "insert into push_subs (endpoint) values ('https://web.push.apple.com/abc')");
await nei(som('authenticated', A, `select public.take_rate('${A}','x',2,3600)`), /permission denied/);
const tatt = []; for (let i = 0; i < 3; i++) tatt.push((await som('service_role', '', `select public.take_rate('${A}','x',2,3600) ok`))[0].ok);
assert.deepEqual(tatt, [true, true, false]);
await nei(som('anon', '', 'select public.delete_my_account()'), /permission denied/);
await som('authenticated', A, 'select public.delete_my_account()');
for (const t of ['docs', 'user_data', 'push_subs', 'rate_use']) assert.equal((await db.query(`select * from ${t} where user_id = '${A}'`)).rows.length, 0, t);
assert.equal((await db.query('select * from auth.users')).rows.length, 1); assert.equal((await db.query('select * from docs')).rows.length, 2);
await nei(som('authenticated', A, "insert into docs (col, id, data) values ('meta','draft','{}')"), /_eier_fk/); // en annen enhet kan ikke skrive data tilbake
assert.deepEqual((await db.query("select pubinsert, pubupdate, pubdelete from pg_publication")).rows[0], { pubinsert: true, pubupdate: true, pubdelete: false });
console.log('migreringer: alt ok (' + filer.length + ' fil)');
