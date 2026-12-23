/* Personvernerklæring, hjelp og lisenser for Coach. Vises i appen (Innstillinger) og som egne sider
 * (personvern.html, support.html og lisenser.html), som er adressene App Store krever. Hold teksten sann: endres appen, endres denne.
 * Kontaktadresse og navn på ansvarlig fylles inn ETT sted: "kontaktEpost" og "ansvarlig" i kilde/web.config.json. build.js setter dem inn her. */
window.COACH_POLICY = [
  '<h3>Personvernerklæring for Coach</h3><p><i>Sist oppdatert 23. desember 2026</i></p>',
  '<p>Coach er en app for matlogg, trening og fremgang. Her står det hvilke opplysninger appen lagrer, hvorfor, og hvordan du sletter dem.</p>',
  '<h4>Hvem som er ansvarlig</h4><p>@@ANSVARLIG@@ Kontakt: @@KONTAKT@@</p>',
  '<h4>Hva som lagres</h4><ul>',
  '<li><b>Konto:</b> e-postadressen din, passordet i kryptert form, når du samtykket, og tidspunkt, IP-adresse og nettlesertype for innlogginger.</li>',
  '<li><b>Det du selv legger inn:</b> profil (navn hvis du vil, alder, kjønn, høyde, vekt og mål), måltider, matvarer og oppskrifter, kroppsvekt og kroppsmål, treningsøkter, planer, notater og innstillinger.</li>',
  '<li><b>Varsler:</b> slår du på varsler, lagres en varslingsadresse for telefonen, tidssone, nettlesertype og hvilke påminnelser du har valgt. I iPhone-appen lages varslene på telefonen, og ingenting sendes.</li>',
  '<li><b>Feilsøking:</b> de siste 60 hendelsene fra appen: feilmeldinger, trykk på knapper i øktloggen og nettlesertype. De inneholder ikke hva du har spist eller løftet, og nye hendelser skriver over de gamle.</li>',
  '</ul><p>Coach samler ikke inn posisjon, kontakter eller reklame-ID. Appen har ingen reklame og sporer deg ikke på tvers av apper og nettsider.</p>',
  '<h4>Hvorfor vi har lov til det</h4><ul>',
  '<li><b>Mat, vekt, kroppsmål og trening</b> kan si noe om helsen din. De lagres bare fordi du samtykker når du lager bruker (GDPR artikkel 6 nr. 1 a og artikkel 9 nr. 2 a).</li>',
  '<li><b>Konto og varsler</b> trengs for å gi deg tjenesten du har bedt om (artikkel 6 nr. 1 b).</li>',
  '<li><b>Feilsøking og innloggingslogg</b> brukes til å rette feil og holde kontoen trygg (berettiget interesse, artikkel 6 nr. 1 f).</li>',
  '</ul><p>Opplysningene brukes ikke til noe annet. Coach foreslår mål for kalorier og protein, men endrer dem aldri uten at du bekrefter.</p>',
  '<h4>Hvor det lagres, og hvem som behandler det</h4><ul>',
  '<li><b>Supabase</b> driver databasen og innloggingen. Dataene ligger i Frankfurt (EU). Supabase er et amerikansk selskap.</li>',
  '<li><b>Telefonen din</b> har en kopi, så appen virker uten nett. Den slettes når du logger ut.</li>',
  '<li><b>Apple</b>, eller leverandøren av nettleseren din, leverer varslene hvis du slår dem på.</li>',
  '<li><b>GitHub</b> leverer nettsiden og nettversjonen av appen, og ser da IP-adressen din.</li>',
  '</ul><p>Andre brukere kan ikke se dataene dine. Vi som driver Coach, har teknisk tilgang til databasen, og bruker den bare til drift, feilretting eller når du ber om hjelp.</p>',
  '<h4>Søk etter matvarer</h4><p>Når du søker etter mat eller skanner en strekkode, slår Coach opp i sin egen kopi av Matvaretabellen og Open Food Facts. Ved behov sendes søkeordet eller strekkoden videre til Open Food Facts, og strekkoden til Kassalapp. Vi sender ikke med hvem du er. Svarer ikke vår egen server, spør telefonen Open Food Facts direkte, og produktbilder hentes rett fra nettstedet de ligger på. De nettstedene ser da IP-adressen din.</p>',
  '<h4>Kamera og bilder</h4><p>Strekkodeskanning og lesing av næringstabeller skjer på telefonen. Bildene sendes ikke ut av telefonen og lagres ikke.</p>',
  '<h4>Apple Helse (bare iPhone-appen)</h4><p>Av til du slår det på i Innstillinger → Apple Helse. Slår du på «Hent kroppsvekt», leser appen kroppsvekten din fra Apple Helse og lagrer den på Coach-kontoen din. Slår du på «Lagre styrkeøkter», skriver appen start, slutt og type for øktene du lagrer. Ingenting annet leses. Opplysninger fra Apple Helse brukes aldri til reklame, deles ikke med andre og lagres ikke i iCloud av Coach. Du kan når som helst slå det av, og trekke tilbake tilgangen i Helse-appen.</p>',
  '<h4>Deling</h4><p>Opplysningene dine selges ikke og brukes ikke til reklame. De sendes ikke til tjenester for kunstig intelligens. Felles matvarer i appen inneholder ikke opplysninger om deg. Et bilde av økta deles bare når du selv velger det.</p>',
  '<h4>Hvor lenge det lagres</h4><p>Dataene lagres til du sletter dem eller kontoen. Sletter du kontoen, fjernes de fra databasen med en gang. Finnes det sikkerhetskopier hos Supabase, forsvinner dataene derfra når kopiene utløper.</p>',
  '<h4>Dine rettigheter</h4><ul><li><b>Innsyn og kopi:</b> Innstillinger → Eksporter alt gir deg det du har lagt inn, som en fil. Spør oss om resten.</li>',
  '<li><b>Retting:</b> du kan endre det du har lagt inn, direkte i appen.</li>',
  '<li><b>Sletting:</b> Innstillinger → Slett konto fjerner kontoen og alt som hører til den. Du kan også slette bare loggene under Slett data.</li>',
  '<li><b>Trekke samtykket:</b> du kan når som helst trekke det ved å slette kontoen. Det som er gjort før det, er fortsatt lovlig.</li>',
  '<li>Du kan også kontakte oss for å få innsyn, protestere eller be om at bruken begrenses. Vi svarer innen én måned.</li>',
  '<li>Mener du at vi gjør noe galt, kan du klage til <a href="https://www.datatilsynet.no/" target="_blank" rel="noopener">Datatilsynet</a>.</li></ul>',
  '<h4>Aldersgrense</h4><p>Du må ha fylt 14 år for å bruke Coach.</p>',
  '<h4>Endringer</h4><p>Endres erklæringen, oppdateres datoen øverst. Blir endringen viktig for deg, sier vi fra i appen.</p>'
].join('');

