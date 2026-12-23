"""Tilfeldig bruk av øktloggeren (Trening) med fasit. Finner tapte sett/øvelser, verdier i feil rad, iPhone-tastatur og døde knapper.

  python3 fuzz_logger.py                         # faste scenarioer + 12 tilfeldige runder à 45 steg
  python3 fuzz_logger.py --scenario ingen --seed 7 --runder 1 -v  # kjør én runde på nytt og vis hvert steg
  python3 fuzz_logger.py --sim treg,ekko         # bare disse simuleringene (se SIM under)
  python3 fuzz_logger.py --scenario alle --runder 0      # bare de faste, minste reproduksjonene
  python3 fuzz_logger.py --scenario navn,navn --runder 0

Port: PORT=8765 (server i denne mappen, etter mk.py --siste 0). Avslutter med 1 ved feil.
«MERKNAD» er ting som ikke kan bevises i Chrome (iPhone) eller er et bevisst valg i appen; --streng teller dem som feil.

Fasiten holdes her i testen. Etter hvert steg sammenlignes den med DOM-en og localStorage 'coach.draft', og etter en
rolig periode også med meta/draft i stubben. En forskjell får inntil 700 ms på å rette seg selv før den regnes som feil.
Etter en feil tar testen over appens tilstand og fortsetter, så én feil ikke skjuler de neste."""
import argparse, asyncio, collections, copy, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, HERE, launch_args

SIM = {
    'vanlig': {},
    'treg': {'min': 200, 'max': 2000},                         # databasen svarer sent
    'ekko': {'min': 40, 'max': 250, 'echo': True},              # sanntidsekko etter hver skriving
    'tregekko': {'min': 200, 'max': 2000, 'echo': True},
    'fjern': {'min': 200, 'max': 2000, 'echo': True, 'fjern': 1, 'doc': 2600},   # en annen enhet har skrevet et nyere utkast
    'lagre': {'min': 200, 'max': 2000, 'echo': True, 'lagre': 1},   # økta lagres mens brukeren skriver videre
    'auto': {'min': 200, 'max': 2000, 'echo': True, 'auto': 1},     # tilbake etter lang pause: autolagring
}

# Faste forsinkelser, så scenarioene gir samme svar hver gang
FAST = {'fast': {'min': 1500, 'max': 1500, 'echo': True}, 'fastfjern': {'min': 100, 'max': 100, 'echo': True, 'doc': 3000}}

INIT = r"""
(() => {
  localStorage.setItem('coach.xmasHello.' + new Date().getFullYear(), '1');
  if (!localStorage.getItem('pt.view')) localStorage.setItem('pt.view', 'trening');
  // Klokka kan flyttes uten å stoppe tidsurene (page.clock endrer også performance.now, som arkene bruker)
  const RD = Date, off = () => +(sessionStorage.getItem('__off') || 0);
  class FD extends RD { constructor(...a) { if (a.length) super(...a); else super(RD.now() + off()); } static now() { return RD.now() + off(); } }
  window.Date = FD;
  let hid = false;
  Object.defineProperty(document, 'visibilityState', { get: () => hid ? 'hidden' : 'visible' });
  Object.defineProperty(document, 'hidden', { get: () => hid });
  const Z = window.__fz = { foc: [], ios: [], clicks: [], errs: [] };
  Z.vis = v => { hid = !v; document.dispatchEvent(new Event('visibilitychange')); };
  Z.skip = ms => sessionStorage.setItem('__off', String(off() + ms));
  const d = el => !el || !el.tagName ? String(el) : (() => { const r = el.closest('.exrow'), s = el.closest('[data-set]'), b = el.closest('button') || el;
    return b.tagName.toLowerCase() + (b.id ? '#' + b.id : '') + (b.dataset.lg ? '[lg=' + b.dataset.lg + ']' : b.dataset.f ? '[f=' + b.dataset.f + ']' : b.className ? '.' + String(b.className).split(' ')[0] : '') + (r ? ' ex' + r.dataset.ex : '') + (s ? ' sett' + (+s.dataset.set + 1) : ''); })();
  Z.d = d;
  let down = null, downAt = 0;
  addEventListener('touchstart', e => { down = e.target; downAt = performance.now(); Z.down = d(down);
    // Traff fingeren det brukeren siktet på? (Siktet elementet kan være byttet ut med et helt likt.)
    Z.miss = Z.want && !Z.want.contains(down) && !down.contains(Z.want) && Z.wantD !== Z.down ? Z.wantD + ' → ' + Z.down + (Z.want.isConnected ? ' (flyttet ' + Math.round(Z.want.getBoundingClientRect().top - Z.wantY) + ' px, siden rullet ' + Math.round(document.getElementById('v-trening').scrollTop - Z.wantS) + ' px)' : ' (tegnet på nytt)') : ''; }, { capture: true, passive: true });
  // WebKit sender ikke klikk når noden under fingeren er byttet ut før slipp. (Etter touchstart går touchend til den løse noden.)
  addEventListener('pointerup', e => { if (down && !down.isConnected && !Z.down.startsWith('button.kp')) Z.ios.push(Z.down); }, true);
  addEventListener('click', e => { if (e.isTrusted) { Z.clicks.push(d(e.target));
    // Slapp fingeren på noe annet enn den la seg på (siden ble tegnet på nytt eller flyttet seg under trykket)?
    if (Z.wantD && !Z.miss && d(e.target) !== Z.down && d(e.target) !== Z.wantD && !/label|^span/.test(Z.down) && !(Z.want && Z.want.contains(e.target))) Z.miss = Z.wantD + ' ble trykket ned, men klikket gikk til ' + d(e.target);
    Z.clickAt = performance.now(); setTimeout(() => { if (e.defaultPrevented && Z.closedAt && Z.clickAt - Z.closedAt < 360) Z.eaten = d(e.target) + ', ' + Math.round(Z.clickAt - Z.closedAt) + ' ms etter lukking'; }, 0); } if (Z.clicks.length > 30) Z.clicks.shift(); }, true);
  // iPhone åpner tastaturet i det øyeblikket feltet får fokus, så tilstanden må være riktig akkurat da.
  addEventListener('focusin', e => { const t = e.target; if (!/^(INPUT|TEXTAREA)$/.test(t.tagName)) return;
    const num = t.dataset.kp || /decimal|numeric/.test(t.getAttribute('inputmode') || '') || /^[wr]$/.test(t.dataset.f || '');
    if (num) { if (!t.readOnly || t.getAttribute('inputmode') !== 'none') Z.foc.push({ k: 'tallfelt', el: d(t), ro: t.readOnly, im: t.getAttribute('inputmode') }); }
    else if (!t.readOnly && !(down && (t === down || (down.closest('label') && down.closest('label').contains(t))) && performance.now() - downAt < 1500)) Z.foc.push({ k: 'tekstfelt', el: d(t), trykket: Z.down }); }, true);
  document.addEventListener('DOMContentLoaded', () => new MutationObserver(l => { for (const m of l) if (m.target.classList && m.target.classList.contains('closing') && m.target.classList.contains('sheet-bg')) { if (Z.cl !== m.target) { Z.cl = m.target; Z.closedAt = performance.now(); } } }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['class'] }));
  // Tallfelt må være skrivebeskyttet i samme øyeblikk som de tegnes, ellers er de åpne for iPhone-tastaturet til neste bilde
  document.addEventListener('DOMContentLoaded', () => new MutationObserver(() => { if (!Z.open && document.querySelector('.logger input[data-f]:not([readonly])')) Z.open = 1; }).observe(document.body, { subtree: true, childList: true }));
  const vis = el => { if (!el || !el.isConnected) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  Z.vis1 = vis;
  Z.state = () => {
    let dr = null; try { dr = JSON.parse(localStorage.getItem('coach.draft') || 'null'); } catch (e) {}
    const norm = x => ({ name: x.name, folded: !!x.folded, sets: x.sets.map(s => [String(s.w || ''), String(s.r || ''), !!s.done]) });
    const v = document.getElementById('v-trening'), lg = v && !v.hidden && v.querySelector('.logger'), a = document.activeElement, kf = document.querySelector('input.kpfocus');
    const rem = ((window.__D().meta || {}).draft || {}).draft;
    return { draft: dr ? dr.exercises.map(norm) : [], split: dr ? dr.split : '', editId: dr ? dr.editId : null,
      dom: lg ? [...lg.querySelectorAll('.exrow')].map(r => r.classList.contains('folded')
        ? { name: r.querySelector('.exft b').textContent, folded: true, n: parseInt(r.querySelector('.exft > span').textContent) || 0 }
        : { name: r.querySelector('.exname').value, folded: false, sets: [...r.querySelectorAll('.setrow')].map(s => [s.querySelector('[data-f=w]').value, s.querySelector('[data-f=r]').value, s.classList.contains('done')]) }) : null,
      remote: rem ? rem.exercises.map(norm) : null,
      sheets: document.querySelectorAll('#sheetHost .sheet-bg:not(.closing)').length, closing: document.querySelectorAll('#sheetHost .sheet-bg.closing').length,
      title: (document.querySelector('#sheetHost .sheet-bg:not(.closing) h2') || {}).textContent || '',
      kp: !!document.querySelector('.kp.in'), kpAt: kf ? d(kf) : '', focus: a && a !== document.body ? d(a) : '',
      since: Z.closedAt && Z.clickAt ? Math.round(Z.clickAt - Z.closedAt) : null, foc: Z.foc.splice(0), ios: Z.ios.splice(0), open: Z.open === 1 ? (Z.open = 2, true) : false, clicks: Z.clicks.slice(-3) };
  };
  Z.workouts = () => Object.values(window.__D().workouts || {});
  // Finn punktet en finger ville truffet. Ruller elementet fram slik brukeren ville gjort.
  Z.point = (sel, n, scroll) => { const el = [...document.querySelectorAll(sel)].filter(vis)[n || 0]; if (!el) return null;
    let r = el.getBoundingClientRect(); const kp = document.querySelector('.kp.in'), rb = document.getElementById('lg_rest'), bot = Math.min(innerHeight - (kp && !kp.contains(el) ? kp.offsetHeight : 90), rb && !rb.contains(el) ? rb.getBoundingClientRect().top : 9999);
    if (scroll && !el.closest('.kp') && (r.top < 80 || r.bottom > bot - 10)) { const sc = el.closest('.sheet, .view'); if (sc) { sc.scrollBy({ top: r.top + r.height / 2 - (80 + bot) / 2, behavior: 'instant' }); r = el.getBoundingClientRect(); } }
    const right = el.matches('[data-xn]') && el.querySelector('.xprev') ? .7 : .5, x = r.left + r.width * right, y = r.top + r.height / 2, h = document.elementFromPoint(x, y);
    Z.want = el; Z.wantD = d(el); Z.wantY = r.top; Z.wantS = (document.getElementById('v-trening') || {}).scrollTop; return { x, y, ok: !!h && (h === el || el.contains(h) || h.contains(el) && h.tagName === 'LABEL'), over: d(h) }; };
})();
"""

