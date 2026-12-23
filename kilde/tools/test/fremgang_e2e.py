"""Dagsskifte, årsskifte (julepynten ned), innlogging, kilder, oppstart og skjermleser-/tastaturbruk av kalender og velgere.
Krever mk.py --siste 0 og en testserver (PORT eller URL). Uten argument kjøres alle; ellers navn på testene."""
import asyncio, datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zoneinfo import ZoneInfo
from playwright.async_api import async_playwright
from sider_e2e import App, onboarding
from tilgjengelig import UTLOGGET
from common import URL, launch_args

AAR = dt.date.today().year if dt.date.today().month > 1 else dt.date.today().year - 1
def oslo(*a): return dt.datetime(*a, tzinfo=ZoneInfo('Europe/Oslo'))

class Klokke(App):
    """Appen startet på et valgt tidspunkt, med klokka under testens kontroll."""
    async def paa(s, tid, init='', ny=False):
        s.b = await s.p.chromium.launch(**launch_args())
        s.c = await s.b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, bypass_csp=True, locale='nb-NO', timezone_id='Europe/Oslo')
        await s.c.add_init_script("localStorage.setItem('coach.xmasHello.%d','1');" % tid.year + init)
        s.pg = await s.c.new_page(); s.feil = []; s.pg.on('pageerror', lambda e: s.feil.append(str(e)))
        await s.pg.clock.install(time=tid); await s.pg.goto(URL); await s.pg.wait_for_selector('#v-idag .datenav', timeout=40000); await s.w(1500); return s

JUL = "['data-xmas','data-xhat','data-xlights','data-xsnow','data-xdeco','data-xpile'].filter(x=>document.documentElement.hasAttribute(x)).join()"
PYNT = "[...document.querySelectorAll('#xsnow,.xlights,.xhat,.xdeco,.xcap,#xpile')].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().height>0).length"

async def aarsskifte(a):
    """Appen står åpen over midnatt 31. desember, uten å bli lukket eller lagt i bakgrunnen."""
    await a.paa(oslo(AAR, 12, 31, 23, 58))
    yield 'pynten er oppe 31. desember', await a.ev(PYNT) > 0 and 'data-xmas' in await a.ev(JUL)
    await a.pg.clock.fast_forward('03:00'); await a.w(1500)
    t = await a.ev("document.querySelector('#tbsub').innerText"); yield 'toppen viser ny dato: ' + t, '1. januar' in t
    d = await a.ev("document.querySelector('#v-idag .datenav').innerText.replace(/\\s+/g,' ')"); yield 'I dag er den nye dagen: ' + d, '1. januar %d' % (AAR + 1) in d and 'I dag' in d
    yield 'pynten er nede: [%s]' % await a.ev(JUL), not await a.ev(JUL) and await a.ev(PYNT) == 0

async def januar(a):
    """Ny start 1. januar: ingen pynt, ingen julehilsen, og Fremgang teller uke 53 og nytt år riktig."""
    await a.paa(oslo(AAR + 1, 1, 1, 9, 0), init="localStorage.setItem('coach.xmas',JSON.stringify({on:true}));")
    yield 'ingen pynt', not await a.ev(JUL) and await a.ev(PYNT) == 0
    await a.pg.clock.fast_forward('01:00'); await a.w(600); yield 'ingen julehilsen', await a.ark() is None
    await a.tap('nav.tabs [data-view="fremgang"]', 900)
    uke = dt.date(AAR + 1, 1, 1).isocalendar()[1]
    h = await a.ev("document.querySelector('.tshead').innerText"); yield 'uke %d: %s' % (uke, h.split('\n')[0]), 'Uke %02d' % uke in h or 'Uke %d ' % uke in h
    await a.tap('.trper [data-per="ar"]', 900); h = await a.ev("document.querySelector('.tshead').innerText"); yield 'år: ' + h.replace('\n', ' '), str(AAR + 1) in h
    await a.tap('#btnSettings', 900); yield 'raden sier i desember', await a.ev("document.querySelector('#pg_xmas .pgv').innerText") == 'I desember'
    await a.tap('#pg_xmas', 900); yield 'siden forklarer', 'tilbake 1. desember' in await a.ev("document.querySelector('.page:last-child .pgbody').innerText")

