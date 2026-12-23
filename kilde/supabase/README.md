# Supabase for Coach

Prosjekt-ID: `qihytqjnnlxzpovqtcxq` (EU, Frankfurt). Klienten bruker bare den publiserbare nøkkelen.

## Tabeller (schema public)
| Tabell | Innhold | Tilgang |
|---|---|---|
| `docs` | All brukerdata som JSON-dokumenter (dager, økter, profil, kladd under `meta/draft`) | RLS: bare egne rader (`(select auth.uid()) = user_id`), bare `authenticated` |
| `user_data` | Eldre brukerdata | RLS: bare egne rader, bare `authenticated` |
| `push_subs` | Web push-abonnement per enhet | RLS: bare egne rader, bare `authenticated` |
| `push_keys` | VAPID-nøkler | Bare service-rollen (ingen policyer) |
| `mvt_foods` | Matvaretabellen | Lesing for innloggede |
| `off_foods` | Butikkvarer fra Open Food Facts (~11 000) | Lesing for alle |
| `exercise_art` | Arbeidsliste for nye øvelsestegninger (Canva) | Bare service-rollen |
| `off_import_log` | Logg for OFF-importen | Bare service-rollen |

## Funksjoner i databasen
- `delete_my_account()`: SECURITY DEFINER, `search_path = ''`, sletter `docs`, `push_subs` og `auth.users` for innlogget bruker. Den eldre tabellen `user_data` er **ikke** nevnt i utgaven som kjører nå; om den tømmes, avhenger av om den har `on delete cascade` (kontroller, se under). Migreringen `20261223180000_sikring.sql` sletter den uttrykkelig. Bare `authenticated` kan kalle den.
- `check_service_token(p_name, p_token)`: SECURITY DEFINER, bare `service_role`. Sammenligner mot Vault-hemmelighetene `push_tick_token` og `off_import_token`.
- Søke-RPC-ene for mat er SECURITY INVOKER.

## Edge-funksjoner (`functions/`)
| Funksjon | verify_jwt | Autentisering |
|---|---|---|
| `push` | false | `tick` krever token fra Vault (`push_tick_token`), `test` sjekker brukerens JWT, høyst 5 i minuttet. Sender bare til Apple, Google, Mozilla og Microsoft |
| `off-import` | false | Token fra Vault (`off_import_token`) |
| `food-lookup` | true | Sjekker selv at det er en innlogget bruker (`verify_jwt` slipper også inn den offentlige anon-nøkkelen), høyst 300 oppslag per 10 minutter. Leser `KASSALAPP_KEY` fra hemmelighetene |

Ingen hemmeligheter står i koden. Tokens finnes bare i Vault og leses av databasen selv.

Deploy (Supabase CLI): `supabase functions deploy push --no-verify-jwt` osv., eller via Supabase MCP.

## Planlagte jobber (pg_cron)
- `coach-push-tick` hvert 15. minutt: `net.http_post` til `push` med token hentet fra `vault.decrypted_secrets` (`push_tick_token`).

## Sikkerhetsendringer 20.–21. desember 2026
- Policyene på `push_subs` gjelder bare `authenticated` og bruker `(select auth.uid())`.
- Unødvendige tabellrettigheter for `anon` og `authenticated` er fjernet.
- `delete_my_account` har `search_path = ''`.
- De gamle klartekst-tokenene er ugyldige; nye ligger i Vault.
- Gjenstår (dashbord): slå på «Leaked password protection» under Authentication.

## Migreringer (`migrations/`)
Tabellene ble laget rett i dashbordet, så mappen har ikke hele oppsettet, bare endringer fra 23. desember 2026.

`20261223180000_sikring.sql` er **ikke kjørt**. Forklaringen står øverst i filen. Slik gjør du:
1. Ta en sikkerhetskopi (Database → Backups).
2. Se om `user_data` tømmes ved sletting i dag: `select conrelid::regclass, confdeltype from pg_constraint where contype = 'f' and confrelid = 'auth.users'::regclass;` (`c` = slettes sammen med kontoen).
3. Kjør hele filen i SQL Editor. Den er én transaksjon: feiler noe, endres ingenting.
4. Legg ut edge-funksjonene `food-lookup` og `push` på nytt. De virker også før migreringen, men da uten grense for antall kall.
5. Prøv med en testkonto: logg mat på to enheter, og slett kontoen.

Følge å vite om: sletter du noe på én enhet, forsvinner det på den andre når appen åpnes igjen, ikke i samme sekund.

Tester uten nett: `node supabase/test/migrering.mjs` (krever PGlite, se toppen av filen) og `node supabase/test/funksjoner.mjs` (Node 22.18+).