class Miss(Exception): pass

class Fuzz:
    def __init__(self, page, cdp, rng, opt, name, args):
        self.p, self.cdp, self.r, self.opt, self.name, self.args = page, cdp, rng, opt, name, args
        self.m, self.log, self.err, self.pending, self.jsn = [], [], [], None, 0
        self.fixed = self.opened = False; self.js = []; page.on('pageerror', lambda e: self.js.append(str(e)))

    # ---------- hjelpere ----------
    async def ev(self, js, *a): return await self.p.evaluate(js, *a)
    async def wait(self, ms): await self.p.wait_for_timeout(ms)
    async def st(self): return await self.ev('__fz.state()')
    def note(self, s):
        self.log.append(s)
        if self.args.v: print('   ', len(self.log), s, flush=True)
    def fail(self, kind, exp, act, note=False):
        # Typen + handlingen som utløste den skiller ulike feil fra hverandre
        self.err.append({'kind': kind, 'step': self.log[-1] if self.log else '', 'n': len(self.log), 'log': self.log[-15:], 'exp': exp, 'act': act, 'note': note, 'run': self.name})
        if self.args.v: print('      !!', 'MERKNAD' if note else 'FEIL', kind, '| forventet', exp, '| faktisk', act, flush=True)
    async def pt(self, sel, n=0):
        """Punktet når elementet har ligget i ro i minst 150 ms (som når et menneske sikter), eller None."""
        last, end, same = None, time.time() + 3, 0
        while time.time() < end:
            q = await self.ev('([s,n]) => __fz.point(s, n, true)', [sel, n])
            if q and q['ok'] and last and abs(q['x'] - last['x']) < 1 and abs(q['y'] - last['y']) < 1:
                same += 1
                if same >= 5: return q
            else: same = 0
            last = q if q and q['ok'] else None
            self._over = q['over'] if q else 'finnes ikke'
            await self.wait(35)
        return None
    async def touch(self, x, y, hold=None):
        await self.cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        await self.wait(self.r.choice([15, 40, 70, 110]) if hold is None else hold)
        await self.cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    async def tap(self, sel, n=0, must=True, hold=None):
        q = await self.pt(sel, n)
        if not q:
            if must: self.fail('knapp-kan-ikke-trykkes', sel + ' #%d skal kunne trykkes' % n, 'dekket av/mangler: ' + str(self._over))
            return None
        await self.touch(q['x'], q['y'], hold); miss = await self.ev("(() => { const m = __fz.miss; __fz.miss = ''; __fz.want = null; __fz.wantD = ''; return m })()")
        if miss.startswith('button.kp') and 'klikket gikk til' in miss:
            # Tastaturet handler ved berøring og glir ned; klikket ved slipp treffer det som ligger bak
            if not miss.endswith(('div.kp', 'button.kpdone')) and 'data-kpk' not in miss: self.fail('klikk-gjennom-talltastaturet', 'bare tasten virker, ikke det som ligger bak', miss)
        elif miss:
            self.fail('siden-hoppet-under-fingeren', 'trykket treffer det brukeren siktet på (i ro i 150 ms)', miss); raise Miss()
        await self.wait(20); eat = await self.ev("(() => { const m = __fz.eaten; __fz.eaten = ''; return m })()")
        if eat:
            self.fail('trykk-svelget-etter-ark', 'trykk på %s virker' % sel, eat); raise Miss()
        return q
    async def until(self, js, ms=900, arg=None):
        # Egen løkke: page.wait_for_function bruker eval, som appens CSP stopper
        end = time.time() + ms / 1000
        while True:
            try:
                if await self.ev(js, arg): return True
            except Exception as e:
                if 'context' not in str(e): raise
            if time.time() > end: return False
            await self.wait(25)
    def guard(self, s): return 'Trykket kom %d ms etter at et ark ble lukket' % s['since'] if s['since'] is not None and s['since'] < 600 else 'klikk: %s' % s['clicks']
    def pause(self): return self.r.choice([0, 0, 20, 60, 150, 300, 600, 1200])
    def open_ex(self): return [i for i, e in enumerate(self.m) if not e['folded']]

    # ---------- sammenligning ----------
    def diff(self, act, dom=False):
        out = []
        if [e['name'] for e in act] != [e['name'] for e in self.m]:
            a, b = collections.Counter(e['name'] for e in self.m), collections.Counter(e['name'] for e in act)
            k = 'øvelse-borte' if a - b else 'øvelse-ekstra' if b - a else 'øvelser-byttet-plass'
            return [(k, [self.short(e) for e in self.m], [self.short(e) for e in act])]
        for i, (e, x) in enumerate(zip(self.m, act)):
            if e['folded'] != x['folded']: out.append(('ferdig-status', '%s folded=%s' % (e['name'], e['folded']), x['folded'])); continue
            if 'n' in x:
                n = sum(1 for s in e['sets'] if s[1].strip())
                if n != x['n']: out.append(('sett-i-lukket-øvelse', '%s %d sett' % (e['name'], n), '%d sett' % x['n']))
                continue
            if len(x['sets']) != len(e['sets']): out.append(('sett-borte' if len(x['sets']) < len(e['sets']) else 'sett-ekstra', self.short(e), self.short(x))); continue
            for j, (s, y) in enumerate(zip(e['sets'], x['sets'])):
                if s != y: out.append(('verdi-tapt' if (s[0] and not y[0]) or (s[1] and not y[1]) else 'hake-feil' if s[:2] == y[:2] else 'verdi-feil', '%s sett %d %s' % (e['name'], j + 1, s), y))
        return out
    def short(self, e): return e['name'] + ' ' + ('[lukket]' if e.get('folded') else '') + ' '.join('%s×%s%s' % (s[0] or '–', s[1] or '–', '✓' if s[2] else '') for s in e.get('sets', []))
    def settle_pending(self, s):
        """En øvelse valgt i arket kommer ~230 ms senere. Godta den når alt annet er uendret."""
        if self.pending and any(e['name'].lower() == self.pending[0].lower() for e in self.m): self.pending = None
        if self.pending and len(s['draft']) == len(self.m) + 1 and s['draft'][-1]['name'].lower() == self.pending[0].lower():
            self.m.append(copy.deepcopy(s['draft'][-1])); self.pending = None
    async def check(self, tag='', ms=700):
        end, s = time.time() + ms / 1000, None
        foc, ios = [], []
        while True:
            s = await self.st(); foc += s['foc']; ios += s['ios']
            if s['open'] and not self.opened: self.opened = True; self.fail('tallfelt-ubeskyttet-ett-bilde', 'readonly + inputmode none i HTML-en', 'settes først i neste bilde (kpEnhance)', note=True)
            self.settle_pending(s)
            d1 = self.diff(s['draft']); d2 = self.diff(s['dom'], True) if s['dom'] is not None else []
            if not d1 and not d2 and s['sheets'] <= 1 and not (self.pending and time.time() > self.pending[1]): break
            if time.time() > end and not (self.pending and time.time() < self.pending[1]): break
            await self.wait(50)
        for f in foc:
            self.fail('iphone-tastatur-' + f['k'] + ('(+ Sett)' if '+ Sett' in ' '.join(self.log[-2:]) else ''), 'fokus bare på readOnly + inputmode none, eller felt brukeren trykket på', f)
        for f in ios: self.fail('ios-trykk-mistet', 'knappen under fingeren skal ikke byttes ut mens den holdes', f, note=True)
        if self.pending and time.time() > self.pending[1]:
            self.fail('legg-til-virket-ikke', 'øvelse «%s» lagt til' % self.pending[0], [e['name'] for e in s['draft']]); self.pending = None
        if s['sheets'] > 1: self.fail('flere-ark', 'maks ett åpent ark', s['sheets'])
        if d1: self.fail('utkast:' + d1[0][0] + tag, d1[0][1], d1[0][2])
        elif d2: self.fail('dom-ulik-utkast:' + d2[0][0] + tag, d2[0][1], d2[0][2])
        if len(self.js) > self.jsn: self.fail('js-feil', '', self.js[self.jsn][:200]); self.jsn = len(self.js)
        if d1 or d2:
            self.m = copy.deepcopy(s['draft'])
            if d2:   # tegn på nytt så DOM og utkast er like før neste steg
                await self.boot(reload=True); s = await self.st(); self.m = copy.deepcopy(s['draft'])
        return s
    async def boot(self, reload=False):
        if reload: await self.p.reload()
        else: await self.p.goto(URL)
        ok = await self.until("document.querySelector('#v-trening .logger') && !document.querySelector('.splash')", 15000)
        if not ok: self.fail('appen-startet-ikke', 'logger synlig', await self.ev('document.body.innerText.slice(0,200)'))
        return ok
    async def close_sheets(self):
        for _ in range(3):
            s = await self.st()
            if not s['sheets']: return
            await self.tap('#sheetHost .sheet-bg:not(.closing) #sheetClose', must=False)
            await self.until("!document.querySelector('#sheetHost .sheet-bg:not(.closing)')", 700)

    # ---------- handlinger ----------
    async def a_split(self, x=None):
        x = x or self.r.choice(['Push', 'Pull', 'Bein', 'Overkropp'])
        self.note('velg økttype ' + x); await self.tap('[data-split="%s"]' % x)
        await self.wait(60); s = await self.st()
        if self.m and not s['draft']:
            self.fail('økttype-sletter-øvelser', [self.short(e) for e in self.m], 'ingen øvelser'); self.m = []
    async def add_chip(self, sel, what):
        n = await self.ev("s => [...document.querySelectorAll(s)].map(b => b.querySelector('b').textContent)", sel)
        if not n: return False
        i = self.r.randrange(len(n)); self.note('trykk brikke %s «%s»' % (what, n[i])); self.pending = [n[i], time.time() + 1.2]; await self.tap(sel, i); return True
    async def a_chip(self): return await self.add_chip('.logger .expchip:not(.on)', '')
    async def a_chip_on(self):
        n = await self.ev("document.querySelectorAll('.logger .expchip.on').length")
        if not n: return False
        self.note('trykk valgt brikke (historikk)'); await self.tap('.logger .expchip.on', self.r.randrange(n)); await self.sheet_open('brikke'); await self.close_hist()
    async def sheet_open(self, what):
        if await self.until("document.querySelector('#sheetHost .sheet-bg:not(.closing)')", 900): return True
        self.fail('knapp-uten-virkning', what + ' åpner et ark', 'ingenting skjedde. ' + self.guard(await self.st())); return False
    async def close_hist(self):
        await self.wait(self.r.choice([0, 80, 400])); self.note('lukk arket')
        await self.tap('#sheetHost .sheet-bg:not(.closing) #sheetClose')
        if not await self.until("!document.querySelector('#sheetHost .sheet-bg:not(.closing)')", 900): self.fail('ark-lukkes-ikke', 'arket lukket', 'fortsatt åpent')
    async def a_hist(self):
        o = self.open_ex()
        if not o: return False
        i = self.r.choice(o); self.note('åpne Historikk på øvelse %d' % (i + 1)); await self.tap('.exrow[data-ex="%d"] [data-lg="hist"]' % i)
        if await self.sheet_open('Historikk'): await self.close_hist()
    async def a_picker(self, dbl=None, name=None):
        self.note('+ Legg til øvelse'); await self.tap('.addexbtn')
        if not await self.sheet_open('Legg til øvelse'): return
        if name or self.r.random() < .4:
            q = name or self.r.choice(['curl', 'roing', 'press', 'kneb', 'hev', 'zzegen %d' % self.r.randrange(99)]); self.note('søk «%s»' % q)
            await self.tap('#xp_q'); await self.p.keyboard.type(q, delay=self.r.choice([0, 25])); await self.wait(120)
        have = [e['name'].lower() for e in self.m]
        n = [(i, x) for i, x in enumerate(await self.ev("[...document.querySelectorAll('#xp_res [data-xn]')].filter(__fz.vis1).map(b => [b.dataset.xn, /✓/.test(b.textContent)])")) if not x[1] and x[0].lower() not in have]
        if not n: await self.close_hist(); return
        i, (nm, _) = self.r.choice(n[:10]); dbl = self.r.random() < .3 if dbl is None else dbl
        nm = nm[0].upper() + nm[1:]
        self.note('velg «%s» i arket%s' % (nm, ' (dobbelttrykk)' if dbl else '')); self.pending = [nm, time.time() + 2]
        q = await self.tap('#xp_res [data-xn]', i)
        if dbl and q: await self.wait(90); await self.touch(q['x'], q['y'], 25); await self.wait(40); await self.ev("__fz.eaten = ''")
        # Noen ganger trykker brukeren videre før øvelsen har kommet inn
        if self.r.random() < .5: await self.until("n => { const d = JSON.parse(localStorage.getItem('coach.draft') || '{}'); return d.exercises && d.exercises.some(e => e.name.toLowerCase() === n) }", 1800, nm.lower())
    async def a_tpl(self):
        if not await self.ev("!!document.querySelector('[data-lg=tplall]')"): return False
        self.note('Hent forrige økt'); await self.tap('[data-lg="tplall"]'); await self.wait(60); s = await self.st(); b = s['draft']
        if [self.short(e) for e in b[:len(self.m)]] == [self.short(e) for e in self.m] and len(b) > len(self.m): self.m = copy.deepcopy(b)
        elif len(b) == len(self.m): self.fail('knapp-uten-virkning', 'Hent forrige økt legger til øvelser', 'ingen nye. ' + self.guard(s))
    def sel(self, i, j, f): return '.exrow[data-ex="%d"] [data-set="%d"] input[data-f="%s"]' % (i, j, f)
    async def open_field(self, i, j, f):
        await self.tap(self.sel(i, j, f))
        ok = await self.until("s => { const e = document.querySelector(s); return e && e.classList.contains('kpfocus') && document.querySelector('.kp.in') }", 900, self.sel(i, j, f))
        if not ok: self.fail('tallfelt-åpner-ikke', self.sel(i, j, f) + ' aktivt med talltastatur', {k: (await self.st())[k] for k in ('kp', 'kpAt', 'focus', 'clicks')})
        await self.until("(() => { const k = document.querySelector('.kp.in'); return k && Math.abs(k.getBoundingClientRect().bottom - innerHeight) < 2 && getComputedStyle(k).transform.replace(/ /g,'').match(/^(none|matrix\\(1,0,0,1,-?[\\d.]+,0\\))$/) })()", 600)
        return ok
    async def old_len(self, i, j, f): return await self.ev("s => { const e = document.querySelector(s); return !e || e.classList.contains('kpfresh') ? 0 : e.value.length }", self.sel(i, j, f))
    async def keys(self, ks, gap=None):
        g = self.r.choice([0, 15, 45, 90, 180]) if gap is None else gap
        for k in ks:
            q = await self.ev("k => { const b = document.querySelector('.kp.in [data-kpk=\"' + k + '\"]'); if (!b) return null; const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", k)
            if not q: self.fail('talltastatur-borte', 'tast %s mens et felt fylles ut' % k, 'tastaturet er lukket'); return False
            await self.touch(q[0], q[1], self.r.choice([0, 20, 50]) if gap is None else 0); await self.wait(g)
        return True
    async def set_val(self, i, j, f, val):
        """Fasit for et felt, med appens tilsiktede autofyll av kg når reps skrives først."""
        s = self.m[i]['sets'][j]
        if f == 'r' and val and not s[0]:
            s[0] = await self.fill_w(i, j)
        s[0 if f == 'w' else 1] = val
    async def fill_w(self, i, j):
        if j > 0 and self.m[i]['sets'][j - 1][0]: return self.m[i]['sets'][j - 1][0]
        ph = await self.ev("s => { const e = document.querySelector(s); return e ? [e.placeholder, !!e.closest('.setrow.bw')] : ['', false] }", self.sel(i, j, 'w'))
        return ph[0] if any(c.isdigit() for c in ph[0]) and not ph[1] else ''
    async def a_type(self, i=None, j=None, f=None, val=None, gap=None):
        o = self.open_ex()
        if not o: return False
        i = self.r.choice(o) if i is None else i; j = self.r.randrange(len(self.m[i]['sets'])) if j is None else j; f = f or self.r.choice('wrr')
        val = val or (self.r.choice(['20', '42,5', '100', '7,5', '60']) if f == 'w' else str(self.r.choice([5, 8, 10, 12, 15])))
        self.note('skriv %s=%s i øvelse %d (%s) sett %d' % ('kg' if f == 'w' else 'reps', val, i + 1, self.m[i]['name'], j + 1))
        if not await self.open_field(i, j, f): return
        ks = list(val)
        if self.r.random() < .15 and gap is None: ks = ks + ['9', 'del']
        w0 = await self.fill_w(i, j) if f == 'r' and not self.m[i]['sets'][j][0] else None
        # Står markøren allerede i feltet, skriver tastaturet videre på tallet som er der; brukeren sletter først
        ks = ['del'] * await self.old_len(i, j, f) + ks
        if not await self.keys(ks, gap): self.m = (await self.st())['draft']; return
        if w0: self.m[i]['sets'][j][0] = w0
        self.m[i]['sets'][j][0 if f == 'w' else 1] = val
        x = 1 if self.fixed else self.r.random()
        if x < .25: self.note('Ferdig på talltastaturet'); await self.tap('.kp.in .kpdone')
        elif x < .4: await self.a_quick(i, j, f)
    async def a_quick(self, i, j, f):
        st = 2.5 if f == 'w' else 1; s = self.m[i]['sets'][j]; k = 0 if f == 'w' else 1
        self.note('trykk +%s to ganger' % st)
        for _ in range(2): await self.tap('.kp.in [data-kpq="%s"]' % (('%g' % st)))
        v = float(s[k].replace(',', '.') or 0) + 2 * st; s[k] = ('%g' % v).replace('.', ',')
    async def a_next(self):
        s = await self.st()
        if not s['kp']: return False
        self.note('pil ned på talltastaturet'); await self.tap('.kp.in [data-kpn="1"]', must=False)
    async def a_addset(self, i=None, times=None, typ=None):
        o = self.open_ex()
        if not o: return False
        i = self.r.choice(o) if i is None else i; times = times or self.r.choice([1, 1, 1, 2])
        for t in range(times):
            self.note('+ Sett på øvelse %d (%s)' % (i + 1, self.m[i]['name'])); await self.tap('.exrow[data-ex="%d"] .addset' % i)
            self.m[i]['sets'].append([self.m[i]['sets'][-1][0], '', False])
            if not await self.until("([i,n]) => JSON.parse(localStorage.getItem('coach.draft')).exercises[i].sets.length === n", 700, [i, len(self.m[i]['sets'])]): return
        if typ if typ is not None else self.r.random() < .6:
            j, v = len(self.m[i]['sets']) - 1, str(self.r.choice([6, 9, 11])); self.note('skriv reps=%s rett etter + Sett (sett %d)' % (v, j + 1))
            w0 = await self.fill_w(i, j) if not self.m[i]['sets'][j][0] else None
            if not await self.until("s => { const e = document.querySelector(s); return e && e.classList.contains('kpfocus') }", 800, self.sel(i, j, 'r')): self.fail('tallfelt-åpner-ikke', 'reps i nytt sett aktivt', (await self.st())['kpAt']); return
            await self.wait(320)
            if await self.keys(v):
                if w0: self.m[i]['sets'][j][0] = w0
                self.m[i]['sets'][j][1] = v
    async def a_done(self, i=None, j=None):
        o = self.open_ex()
        if not o: return False
        i = self.r.choice(o) if i is None else i; j = self.r.randrange(len(self.m[i]['sets'])) if j is None else j
        g = await self.ev("([a,b]) => [a, b].map(s => { const e = document.querySelector(s); return e && /\\d/.test(e.placeholder) ? e.placeholder : '' }).concat(!!document.querySelector(a).closest('.bw'))", [self.sel(i, j, 'w'), self.sel(i, j, 'r')])
        self.note('huk %s sett %d i øvelse %d' % ('av' if not self.m[i]['sets'][j][2] else 'bort', j + 1, i + 1)); await self.tap('.exrow[data-ex="%d"] [data-set="%d"] .setno' % (i, j))
        s = self.m[i]['sets'][j]
        if s[2]: s[2] = False; return
        if not s[1]: s[1] = g[1]
        if not s[0] and not g[2]: s[0] = g[0]
        if s[1]: s[2] = True
    async def a_delset(self, i=None, j=None, undo=None, dbl=None):
        o = [i for i in self.open_ex() if len(self.m[i]['sets']) > 1]
        if not o: return False
        i = self.r.choice(o) if i is None else i; j = self.r.randrange(len(self.m[i]['sets'])) if j is None else j
        undo = self.r.random() < .5 if undo is None else undo; dbl = self.r.random() < .15 if dbl is None else dbl
        self.note('fjern sett %d i øvelse %d%s' % (j + 1, i + 1, ' (dobbelttrykk)' if dbl else '')); q = await self.tap('.exrow[data-ex="%d"] [data-set="%d"] [data-lg="delset"]' % (i, j))
        if dbl and q: await self.wait(100); await self.touch(q['x'], q['y'], 25)
        gone = self.m[i]['sets'].pop(j); await self.wait(60)
        if dbl: await self.after_dbl(); return
        if undo:
            self.note('Angre'); await self.wait(self.r.choice([150, 600, 1800])); await self.tap('#toastAct'); self.m[i]['sets'].insert(j, gone)
    async def after_dbl(self):
        await self.wait(250); s = await self.st()
        if s['sheets']: self.fail('dobbelttrykk-×-traff-noe-annet', 'bare det første trykket virker', 'arket «%s» åpnet seg' % s['title']); await self.close_sheets()
        await self.check('(dobbelttrykk ×)')
    async def a_delex(self, i=None, dbl=None):
        o = self.open_ex()
        if len(self.m) < 2 or not o: return False
        i = self.r.choice(o) if i is None else i; dbl = self.r.random() < .2 if dbl is None else dbl
        self.note('fjern øvelse %d (%s)%s' % (i + 1, self.m[i]['name'], ' (dobbelttrykk)' if dbl else '')); q = await self.tap('.exrow[data-ex="%d"] [data-lg="delex"]' % i)
        if dbl and q: await self.wait(100); await self.touch(q['x'], q['y'], 25)
        self.m.pop(i)
        if dbl: await self.after_dbl()
    async def a_fold(self):
        if not self.m: return False
        i = self.r.randrange(len(self.m)); self.note('%s øvelse %d' % ('åpne' if self.m[i]['folded'] else 'Ferdig på', i + 1)); await self.tap('.exrow[data-ex="%d"] [data-lg="fold"]' % i); self.m[i]['folded'] = not self.m[i]['folded']
    async def a_rec(self, i=None):
        n = await self.ev("[...document.querySelectorAll('[data-lg=userec]:not([disabled])')].filter(__fz.vis1).map(b => +b.closest('[data-ex]').dataset.ex)")
        if not n: return False
        i = self.r.choice(n) if i is None else i; self.note('Bruk forslag på øvelse %d' % (i + 1)); await self.tap('.exrow[data-ex="%d"] [data-lg="userec"]:not([disabled])' % i); await self.wait(80)
        s = await self.st()
        if i < len(s['draft']) and s['draft'][i]['name'] == self.m[i]['name']: self.m[i] = copy.deepcopy(s['draft'][i])
    async def a_vol(self): self.note('Volum av/på'); await self.tap('#lg_vol')
    async def a_rename(self):
        o = self.open_ex()
        if not o: return False
        i = self.r.choice(o); self.note('endre navn på øvelse %d (legg til «x»)' % (i + 1)); await self.tap('.exrow[data-ex="%d"] .exname' % i); await self.ev('(() => { const t = document.activeElement; if (t.setSelectionRange) t.setSelectionRange(999, 999) })()'); await self.p.keyboard.type('x'); self.m[i]['name'] += 'x'
        if self.r.random() < .5: await self.p.keyboard.press('Enter'); return
        await self.wait(200); self.note('(uten Enter) videre til + Legg til øvelse'); self.pending = None; await self.a_picker(dbl=False)
    async def a_tab(self):
        if (await self.st())['kp']: self.note('Ferdig på talltastaturet'); await self.tap('.kp.in .kpdone'); await self.wait(350)   # tastaturet dekker fanelinja
        t = self.r.choice(['idag', 'matvarer', 'fremgang', 'oppskrifter']); self.note('fane ' + t); await self.tap('#tabs [data-view="%s"]' % t); await self.wait(self.pause()); self.note('fane trening'); await self.tap('#tabs [data-view="trening"]')
        if not await self.until("!document.getElementById('v-trening').hidden", 900): self.fail('knapp-uten-virkning', 'fanen Trening vises', 'ikke byttet')
    async def a_stats(self):
        self.note('Historikk og tall og tilbake'); await self.tap('[data-trtab="stats"]'); await self.wait(self.pause()); await self.tap('[data-trtab="logg"]')
        await self.until("document.querySelector('#v-trening .logger')", 900)
    async def a_hide(self):
        self.note('skjul appen, vis igjen'); await self.ev('__fz.vis(false)'); await self.wait(self.r.choice([20, 400, 1500])); await self.ev('__fz.vis(true)')
    async def a_reload(self):
        self.note('iPhone kaster appen ut; åpnes på nytt'); await self.ev('__fz.vis(false)'); await self.wait(self.r.choice([0, 30, 500])); await self.boot(reload=True)
    async def a_pause(self): ms = self.r.choice([1500, 3000, 5000]); self.note('vent %d ms' % ms); await self.wait(ms)
    async def a_rest(self):
        n = await self.ev("[...document.querySelectorAll('.restbtn')].length")
        if not n: return False
        self.note('hvile-knapp'); await self.tap('.restbtn', self.r.randrange(n), must=False)

    # ---------- simuleringer ----------
    def cells(self): return [(e['name'].lower(), s[0], s[1]) for e in self.m for s in e['sets'] if s[1].strip()]
    async def a_fjern(self):
        """Et nyere utkast fra en annen enhet kommer mens brukeren alt har trykket i et felt etter omstart."""
        o = self.open_ex()
        if not o or not any(s[1] for e in self.m for s in e['sets']): return False
        self.note('en annen enhet lagrer et nyere utkast (ett sett til på øvelse 1), appen åpnes på nytt')
        await self.wait(5200)
        await self.ev("""() => { const d = JSON.parse(localStorage.getItem('coach.draft')); d.exercises[0].sets.push({ w: '33', r: '3' }); d.updatedAt = Date.now() + 500; window.__remote('meta', 'draft', { draft: d, savedAt: new Date().toISOString() }); }""")
        await self.wait(20); await self.boot(reload=True)
        i = self.r.choice(o); self.note('trykk i reps-feltet på øvelse %d før utkastet er hentet' % (i + 1))
        await self.open_field(i, 0, 'r'); await self.wait(3200); s = await self.st(); base = s['draft']
        v = '13'; self.note('skriv reps=13'); w0 = await self.fill_w(i, 0) if not self.m[i]['sets'][0][0] else None
        await self.keys(['del'] * await self.old_len(i, 0, 'r') + list(v), 60); await self.wait(300); s = await self.st()
        # Appen kan velge lokalt eller fjernt utkast, men det som skrives nå skal finnes, og DOM = utkast
        if s['draft'][i]['sets'][0][1] != v: self.fail('fjernutkast:skriving-tapt', '%s sett 1 reps=13 i utkastet' % self.m[i]['name'], s['draft'][i]['sets'][0])
        self.m = copy.deepcopy(s['draft']); await self.check('(etter fjernutkast)')
    async def a_fjern_live(self):
        self.note('en annen enhet lagrer et nyere utkast mens appen er åpen')
        await self.ev("""() => { const d = JSON.parse(localStorage.getItem('coach.draft') || 'null'); if (!d) return; d.exercises = d.exercises.slice(0, 1); d.updatedAt = Date.now() - 1; window.__remote('meta', 'draft', { draft: d, savedAt: new Date().toISOString() }); }""")
    async def verify_saved(self, want, tag):
        ws = await self.ev('__fz.workouts()'); s = await self.st()
        num = lambda x: float(str(x).replace(',', '.')) if x not in (None, '') else None
        cs = collections.Counter
        def flat(ex): return cs((e['name'].lower(), num(x.get('reps'))) for e in ex for x in (e.get('sets') or []))
        have = max((flat(w.get('exercises') or []) for w in ws), key=lambda h: sum((h & cs((n, num(r)) for n, w, r in want)).values()), default=cs())
        have = have + cs((e['name'].lower(), num(x[1])) for e in s['draft'] for x in e['sets'] if x[1])
        miss = cs((n, num(r)) for n, w, r in want) - have
        if miss: self.fail(tag, 'alle sett med reps finnes i den lagrede økta eller utkastet', 'mangler (øvelse, reps): %s' % list(miss.elements()))
        return s
    async def a_lagre(self, more=None):
        if not self.cells(): return False
        await self.close_sheets(); self.note('Lagre økt'); await self.tap('[data-lg="save"]'); more = self.r.random() < .7 if more is None else more
        want = self.cells(); o = self.open_ex()
        if more and o:
            i = self.r.choice(o); await self.wait(self.r.choice([0, 100])); q = await self.ev('([s,n]) => __fz.point(s, n, true)', [self.sel(i, 0, 'r'), 0])
            if q and q['ok']:
                self.note('skriv reps=14 i øvelse %d sett 1 mens økta lagres' % (i + 1)); await self.touch(q['x'], q['y'], 20); await self.until("document.querySelector('.logger input.kpfocus')", 700); await self.wait(280)
                b = await self.ev("(() => { const e = document.querySelector('.logger input.kpfocus'); return !!e && !document.querySelector('#sheetHost .sheet-bg:not(.closing)') })()")
                if b and await self.keys('14', 40):
                    seen = await self.ev("s => (document.querySelector(s) || {}).value", self.sel(i, 0, 'r'))
                    if seen == '14': self.m[i]['sets'][0][1] = '14'; want = self.cells()
        await self.until("!((JSON.parse(localStorage.getItem('coach.draft') || '{}').exercises || []).length)", 9000); await self.wait(2500)
        await self.verify_saved(want, 'lagring:skriving-tapt' if more else 'lagring:sett-mangler')
        await self.close_sheets(); s = await self.st(); self.m = copy.deepcopy(s['draft']); await self.wait(1000); await self.check('(etter lagring)')
    async def a_auto(self, typ=None):
        if not self.cells(): return False
        await self.close_sheets(); self.note('legg bort telefonen 40 min, åpne appen igjen'); await self.ev('__fz.vis(false)'); await self.wait(100); await self.ev('__fz.skip(40 * 60000)'); await self.ev('__fz.vis(true)')
        want, half = self.cells(), [(e['name'], s[0]) for e in self.m for s in e['sets'] if s[0] and not s[1]]
        typ = self.r.random() < .6 if typ is None else typ; o = self.open_ex(); typed = None
        if typ and o:
            i = self.r.choice(o); await self.wait(self.r.choice([400, 2300, 2700])); q = await self.ev('([s,n]) => __fz.point(s, n, true)', [self.sel(i, 0, 'r'), 0])
            if q and q['ok']:
                self.note('skriv reps=14 i øvelse %d sett 1 rett etter' % (i + 1)); await self.touch(q['x'], q['y'], 20); await self.until("document.querySelector('.logger input.kpfocus')", 700); await self.wait(280)
                if await self.ev("!!document.querySelector('.logger input.kpfocus') && !document.querySelector('#sheetHost .sheet-bg:not(.closing)')") and await self.keys('14', 40):
                    if await self.ev("s => (document.querySelector(s) || {}).value", self.sel(i, 0, 'r')) == '14': self.m[i]['sets'][0][1] = '14'; want = self.cells(); typed = i
        await self.wait(9000 if not typed else 7000); s = await self.verify_saved(want, 'autolagring:sett-tapt')
        if not s['draft'] and half: self.fail('autolagring:halvferdig-sett-borte', 'sett med bare kg beholdes: %s' % half, 'utkastet er tømt', note=True)
        if s['draft'] == [] or typed is None: self.m = copy.deepcopy(s['draft'])
        await self.close_sheets(); await self.check('(etter autolagring)')
    async def check_remote(self):
        s = None
        for _ in range(24):
            await self.wait(500); s = await self.st()
            if s['remote'] == s['draft'] or (not s['draft'] and not s['remote']): return
        self.fail('databasekopi-ulik', [self.short(e) for e in s['draft']], [self.short(e) for e in s['remote'] or []])

    ACTIONS = [('type', 26), ('addset', 12), ('done', 10), ('picker', 8), ('chip', 7), ('delset', 7), ('delex', 3), ('fold', 6), ('hist', 5), ('chip_on', 2), ('rec', 4), ('tab', 6), ('stats', 2), ('hide', 5), ('reload', 2), ('split', 4), ('tpl', 2), ('vol', 1), ('rename', 2), ('next', 3), ('rest', 2), ('pause', 3)]
    async def run(self, steps):
        if not await self.boot(): return
        acts = self.ACTIONS + [(k, 5) for k in ('fjern', 'lagre', 'auto') if self.opt.get(k)] + ([('fjern_live', 5)] if self.opt.get('fjern') else [])
        await self.a_split(self.r.choice(['Push', 'Pull', 'Bein'])); await self.check()
        n = guard = 0
        while n < steps and guard < steps * 4:
            guard += 1; a = self.r.choices([x[0] for x in acts], [x[1] for x in acts])[0]
            if len(self.m) >= 6 and a in ('picker', 'chip', 'tpl'): continue
            if not self.m and a not in ('picker', 'chip', 'tpl', 'tab', 'split'): continue
            s = await self.st()
            if s['sheets']: self.fail('uventet-ark', 'ingen ark åpne', s['title']); await self.close_sheets()
            if self.pending and a not in ('type', 'tab', 'hide', 'done'):
                while self.pending and time.time() < self.pending[1]: self.settle_pending(await self.st()); await self.wait(40)
                await self.check(); await self.wait(300)
            try:
                if await getattr(self, 'a_' + a)() is False: continue
            except Miss:   # trykket havnet et annet sted: ta over tilstanden, ellers får neste steg skylden
                await self.wait(900); await self.close_sheets(); self.pending = None; self.m = copy.deepcopy((await self.st())['draft'])
            n += 1; await self.wait(self.pause()); await self.check()
        await self.check(ms=2500); await self.check_remote()

    # ---------- faste scenarioer: minste reproduksjon av hver feil som er funnet ----------
    async def setup(self, names=('Zz en', 'Zz to'), split='Push'):
        await self.boot()
        if split: await self.a_split(split)
        for n in names: await self.a_picker(dbl=False, name=n); await self.until("n => (JSON.parse(localStorage.getItem('coach.draft') || '{}').exercises || []).some(e => e.name === n)", 2500, n); await self.wait(450); await self.check()