async def midnatt_mens_du_skriver(a):
    """Dagsskiftet tegner ikke bort tallet du holder på å skrive, og en dag du selv har valgt står."""
    await a.paa(oslo(AAR, 11, 10, 23, 58)); await a.tap('#dPrev', 700); v = await a.ev("document.querySelector('#v-idag .datenav').innerText")
    await a.pg.clock.fast_forward('03:00'); await a.w(1200); n = await a.ev("document.querySelector('#v-idag .datenav').innerText.replace(/\\s+/g,' ')")
    yield 'valgt dag står: ' + n, '9. november' in n and 'I går' not in n

async def maal_tekst(a):
    """Mål som er satt, omtales ikke som «Ingen mål satt ennå», og manglende felt listes på vanlig norsk."""
    await a.start(prof={}, fixjs="delete window.__FIX.meta.profile.goalType;delete window.__FIX.meta.profile.goal;window.__FIX.meta.profile.kcalTarget=2400;delete window.__FIX.meta.profile.carbTarget;")
    await a.tap('nav.tabs [data-view="fremgang"]', 900); t = await a.ev("document.querySelector('.pggoals').innerText")
    yield 'ikke «ingen mål» når 2400 kcal står der', 'Ingen mål satt' not in t
    yield 'tomt mål vises uten enhet', '–g' not in t.replace('\n', '')

async def profil_mangler(a):
    await a.start(fixjs="delete window.__FIX.meta.profile.age;delete window.__FIX.meta.profile.heightCm;"); await a.tap('#btnSettings', 900); await a.tap('#pg_prof', 1200); t = await a.meld('#s_sugg .notice', )
    yield 'leselig liste: ' + t, 'alder og høyde' in t

async def garmin_rad(a):
    """Garmin går via eierens Mac. Uten Garmin-data ser brukeren ingen Garmin-rad som ikke kan brukes; med data er den der."""
    await a.start(); await a.tap('#btnSettings', 900); yield 'skjult uten data', not await a.ev("!!document.querySelector('#pg_garmin')")
    await a.b.close(); await a.start(fixjs="window.__FIX.meta.garminSync={lastSync:new Date().toISOString()};"); await a.tap('#btnSettings', 900)
    yield 'vises med data', await a.ev("!!document.querySelector('#pg_garmin')")

async def kilder(a):
    """Apple 1.4.1: helselinjen og kildene bak beregningene kan leses i appen."""
    await a.start(); await a.tap('#btnSettings', 900)
    yield 'helselinjen i Innstillinger', 'Coach gir generelle råd og erstatter ikke lege eller ernæringsfysiolog.' in await a.ev("document.querySelector('.page .pgbody').innerText")
    await a.tap('#pg_src', 900); l = await a.ev("[...document.querySelectorAll('.page:last-child a')].map(x=>x.href+'|'+x.target+'|'+x.rel)"); yield 'kilder: %d' % len(l), len(l) >= 8 and all(x.startswith('https://') and '|_blank|' in x and 'noopener' in x for x in l)
    yield 'helselinjen på siden', 'erstatter ikke lege' in await a.ev("document.querySelector('.page:last-child .pgbody').innerText")

async def ro(a):
    """«Reduser bevegelse»: ingenting beveger seg av seg selv på noen fane."""
    await a.start(); await a.pg.emulate_media(reduced_motion='reduce'); await a.pg.reload(); await a.pg.wait_for_selector('.view:not([hidden]) .section'); await a.w(2500)
    for v in ['idag', 'matvarer', 'oppskrifter', 'trening', 'fremgang']:
        await a.ev("v=>document.querySelector('nav.tabs [data-view=\"'+v+'\"]').click()", v); await a.w(1200)
        n = await a.ev("document.getAnimations().filter(x=>x.playState==='running').map(x=>x.animationName||x.transitionProperty||'waapi').join()"); yield v + ': [' + n + ']', not n