/* Støttesiden (support.html, og Innstillinger → Hjelp og kontakt). */
window.COACH_SUPPORT = [
  '<h3>Hjelp og kontakt</h3><p>Får du ikke til noe, eller har du funnet en feil? Skriv til oss, så hjelper vi deg.</p>',
  '<h4>Kontakt</h4><p>@@KONTAKT@@</p><p>Skriv gjerne hvilken telefon du har, og hva du gjorde da det skjedde. Ikke send passordet ditt.</p>',
  '<h4>Jeg får ikke logget inn</h4><p>Skriv inn e-posten din på innloggingssiden og trykk «Glemt passord». Du får en lenke på e-post. Sjekk også søppelposten. Er brukeren ny, må du først trykke på lenken i bekreftelsen.</p>',
  '<h4>Strekkoden blir ikke funnet</h4><p>Ikke alle varer ligger i databasene. Legg inn varen selv: ta bilde av næringstabellen, eller skriv inn tallene fra pakken.</p>',
  '<h4>Tallene på en vare er feil</h4><p>Åpne varen under Matvarer og rett den. Tallene på pakken gjelder alltid foran databasen.</p>',
  '<h4>Kameraet virker ikke</h4><p>Åpne Innstillinger på iPhone, finn Coach og slå på Kamera. Du kan også velge iPhone-kameraet i Coach under Innstillinger → Strekkodeskanner.</p>',
  '<h4>Jeg var uten nett da jeg logget</h4><p>Det du skrev, ligger på telefonen og sendes når du er på nett igjen. Ikke slett appen før det er gjort.</p>',
  '<h4>Hvordan får jeg ut dataene mine?</h4><p>Innstillinger → Eksporter alt lager en fil med det du har lagt inn.</p>',
  '<h4>Hvordan sletter jeg kontoen?</h4><p>Innstillinger → Slett konto. Kontoen og alt i den slettes med en gang, og det kan ikke angres.</p>',
  '<h4>Mål og helse</h4><p>Coach gir generelle råd om mat og trening og erstatter ikke lege eller ernæringsfysiolog. Snakk med lege før du legger om kosten hvis du er gravid, syk, bruker medisiner eller har eller har hatt en spiseforstyrrelse.</p>'
].join('');