async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seed', type=int, default=1); ap.add_argument('--runder', type=int, default=12); ap.add_argument('--steg', type=int, default=45)
    ap.add_argument('--sim', default='alle', help=', '.join(SIM)); ap.add_argument('--scenario', default='alle', help="'alle' (standard), 'ingen', eller navn med komma"); ap.add_argument('--cpu', type=float, default=1, help='gjør CPU-en N ganger tregere (4 ligner en iPhone)')
    ap.add_argument('--streng', action='store_true'); ap.add_argument('-v', action='store_true')
    a = ap.parse_args(); sims = list(SIM) if a.sim == 'alle' else a.sim.split(',')
    names = list(SCEN) if a.scenario == 'alle' else [x for x in a.scenario.split(',') if x and x != 'ingen']
    jobs = [(n, 0, SCEN[n][0], SCEN[n][1]) for n in names] + [('seed %d %s' % (a.seed + k, sims[(a.seed + k - 1) % len(sims)]), a.seed + k, sims[(a.seed + k - 1) % len(sims)], None) for k in range(a.runder)]
    stub, allerr = open(os.path.join(HERE, 'stub.js'), encoding='utf-8').read(), []
    async with async_playwright() as p:
        b = await p.chromium.launch(**{**launch_args(), 'args': launch_args()['args'] + ['--disable-background-networking', '--disable-component-update']})
        for name, seed, sim, scen in jobs:
            c = await b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=1, is_mobile=True, has_touch=True)
            await c.add_init_script('window.__STUBOPT=%s;' % json.dumps({**SIM, **FAST}[sim]) + INIT)
            pg = await c.new_page(); await pg.route('**/stub.js', lambda r: r.fulfill(body=stub, content_type='text/javascript'))
            cdp = await c.new_cdp_session(pg)
            if a.cpu > 1: await cdp.send('Emulation.setCPUThrottlingRate', {'rate': a.cpu})
            f = Fuzz(pg, cdp, random.Random(seed), {**SIM, **FAST}[sim], name, a); f.sim = sim
            try: f.fixed = bool(scen); await (scen(f) if scen else f.run(a.steg))
            except Miss: pass
            except Exception as e: f.fail('testen-stoppet', '', repr(e)[:300])
            allerr += f.err; hard = [x for x in f.err if a.streng or not x['note']]
            print('%-26s %3d steg  %s' % (name, len(f.log), 'OK' if not hard else 'FEIL: ' + ', '.join('%s×%d' % x for x in collections.Counter(x['kind'] for x in hard).items())), flush=True)
            await c.close()
        await b.close()
    groups = collections.OrderedDict()
    for e in allerr: groups.setdefault((e['note'], e['kind']), []).append(e)
    for (note, kind), l in sorted(groups.items(), key=lambda x: x[0][0]):
        e = min(l, key=lambda x: x['n'])
        print('\n%s  %s  (%d ganger, i %s)' % ('MERKNAD' if note else 'FEIL', kind, len(l), ', '.join(sorted(set(x['run'] for x in l))[:6])))
        print('  %s, steg %d. Siste steg:' % (e['run'], e['n'])); [print('    ' + s) for s in e['log']]
        print('  forventet:', e['exp']); print('  faktisk:  ', e['act'])
    bad = [e for e in allerr if a.streng or not e['note']]
    print('\n%d runder, %d feil i %d typer, %d merknader' % (len(jobs), len(bad), len(set(e['kind'] for e in bad)), len(allerr) - len(bad)))
    sys.exit(1 if bad else 0)

