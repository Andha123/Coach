# Demokonto til Apple

Eieren lager kontoen og velger passordet selv. Passordet skal aldri inn i repoet eller i en chat.

1. Lag en ny bruker i Coach med en egen adresse, og bekreft den fra e-posten.
2. Lag eksempeldataene: `node appstore/demodata.js --sql > appstore/demo.sql` (filen tas ikke med i git).
3. Bytt ut `DEMO_EPOST` i filen med adressen, og kjør den i Supabase → SQL Editor. Den stopper hvis kontoen ikke finnes, eller hvis den har andre økter, matvarer eller oppskrifter enn eksemplene. Bruk den aldri på en ekte konto.
4. Logg inn i appen og se over: mat i dag, vekt, økter og muskelkart.
5. Skriv adressen og passordet i App Store Connect under «Sign-in required».

**Rett før innsending:** kjør punkt 2 og 3 på nytt. Datoene regnes fra dagen du lager filen, og ellers er «I dag» tom når Apple ser på appen.
**Etter hver gjennomgang:** prøv innloggingen. Apple kan ha testet «Slett konto», og da må kontoen lages på nytt.

Innhold: 13 dager med mat, 24 økter over åtte uker, ni veiinger og 15 matvarer uten merkenavn. Alt er oppdiktet. SQL-en er prøvd mot en lokal Postgres 16 med samme tabellfelt, ikke mot Supabase.