/* Kilder og lisenser (lisenser.html, og Innstillinger → Kilder og lisenser). Hele lisenstekstene: assets/tredjepart.txt. */
window.COACH_LICENSES = [
  '<h3>Kilder og lisenser</h3><p>Coach bygger på åpne data og åpen kildekode. Takk til dem som deler.</p>',
  '<h4>3D-figuren</h4><p>Muskelkartet på figuren bygger på <a href="https://github.com/Z-Anatomy/Models-of-human-anatomy" target="_blank" rel="noopener">Z-Anatomy</a> (Gauthier Kervyn m.fl.) og <a href="https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html" target="_blank" rel="noopener">BodyParts3D</a>, © The Database Center for Life Science. Lisens: <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.no" target="_blank" rel="noopener">CC BY-SA 4.0</a>.</p>',
  '<p><b>Endret av Coach:</b> musklene er forenklet, slått sammen til grupper, formet om og lagt på en ny figur. Kroppen og hodet kommer fra MakeHuman (CC0).</p>',
  '<p>Figuren, kroppskartet og bildene av den er også CC BY-SA 4.0. Du kan hente, bruke og endre dem fritt på samme vilkår: <a href="https://andha123.github.io/Coach/ex/3d/figur.bin" target="_blank" rel="noopener">figuren</a> og <a href="https://andha123.github.io/Coach/ex/3d/kropp.bin" target="_blank" rel="noopener">kroppskartet</a>. Vilkårene i App Store begrenser ikke disse rettighetene. Lisensen gjelder figuren, ikke resten av appen.</p>',
  '<h4>Matvarer</h4><ul>',
  '<li><b>Matvaretabellen:</b> <a href="https://www.matvaretabellen.no" target="_blank" rel="noopener">Matvaretabellen 2026</a>, Mattilsynet, under <a href="https://creativecommons.org/licenses/by/4.0/deed.no" target="_blank" rel="noopener">CC BY 4.0</a>. Coach viser et utvalg av tallene, avrundet.</li>',
  '<li><b>Butikkvarer:</b> <a href="https://world.openfoodfacts.org/" target="_blank" rel="noopener">Open Food Facts</a>, under <a href="https://opendatacommons.org/licenses/odbl/1-0/" target="_blank" rel="noopener">Open Database License (ODbL)</a>. Produktbildene er CC BY-SA 3.0. Coach har et utvalg med norske varer, der energitall som ikke stemmer med næringsinnholdet, er regnet ut på nytt. Utvalget er også ODbL, og du kan få en kopi ved å kontakte oss.</li>',
  '<li><b>Strekkoder:</b> noen oppslag går til <a href="https://kassal.app/" target="_blank" rel="noopener">Kassalapp</a>.</li>',
  '<li><b>Restauranter:</b> tall fra kjedenes egne næringstabeller, og anslag der det står. Navnene tilhører kjedene. Coach samarbeider ikke med dem.</li></ul>',
  '<h4>Øvelser og muskler</h4><p>Øvelsesdata bygger på <a href="https://github.com/yuhonas/free-exercise-db" target="_blank" rel="noopener">free-exercise-db</a> (Unlicense). Muskelomrisset bygger på react-native-body-highlighter (MIT).</p>',
  '<h4>Programvare og skrifttyper</h4><p>Supabase JS (MIT), ZXing (Apache 2.0), Tesseract.js med norsk tekstmodell (Apache 2.0) og Capacitor (MIT). Skrifttypene i designene er under SIL Open Font License 1.1: Rajdhani, Black Ops One, Saira Condensed, Bebas Neue, Oswald, Anton, Cinzel, Nunito, Caveat, Patrick Hand, Orbitron og Barlow Condensed.</p>',
  '<p>Tallene kan ha feil. Stemmer de ikke med pakken, gjelder pakken.</p><p><a href="tredjepart.txt" data-lictext>Les lisenstekstene</a></p>'
].join('');