# ---------- faste scenarioer: minste reproduksjon av hver feil ----------
async def s_nytt_sett(f):
    """+ Sett: feltet får fokus før det er gjort skrivebeskyttet, så iPhone-tastaturet kommer opp."""
    await f.setup(['Zz en']); await f.a_addset(0, 1, False); await f.check()
async def s_navn_sa_ark(f):
    """Markøren står i øvelsesnavnet når «+ Legg til øvelse» trykkes: når arket lukkes, får navnefeltet fokus igjen."""
    await f.setup(['Zz en']); f.note('trykk i øvelsesnavnet'); await f.tap('.exrow .exname'); await f.wait(400); await f.a_picker(dbl=False, name='Zz to'); await f.wait(900); await f.check()
async def s_okttype(f):
    """Øvelse lagt til før økttypen er valgt."""
    await f.setup(['Zz en'], None); await f.a_split('Push'); await f.check()
async def s_bytt_okttype(f):
    """Bytt økttype med to øvelser uten tall."""
    await f.setup(); await f.a_split('Pull'); await f.check()
async def s_ferdig_gjennom(f, sel='[data-lg="delex"]'):
    """«Ferdig» på talltastaturet lukker det ved berøring. Holdes fingeren litt (330 ms, eller kortere når telefonen henger), treffer klikket × bak tastaturet."""
    await f.setup(['Zz en', 'Zz to', 'Zz tre']); await f.a_type(0, 0, 'r', '5', 60); await f.wait(500)
    # Rull så «Fjern øvelse» på øvelse 3 ligger bak «Ferdig», slik det lett gjør når du skriver i øvelsen over
    await f.ev("s => { const v = document.getElementById('v-trening'), k = document.querySelector('.kpdone').getBoundingClientRect(), b = document.querySelector('.exrow[data-ex=\"2\"] ' + s).getBoundingClientRect(); v.scrollBy({ top: b.top + b.height / 2 - k.top - k.height / 2, behavior: 'instant' }) }", sel)
    await f.wait(300); f.note('trykk «Ferdig» på talltastaturet (fingeren nede i 330 ms), × på øvelse 3 ligger bak')
    p = await f.ev("(() => { const k = document.querySelector('.kpdone').getBoundingClientRect(), b = document.querySelector('.exrow[data-ex=\"2\"] [data-lg=delex]').getBoundingClientRect(); return [Math.max(k.left, b.left) / 2 + Math.min(k.right, b.right) / 2, k.top + k.height / 2, Math.min(k.right, b.right) - Math.max(k.left, b.left), b.top - k.top] })()")
    f.note('overlapp %d px bredt' % p[2]); await f.touch(p[0], p[1], int(os.environ.get('HOLD', 330))); await f.wait(300); await f.check()
