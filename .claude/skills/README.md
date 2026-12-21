# Prosjektskills for Coach

Claude Code laster skillene i denne mappen automatisk når repoet åpnes. De er brukt til å forbedre Coach i desember 2026. Alle er MIT-lisensiert; hver mappe har kildeprosjektets `LICENSE`. Skillene er fagstoff: de kjører ikke noe av seg selv, og eksemplene med `npx playwright` gjelder lokale testsider.

| Skill | Kilde | Lisens | Når den brukes i Coach |
|---|---|---|---|
| design-polish-17 | Skrevet for Coach (17 «Design Polish Tips») | – | Finpuss før publisering: farger, linjer, fokus, svh, meta-tagger |
| app-store-approval | https://github.com/artbyjazi/app-store-approval | MIT | Før innsending til App Store; skann iOS-skallet (`scripts/run_all.sh <ios-mappe>`) |
| security-review | https://github.com/affaan-m/ECC | MIT | Endringer i innlogging, Supabase (RLS, RPC, edge functions), CSP, hemmeligheter |
| accessibility | https://github.com/affaan-m/ECC | MIT | Kontrast i alle temaer, fokus i ark/sider, skjermleser, trykkflater |
| design-system | https://github.com/affaan-m/ECC | MIT | Visuell revisjon (10 dimensjoner) og sjekk for «AI-slop» |
| e2e-testing | https://github.com/affaan-m/ECC | MIT | Playwright-tester av hele flyter |
| ai-regression-testing | https://github.com/affaan-m/ECC | MIT | Regresjonstester for kode skrevet av AI |
| emil-design-eng | https://github.com/emilkowalski/skills | MIT | Grunnfilosofi for detaljer og bevegelse |
| review-animations | https://github.com/emilkowalski/skills | MIT | Gjennomgang av animasjoner (easing, varighet, transform-origin) |
| animation-performance | https://github.com/emilkowalski/skills | MIT | Hakking: hold animasjoner på compositor, unngå layout |
| mobile-native | https://github.com/emilkowalski/skills | MIT | iPhone-følelse: tap, hover, input-zoom, safe areas |
| gestures | https://github.com/emilkowalski/skills | MIT | Ark og sveip som følger fingeren 1:1 |
| interrupt-ui | https://github.com/emilkowalski/skills | MIT | At animasjoner kan avbrytes uten hopp |
| break-ui | https://github.com/emilkowalski/skills | MIT | Verste-fall-data (lange navn, enorme tall) |
| fix-layout-shift | https://github.com/emilkowalski/skills | MIT | Hopp i layout ved lasting og trykk |
| find-animation-opportunities | https://github.com/emilkowalski/skills | MIT | Steder der bevegelse faktisk hjelper |
| 60fps-animation | https://github.com/iart-ai/web-animation-skills | MIT | Jevne overganger: bare transform/opacity, FLIP |
| glassmorphism | https://github.com/iart-ai/web-animation-skills | MIT | Glass-effekter som ikke hakker |
| accessible-animation | https://github.com/iart-ai/web-animation-skills | MIT | prefers-reduced-motion |
| micro-interaction | https://github.com/iart-ai/web-animation-skills | MIT | Trykk, brytere, små tilbakemeldinger |
| persona-ux-test | https://github.com/Ericwong5021/persona-ux-test | MIT | Blindtest med testpersoner (som i TESTRAPPORT-2026-12) |
| ux-audit | https://github.com/VladPolyakov-art/ux-audit | MIT | Nielsens 10 heuristikker + kognitiv gjennomgang |

Merknader ved gjennomlesing (ingen skjulte instruksjoner funnet):
- Flere skills viser `npx playwright screenshot` mot lokale filer, og security-review viser kodeeksempler med `fetch('/api/...')`. Det er eksempler, ikke noe som kjøres automatisk.
- `persona-ux-test/agents/openai.yaml` er oppsett for et annet agentverktøy og brukes ikke av Claude Code.
- `app-store-approval/scripts/` er lokale skannskript (bash/grep) uten nettverkskall.
