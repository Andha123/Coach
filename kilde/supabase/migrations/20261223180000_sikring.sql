-- Sikring av databasen til Coach. IKKE KJØRT. Se README.md («Migreringer») før du kjører den.
-- Kan kjøres flere ganger. Testet mot en lokal Postgres med test/migrering.mjs, ikke mot den ekte databasen.
--
-- Hva og hvorfor:
--  1. En ekstra, «restriktiv» radregel på brukertabellene. Vanlige regler legges sammen med ELLER, så én for vid regel åpner alt.
--     En restriktiv regel gjelder i tillegg til de andre: ingen kan se eller endre andres rader, uansett hva som finnes fra før.
--  2. Raden må ha en eier som finnes, og slettes sammen med kontoen. Ellers kan en annen enhet skrive data tilbake
--     i inntil en time etter at kontoen er slettet (innloggingen dens er fortsatt gyldig).
--  3. Grenser for størrelse, så én bruker ikke kan fylle databasen med ett enormt dokument.
--  4. Varseladresser må høre til Apple, Google, Mozilla eller Microsoft. Funksjonen «push» sender til adressen brukeren
--     har lagret, og kunne ellers brukes til å sende forespørsler til hvilken som helst server.
--  5. delete_my_account sletter også den eldre tabellen user_data.
--  6. Teller for hvor ofte en bruker kan kalle funksjonene (food-lookup og push).
--  7. Sanntid sender ikke lenger slettinger. Supabase kan ikke bruke radregler på dem, så alle innloggede kunne se
--     bruker-id, samling og dokument-id (f.eks. navn på en egen matvare) når noen slettet noe.
--     Følge: en sletting på én enhet vises på den andre når appen åpnes igjen, ikke i samme sekund.

begin;

-- 1. Radregler
do $$
declare t text;
begin
  foreach t in array array['docs', 'user_data', 'push_subs'] loop
    if to_regclass('public.' || t) is null then continue; end if;
    if not exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = t and column_name = 'user_id') then
      raise exception 'Tabellen % mangler kolonnen user_id', t;
    end if;
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon', t);
    execute format('drop policy if exists bare_egne_rader on public.%I', t);
    execute format('create policy bare_egne_rader on public.%I as restrictive for all to public
      using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id)', t);
    -- 2. Eieren må finnes. NOT VALID: gamle rader kontrolleres ikke, nye gjør det.
    if not exists (select 1 from pg_constraint where conrelid = ('public.' || t)::regclass and contype = 'f'
                   and confrelid = 'auth.users'::regclass and confdeltype = 'c') then
      execute format('alter table public.%I add constraint %I foreign key (user_id) references auth.users (id) on delete cascade not valid', t, t || '_eier_fk');
    end if;
  end loop;
end $$;

-- 3. Størrelse
alter table public.docs drop constraint if exists docs_grenser;
alter table public.docs add constraint docs_grenser check (
  col ~ '^[a-z_]{1,32}$' and length(id) between 1 and 200 and pg_column_size(data) < 2000000) not valid;

-- 4. Varseladresser
alter table public.push_subs drop constraint if exists push_subs_adresse;
alter table public.push_subs add constraint push_subs_adresse check (
  length(endpoint) < 1200 and
  endpoint ~ '^https://(web\.push\.apple\.com|fcm\.googleapis\.com|updates\.push\.services\.mozilla\.com|[a-z0-9-]+\.notify\.windows\.com)/') not valid;

-- 6. Teller per bruker (bare service-rollen)
create table if not exists public.rate_use (
  user_id uuid not null references auth.users (id) on delete cascade,
  name text not null, win bigint not null, n integer not null default 1,
  primary key (user_id, name));
alter table public.rate_use enable row level security;
revoke all on public.rate_use from anon, authenticated;

-- Sann så lenge brukeren har brukt opp høyst p_max kall i dette tidsrommet.
create or replace function public.take_rate(p_user uuid, p_name text, p_max integer, p_secs integer) returns boolean
language sql security definer set search_path = '' as $$
  insert into public.rate_use as r (user_id, name, win, n)
  values (p_user, p_name, floor(extract(epoch from now()) / p_secs)::bigint, 1)
  on conflict (user_id, name) do update set n = case when r.win = excluded.win then r.n + 1 else 1 end, win = excluded.win
  returning n <= p_max;
$$;
revoke all on function public.take_rate(uuid, text, integer, integer) from public, anon, authenticated;
grant execute on function public.take_rate(uuid, text, integer, integer) to service_role;

-- 5. Slett konto
create or replace function public.delete_my_account() returns void
language plpgsql security definer set search_path = '' as $$
declare u uuid := (select auth.uid());
begin
  if u is null then raise exception 'Ikke innlogget' using errcode = '42501'; end if;
  delete from public.docs where user_id = u;
  delete from public.push_subs where user_id = u;
  if to_regclass('public.user_data') is not null then execute 'delete from public.user_data where user_id = $1' using u; end if;
  delete from auth.users where id = u;
end $$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- 7. Sanntid uten slettinger
do $$ begin
  if exists (select 1 from pg_publication where pubname = 'supabase_realtime') then
    execute 'alter publication supabase_realtime set (publish = ''insert, update'')';
  end if;
end $$;

commit;

-- Kontroll etterpå (skal gi 0 rader): brukertabeller uten radregler
-- select relname from pg_class where relnamespace = 'public'::regnamespace and relkind = 'r' and not relrowsecurity;