async def s_hvile_tom(f):
    """× på hvilelinja ligger oppå «Tøm» nederst på siden: et dobbelttrykk tømmer hele økta uten spørsmål."""
    await f.setup(['Zz en']); await f.a_type(0, 0, 'r', '5', 60); await f.tap('.kp.in .kpdone'); await f.wait(400); await f.a_done(0, 0); await f.wait(300); await f.check()
    await f.ev("(() => { const c = document.querySelector('[data-lg=clear]').getBoundingClientRect(), x = document.querySelector('.restbtn.x').getBoundingClientRect(); document.getElementById('v-trening').scrollBy({ top: c.top + c.height / 2 - x.top - x.height / 2, behavior: 'instant' }) })()"); await f.wait(400)
    q = await f.ev("(() => { const r = document.querySelector('.restbtn.x').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2] })()")
    f.note('dobbelttrykk × på hvilelinja (bak: %s)' % await f.ev("(() => { const x = document.querySelector('.restbtn.x').getBoundingClientRect(), l = document.elementsFromPoint(x.left + x.width / 2, x.top + x.height / 2).find(e => !e.closest('.restbar')); return __fz.d(l) })()")); await f.touch(q[0], q[1], 25); await f.wait(120); await f.touch(q[0], q[1], 25); await f.wait(300)
    s = await f.st()
    if s['sheets']: f.fail('dobbelttrykk-×-traff-noe-annet', 'bare hvilen avsluttes', s['title'])
    await f.check('(hvile ×)')
