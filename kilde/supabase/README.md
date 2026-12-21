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
- `delete_my_account()`: SECURITY DEFINER, `search_path = ''`, sletter `docs`, `push_subs` og `auth.users` for innlogget bruker. Bare `authenticated` kan kalle den.
- `check_service_token(p_name, p_token)`: SECURITY DEFINER, bare `service_role`. Sammenligner mot Vault-hemmelighetene `push_tick_token` og `off_import_token`.
- Søke-RPC-ene for mat er SECURITY INVOKER.

## Edge-funksjoner (`functions/`)
| Funksjon | verify_jwt | Autentisering |
|---|---|---|
| `push` | false | `tick` krever token fra Vault (`push_tick_token`), `test` sjekker brukerens JWT |
| `off-import` | false | Token fra Vault (`off_import_token`) |
| `food-lookup` | true | Brukerens JWT. Leser `KASSALAPP_KEY` fra hemmelighetene |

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