async def inn(a, js=''):
    a.b = await a.p.chromium.launch(**launch_args()); a.c = await a.b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, bypass_csp=True, locale='nb-NO', timezone_id='Europe/Oslo')
    a.pg = await a.c.new_page(); a.feil = []; a.pg.on('pageerror', lambda e: a.feil.append(str(e)))
    async def st(route): r = await route.fetch(); await route.fulfill(response=r, body=await r.text() + UTLOGGET + js)
    await a.pg.route('**/stub.js', st); await a.pg.goto(URL); await a.pg.wait_for_selector('.authcard'); await a.w(1800)
MSG = "(document.querySelector('#authMsg')||{}).innerText||''"

async def innlogging(a):
    """Innlogging, registrering og glemt passord: vanlige feil får en norsk forklaring, og feltene har navn."""
    await inn(a)
    yield 'felt med etikett', await a.ev("['authEmail','authPw'].every(i=>document.querySelector('label[for='+i+']'))")
    yield 'meldinger leses opp', await a.ev("document.querySelector('#authMsg').getAttribute('role')") in ('status', 'alert')
    await a.tap('#authForm button[type=submit]', 300); yield 'tomt', 'Fyll inn' in await a.ev(MSG)
    await a.pg.fill('#authEmail', 'a@b.no'); await a.pg.fill('#authPw', 'feilpassord'); await a.tap('#authForm button[type=submit]', 400); yield 'feil passord', 'Feil e-post' in await a.ev(MSG)
    for eng, vent in [('Failed to fetch', 'nett'), ('Load failed', 'nett'), ('email rate limit exceeded', 'Vent'), ('For security purposes, you can only request this after 42 seconds.', 'Vent'), ('Unable to validate email address: invalid format', 'e-post'), ('Password is known to be weak and easy to guess, please choose a different one.', 'passord'), ('Something odd', 'Prøv igjen')]:
        await a.ev("m=>{window.coachSupabase.auth.signInWithPassword=()=>Promise.resolve({error:{message:m}})}", eng); await a.tap('#authForm button[type=submit]', 400); t = await a.ev(MSG); yield '%s → %s' % (eng[:30], t), vent in t and eng not in t
    await a.tap('#authSwitch', 500); yield 'e-posten følger med til «Lag bruker»', await a.ev("document.querySelector('#authEmail').value") == 'a@b.no'
    await a.pg.fill('#authPw', 'langtnok123'); await a.ev("(e=>{if(e)e.checked=true})(document.querySelector('#authOk'))"); await a.tap('#authForm button[type=submit]', 600); yield 'bekreft e-post', 'bekreft' in await a.ev(MSG)
    await a.pg.fill('#authEmail', ''); await a.tap('#authForgot', 400); yield 'glemt uten e-post', 'e-post' in await a.ev(MSG)
    await a.pg.fill('#authEmail', 'a@b.no'); await a.ev("void(window.coachSupabase.auth.resetPasswordForEmail=(e,o)=>{window.__rst=(window.__rst||[]).concat([o.redirectTo]);return new Promise(r=>setTimeout(()=>r({}),500))})")
    await a.dbl('#authForgot', 120, 1200); yield 'én e-post ved dobbelttrykk', await a.ev("window.__rst.length") == 1 and 'Sjekk e-posten' in await a.ev(MSG)

async def innlogging_nett_borte(a):
    """Glemt passord når nettet er borte (kallet kaster feil) skal ikke bli en død knapp."""
    await inn(a, ";window.__kast=1;"); await a.pg.fill('#authEmail', 'a@b.no'); await a.ev("void(window.coachSupabase.auth.resetPasswordForEmail=()=>Promise.reject(new TypeError('Failed to fetch')))")
    await a.tap('#authForgot', 600); yield 'melding: ' + await a.ev(MSG), 'nett' in await a.ev(MSG) and not a.feil
    await a.ev("void(window.coachSupabase.auth.updateUser=()=>Promise.reject(new TypeError('Failed to fetch')));window.__auth('PASSWORD_RECOVERY',null)"); await a.w(300); await a.pg.fill('#authPw', 'nyttpassord1'); await a.tap('#authForm button[type=submit]', 600)
    yield 'nytt passord uten nett: ' + await a.ev(MSG), len(await a.ev(MSG)) > 5 and not await a.ev("document.querySelector('#authForm button[type=submit]').disabled")