async def s_heng_siffer(f):
    """Telefonen henger over 900 ms etter et tastetrykk: klikket som kommer etterpå, regnes som et nytt trykk."""
    await f.setup(['Zz en']); await f.open_field(0, 0, 'r'); f.note('skriv reps=8 mens siden henger i 950 ms')
    await f.ev("addEventListener('input', () => { const t = performance.now(); while (performance.now() - t < 950); }, { once: true })"); await f.keys('8', 60); f.m[0]['sets'][0][1] = '8'; await f.wait(1200); await f.check()
async def s_dobbel_sett(f):
    await f.setup(['Zz en']); await f.a_addset(0, 1, False); await f.a_addset(0, 1, False); await f.a_delset(0, 0, False, True); await f.check()
async def s_dobbel_ovelse(f):
    await f.setup(['Zz en', 'Zz to', 'Zz tre']); await f.a_delex(0, True); await f.check()
async def s_etter_ark(f):
    """Lukk Historikk og trykk + Sett med en gang."""
    await f.setup(['Zz en']); await f.tap('.exrow [data-lg="hist"]'); await f.sheet_open('Historikk'); await f.wait(500); q = await f.ev("__fz.point('.addset', 0, false)")
    f.note('lukk Historikk, trykk + Sett 250 ms etter'); await f.tap('#sheetHost .sheet-bg:not(.closing) #sheetClose'); await f.wait(40); await f.touch(q['x'], q['y'], 30); f.m[0]['sets'].append(['', '', False]); await f.check()
