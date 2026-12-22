# Øvelsesanimasjoner til Coach – oppskrift
Du skriver bevegelser (posisjoner i Python) for en ferdig 3D-figur. Figur, lys, stil og motor er LÅST. Endre aldri filer utenfor din egen fil `ov/<gruppe>.py`. Mangler du utstyr: lag en liten hjelpefunksjon i din egen fil med Kit sine primitiver (cyl, box, ball, tube, plate …).

Les først: `lib.py` (alt utstyr og hjelpere), `bake.py` klassen Kit, og `ov/eksempel.py` (9 godkjente øvelser – kopier mønstrene derfra).

## Koordinater (meter)
x = figurens venstre (+), y = bakover (+), **figuren ser mot -y**, z = opp, gulv = 0. Figuren er 1,75 m.
Stående mål: hofteledd (±.11, 0, .945), kne z=.515, ankel z=.075 (fot flatt på gulvet: `at` z=.075), skulderledd (±.205,-.02,1.40), albue→skulder .257, håndledd→albue .262, hånda ca. .08 til. Lår .43, legg .44. Hode ca. z=1.60. Rekkevidde fra skulder til grep er maks ca. .59.
## En øvelse
```python
from lib import *
@ex('Nøyaktig navn fra lista', dict(bryst=1,triceps=.6), az=40, el=7, r=[1.5,.25,1.0,.35], th=.35)
def _(k,t):   # t 0→1. t=0 er STARTSTILLING, t=1 er andre ytterpunkt
    ... tegn utstyr med k. ...
    return dict(pelvis=[x,y,z], pitch=grader, spine=[bøy,side,vri], neck=grader, hands={...}, feet={...})
```
- `pitch` = overkropp+bekken, + er forover (90 = magen ned/planke, -90 = ligger på ryggen, hodet mot +y). `yaw` (rundt z), `roll` (sidelengs) finnes også. `spine=[fleksjon forover, sidebøy, rotasjon]` fordeles over ryggen. `neck` + = nikk ned.
- hender: `dict(at=grepets midtpunkt, axis=rørets retning mot TOMMELEN, pole=hvor albuen peker, hand=omtrentlig fingerretning/underarm)`. Overgrep på stang foran/over: axis=[-s,0,0]; undergrep: axis=[s,0,0] (s=+1 venstre, -1 høyre). Flat hånd: `flat(pos,palm=,hand=,pole=)`. Bruk `grep(...)`.
- føtter: `dict(at=ankel, toe=tåretning, sole=retning sålen peker (0,0,-1), pole=hvor kneet peker, ball=grader tåbøy)`.
- Utstyret skal ha LIKT ANTALL deler i alle faser (ingen if på t som fjerner deler).
- Fest ting til kroppen med `lok(pelvis,pitch,[x,y,z])` der p er målt fra hoftesenteret i stående stilling (skulder = z .455, øvre traps/stang på rygg = [0,.085,.505], front rack = [0,-.12,.47]).
- `r=[tid 0→1, stopp, tid 1→0, stopp]`. Senking er rolig (1.4–1.8 s), løft raskere (.9–1.1). Går 0→1 oppover (curl, sidehev), bruk f.eks. r=[1.0,.3,1.5,.25]. Statiske øvelser: en ørliten bevegelse (pust, 1 cm) og r=[2,.2,2,.2].
- Bevegelsen skal være sammenhengende i t; bruk `mix(a,b,t)`, sin/cos-buer, og delfaser med np.interp for sammensatte løft (rykk, støt, burpee, turkish get-up): t 0→1 er hele løftet, 1→0 spilles baklengs. K er 9 prøver, så maks 3–4 delfaser.
- `th` = fasen (0–1) der øvelsen er lettest å kjenne igjen på et lite bilde.
- `az`: 0 = rett forfra, 40 = skrått forfra (standard), 90 = fra siden, 140–215 = bakfra (ryggøvelser). Velg vinkelen der bevegelsen og musklene synes best. `el` 5–15.
## Muskelnavn
bryst fdelt sdelt bdelt trapes ovrerygg lats korsrygg biceps triceps underarm mage skraa sete sete2(sidesete) forside innside sart bakside legg skinne hals. Hovedmuskel = 1, hjelpemuskler .3–.6. Høyst 5.
## Arbeidsmåte
1. Les lista `ov/liste_<gruppe>.txt`. ALLE navn skal ha en bevegelse, skrevet nøyaktig likt.
2. Skriv parametriske familier (f.eks. én benkpress-funksjon med vinkel, grepbredde, utstyr) og registrer varianter i løkker: `ex(navn,m,...)(lambda k,t,a=...: benk(k,t,...))`. Men øvelser som faktisk er ulike skal se ulike ut: riktig utstyr (kabel, strikk, kjetting, smith, kettlebell, ball …), riktig grep, én arm når det er én arm.
3. Kjør `cd /home/claude/m3 && python3 kjor.py <gruppe> "Navn" "Navn"` (gi navn, 6–12 om gangen). Den melder «når ikke fram» (hånd/fot treffer ikke grepet – SKAL rettes til under .02) og «under gulvet», og lager bildeark `/tmp/<gruppe>_<n>.png` som du SER på med Read. Kolonner: fase 0, .5, 1, så fra siden fase 0 og 1.
4. Se kritisk som en styrketrener: Riktig øvelse? Riktig start og slutt? Naturlige ledd (ingen knær/albuer feil vei)? Går stang, manualer, kabler eller apparat gjennom kropp/hode/benk? Ligger ryggen på puta (overkropp ca. .115 fra ryggflate til hoftesenter)? Fot på gulvet? Rett opp og kjør på nytt til det er riktig. Ta alle ark, ikke stikkprøver.
5. Avslutt med full kjøring uten navn og med `-nobilde` slik at `ov/ut_<gruppe>.json` har alle øvelsene.
Maskinen har bare 2 kjerner og deles med andre: ikke kjør flere prosesser samtidig, ikke start egne servere (http://localhost:8860 kjører). Ikke bruk internett. Du skal ikke publisere eller committe noe.
Svar til slutt kort: antall ferdige av antall i lista, øvelser du er usikker på, og om noe i lib/bake bør rettes.

## RETTET kl. 17.15 (gjelder alle)
Håndflaten var speilvendt i motoren; det er nå rettet i fig.py. `axis` peker fortsatt mot tommelen, men håndleddet ligger nå på riktig side av stanga (ca. 6 cm flyttet), og `palm` er retningen håndflaten vender. Kjør og se over alt du laget før dette på nytt. Kompenserte du for feilen med omvendte akser: ta det bort. Biceps curl i eksempel.py er rettet (supinert på toppen = axis (+s,0,0)).

## Regler etter gjennomgangen til Andreas (22. desember)
- Full bevegelse: strake armer i ytterstilling, stang/manualer helt ned til brystet i benkpress. `bake.strekk`/`bake.dybde` gjør dette automatisk; `strak.py` styrer hvilke øvelser det gjelder.
- Hender som møtes, møtes på midten og krysser aldri. Tommelen ligger rundt grepet (`tommel.json`).
- Kabler og strikk går aldri gjennom armer, bein eller kropp: kjør `sjekk_kabel.py`.
- Se også på mellomstillingene, ikke bare start og slutt.