async def lenke_utlopt(a):
    """Lenken i e-posten er brukt eller for gammel: si det, i stedet for å bare vise innloggingen."""
    await inn(a); await a.pg.goto('about:blank'); await a.pg.goto(URL + '#error=access_denied&error_code=otp_expired&error_description=Email+link+is+invalid'); await a.pg.wait_for_selector('.authcard'); await a.w(600)
    yield 'forklaring: ' + await a.ev(MSG), 'for gammel' in await a.ev(MSG)

async def appen_lenker(a):
    """I iOS-appen er adressen capacitor://localhost. Lenkene i e-postene åpner appen med sitt eget skjema."""
    await inn(a, ";window.Capacitor={isNativePlatform:function(){return true},addListener:function(){return {remove:function(){}}},nativePromise:function(){return Promise.resolve({})}};"); await a.pg.fill('#authEmail', 'a@b.no'); await a.tap('#authForgot', 500)
    yield 'glemt passord: ' + await a.ev("window.__rst[1].redirectTo"), (await a.ev("window.__rst[1].redirectTo")).startswith('no.andha.coach://')
    await a.tap('#authSwitch', 400); await a.pg.fill('#authEmail', 'a@b.no'); await a.pg.fill('#authPw', 'langtnok123'); await a.ev("(e=>{if(e)e.checked=true})(document.querySelector('#authOk'))"); await a.tap('#authForm button[type=submit]', 600)
    yield 'bekreftelse', (await a.ev("window.__sup.options.emailRedirectTo")).startswith('no.andha.coach://')

async def oppstart_leser(a):
    """Oppstarten er en dialog for skjermlesere, og valgene sier om de er valgt."""
    await a.start(ny=True); yield 'dialog med navn', await a.ev("(e=>e.getAttribute('role')+'|'+e.getAttribute('aria-modal')+'|'+!!e.getAttribute('aria-label'))(document.querySelector('.onb'))") == 'dialog|true|true'
    await a.skriv('#on_name', 'Test'); await a.tap('#on_next', 900); yield 'valgene har tilstand', await a.ev("[...document.querySelectorAll('.onchoice')].every(b=>b.getAttribute('aria-pressed')==='false')")
    await a.tap('.onchoice[data-v="kvinne"]', 1100); yield 'tallfeltet har navn', bool(await a.ev("document.querySelector('#on_in').getAttribute('aria-label')"))
    yield 'fokus på det nye spørsmålet', await a.ev("document.querySelector('.onb').contains(document.activeElement)")

async def oppstart_undervekt(a):
    """Den som alt veier lite, eller er under 18, og vil ned i vekt, får et råd om å snakke med noen. Tallene endres ikke."""
    for alder, vekt, ord_ in [('30', '45', 'fastlegen'), ('15', '60', 'under 18')]:
        await a.start(ny=True); await onboarding(a, dict(navn='Test', kjonn='kvinne', alder=alder, hoyde='170', mal='ned', vekt=vekt))
        await a.tap('.onchoice[data-v="sittende"]'); await a.tap('.onpill[data-v="0"]'); await a.tap('#on_next', 900); await a.tap('.onchoice[data-v="moderat"]', 1100)
        t = await a.ev("document.querySelector('.onb').innerText"); yield '%s år, %s kg' % (alder, vekt), ord_ in t
        yield 'helselinjen', 'erstatter ikke lege' in t
        await a.b.close()
    await a.start(ny=True); await onboarding(a, dict(navn='Test', kjonn='kvinne', alder='30', hoyde='170', mal='ned', vekt='75')); await a.tap('.onchoice[data-v="sittende"]'); await a.tap('.onpill[data-v="0"]'); await a.tap('#on_next', 900); await a.tap('.onchoice[data-v="moderat"]', 1100)
    yield 'ikke ved vanlig vekt', 'fastlegen' not in await a.ev("document.querySelector('.onb').innerText")