async def s_raske_siffer(f):
    """Første tall i økta: loggeren tegnes på nytt etter første siffer, det andre går til et løst felt."""
    await f.setup(['Zz en']); f.note('skriv reps=12 uten pause'); await f.open_field(0, 0, 'r')
    await f.ev("['1','2'].forEach(k => document.querySelector('.kp [data-kpk=\"' + k + '\"]').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true })))")   # to trykk før neste tegning, som når telefonen henger
    f.m[0]['sets'][0][1] = '12'; await f.wait(200); await f.check()
async def s_bruk_etter_tall(f):
    """«Bruk» blir stående etter at du har skrevet et tall, og overskriver det."""
    await f.setup(['Zz en']); await f.a_type(0, 0, 'r', '5', 60)
    n = await f.ev("document.querySelectorAll('.logger .expchip:not(.on):not(.sugg)').length")
    for k in range(n):
        await f.add_chip('.logger .expchip:not(.on):not(.sugg)', ''); await f.wait(700); await f.check()
        if await f.ev("!!document.querySelector('[data-lg=userec]:not([disabled])')"): break
    i = await f.ev("(() => { const b = document.querySelector('[data-lg=userec]:not([disabled])'); return b ? +b.closest('[data-ex]').dataset.ex : -1 })()")
    if i < 0: f.note('ingen forslag i testdata'); return
    await f.a_type(i, 0, 'r', '3', 60); await f.wait(200)
    # «Bruk» kan stå igjen, men skal bare fylle tomme felt og aldri endre det brukeren har skrevet
    r = await f.ev("i => { const b = document.querySelector('.exrow[data-ex=\"' + i + '\"] [data-lg=userec]:not([disabled])'); if (b) b.click(); return JSON.parse(localStorage.getItem('coach.draft')).exercises[i].sets[0].r }", i)
    if r != '3': f.fail('forslag-overskrev-tall', 'reps=3 står', r)
async def s_lagre_skriv(f):
    """Skriv reps mens lagringen venter på databasen."""
    await f.setup(['Zz en']); await f.a_type(0, 0, 'r', '5', 60); await f.a_lagre(True)
async def s_autolagring(f):
    """40 min pause, åpne appen, skriv reps mens autolagringen venter på databasen."""
    await f.setup(['Zz en', 'Zz to']); await f.a_type(0, 0, 'r', '5', 60); await f.a_type(1, 0, 'w', '20', 60); await f.tap('.kp.in .kpdone'); f.r.choice = lambda l, c=f.r.choice: 2700 if l == [400, 2300, 2700] else c(l); await f.a_auto(True)
async def s_autolagring_rolig(f):
    await f.setup(['Zz en', 'Zz to']); await f.a_type(0, 0, 'r', '5', 60); await f.a_type(1, 0, 'w', '20', 60); await f.tap('.kp.in .kpdone'); await f.a_auto(False)
async def s_fjernutkast(f):
    await f.setup(['Zz en']); await f.a_type(0, 0, 'r', '5', 60); await f.a_fjern()
async def s_fjern_likt(f):
    """Samme utkast, bare nyere, fra databasen: HTML-en er lik, så knappene er bundet til det gamle objektet."""
    await f.setup(['Zz en']); await f.wait(5200); f.note('databasen har samme utkast med nyere tid; appen åpnes på nytt')
    await f.ev("() => { const d = JSON.parse(localStorage.getItem('coach.draft')); d.updatedAt = Date.now() + 500; window.__remote('meta', 'draft', { draft: d, savedAt: '' }); }")
    await f.boot(reload=True); await f.wait(3500); await f.a_type(0, 0, 'r', '9', 60); await f.check()
async def s_ekko_under_trykk(f):
    """Et ekko fra databasen kommer mens fingeren ligger på en knapp, etter at du har skrevet et tall."""
    await f.setup(['Zz en', 'Zz to']); await f.a_type(0, 0, 'r', '5', 60); await f.wait(300); await f.a_type(0, 0, 'w', '20', 60); f.note('Ferdig på talltastaturet'); await f.tap('.kp.in .kpdone'); await f.wait(500)
    q = await f.pt('.exrow[data-ex="1"] .addset'); f.note('hold + Sett mens databasen melder om en endring')
    await f.cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': q['x'], 'y': q['y']}]}); await f.ev("window.__remote('meta', 'garminSync', { lastSync: new Date().toISOString() })"); await f.wait(900)
    await f.cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await f.wait(100)
    s = await f.st(); f.m = copy.deepcopy(s['draft'])
    for x in s['ios']: f.fail('ios-trykk-mistet', 'knappen under fingeren skal ikke byttes ut mens den holdes', x, note=True)
SCEN = {'nytt_sett': (s_nytt_sett, 'vanlig'), 'navn_sa_ark': (s_navn_sa_ark, 'vanlig'), 'ferdig_gjennom': (s_ferdig_gjennom, 'vanlig'), 'hvile_tom': (s_hvile_tom, 'vanlig'), 'heng_siffer': (s_heng_siffer, 'vanlig'), 'okttype': (s_okttype, 'vanlig'), 'bytt_okttype': (s_bytt_okttype, 'vanlig'), 'dobbel_sett': (s_dobbel_sett, 'vanlig'), 'dobbel_ovelse': (s_dobbel_ovelse, 'vanlig'),
        'etter_ark': (s_etter_ark, 'vanlig'), 'raske_siffer': (s_raske_siffer, 'vanlig'), 'bruk_etter_tall': (s_bruk_etter_tall, 'vanlig'), 'lagre_skriv': (s_lagre_skriv, 'fast'), 'autolagring': (s_autolagring, 'fast'),
        'autolagring_rolig': (s_autolagring_rolig, 'fast'), 'fjernutkast': (s_fjernutkast, 'fastfjern'), 'fjern_likt': (s_fjern_likt, 'fastfjern'), 'ekko_under_trykk': (s_ekko_under_trykk, 'ekko')}
SCEN = {k: (v[1], v[0]) for k, v in SCEN.items()}
asyncio.run(main())