async def velgere_tastatur(a):
    """Kalender og velgere: fokus flyttes inn, Escape lukker bare dem, og fokus går tilbake."""
    await a.start(); await a.tap('#btnSettings', 900); await a.tap('#pg_prof', 1000)
    await a.ev("(b=>{b.focus();b.click()})(document.querySelector('#s_sex__btn'))"); await a.w(400)
    yield 'fokus på valgt', await a.ev("document.activeElement.getAttribute('role')+'|'+document.activeElement.getAttribute('aria-selected')") == 'option|true'
    await a.pg.keyboard.press('ArrowDown'); await a.w(100); yield 'pil ned', await a.ev("document.activeElement.innerText.trim()") == 'kvinne'
    await a.pg.keyboard.press('Escape'); await a.w(400)
    yield 'Escape lukker bare velgeren', await a.ev("document.querySelectorAll('.cpick').length+'|'+document.querySelectorAll('.page:not(.out)').length+'|'+document.activeElement.id") == '0|2|s_sex__btn'
    await a.ev("[...document.querySelectorAll('.pgback')].reverse().forEach(b=>b.click())"); await a.w(300)
    await a.pg.reload(); await a.pg.wait_for_selector('#v-idag .datenav'); await a.w(1500); await a.tap('nav.tabs [data-view="trening"]', 700)
    if await a.pg.query_selector('[data-lg="start"]'): await a.tap('[data-lg="start"]', 700)
    await a.tap('.lgdate', 700)
    yield 'fokus i kalenderen', await a.ev("!!document.activeElement.closest('.dp')")
    yield 'dagene leses med dato', await a.ev("[...document.querySelectorAll('.dpgrid button')].every(b=>/\\d+\\. \\w+/.test(b.getAttribute('aria-label')))")
    yield 'i dag og valgt merkes', await a.ev("document.querySelectorAll('.dpgrid [aria-current=date]').length+'|'+document.querySelectorAll('.dpgrid [aria-pressed=true]').length") == '1|1'
    await a.pg.keyboard.press('Escape'); await a.w(500); yield 'Escape lukker', await a.ev("document.querySelectorAll('.dp').length") == 0

async def slett_alt_da(a):
    """«Alt» sletter også den påbegynte økta, og en tom profil fører til oppstarten, ikke et halvt skjermbilde."""
    await a.start(init="localStorage.setItem('coach.draft',JSON.stringify({date:'2026-01-01',split:'Push',title:'Push',exercises:[{name:'Benkpress',sets:[{w:'60',r:'8'}]}]}));")
    await a.tap('#btnSettings', 900); await a.tap('#pg_wipe', 900); await a.skriv('#s_wscope', 'all'); await a.skriv('#s_wtext', 'slett'); await a.tap('#s_wgo', 2500)
    yield 'påbegynt økt borte', await a.ev("!((JSON.parse(localStorage.getItem('coach.draft')||'{}').exercises||[]).length)&&!((((window.__D().meta||{}).draft||{}).draft||{exercises:[]}).exercises.length)")
    await a.w(2500); yield 'oppstart', await a.ev("!!document.querySelector('.onb')")
    yield 'Innstillinger ligger ikke igjen under', await a.ev("document.querySelectorAll('.page:not(.out)').length") == 0

TESTER = [aarsskifte, januar, midnatt_mens_du_skriver, maal_tekst, profil_mangler, garmin_rad, kilder, ro, innlogging, innlogging_nett_borte, lenke_utlopt, appen_lenker, oppstart_leser, oppstart_undervekt, velgere_tastatur, slett_alt_da]
async def main():
    galt = 0
    async with async_playwright() as p:
        for t in TESTER:
            if len(sys.argv) > 1 and t.__name__ not in sys.argv[1:]: continue
            a = Klokke(p); print(t.__name__, flush=True)
            try:
                async for navn, ok in t(a): galt += not ok; print('  ', 'ok  ' if ok else 'FEIL', navn, flush=True)
            except Exception as e: galt += 1; print('   FEIL stoppet:', str(e).split('\n')[0], flush=True)
            if getattr(a, 'feil', None): galt += 1; print('   FEIL JS:', a.feil[:2])
            try: await a.b.close()
            except Exception: pass
    print('feil i alt:', galt); sys.exit(1 if galt else 0)
if __name__ == '__main__': asyncio.run(main())
