"""Synk i den ekte appen, med tregt nett (250 ms) og sanntidsekko i den falske Supabase.
Teller tegninger og henting mens kladden til økta lagres, og sletter to måltider raskt etter hverandre.
Krever mk.py --siste 0 og en testserver (PORT)."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
from common import URL, launch_args

NETT = """
;(function(){
  var make = window.supabase.createClient, NET = window.__net = { lat: 250, online: true, reads: 0, writes: 0, subs: [] };
  window.supabase.createClient = function(){
    var c = make(), from = c.from;
    c.from = function(t){ var q = from(t), single = q.maybeSingle, range = q.range, upsert = q.upsert, then = q.then;
      function slow(kind, go){ if (t !== 'docs') return go(); NET[kind]++;
        if (!NET.online) return Promise.resolve({ data: null, error: { message: 'Failed to fetch', code: '' }, status: 0 });
        return new Promise(function(r){ setTimeout(function(){ Promise.resolve(go()).then(function(v){ v = JSON.parse(JSON.stringify(v)); setTimeout(function(){ r(v); }, NET.lat / 2); }); }, NET.lat / 2); }); }
      q.maybeSingle = function(){ return slow('reads', function(){ return single(); }); };
      q.range = function(a, b){ return slow('reads', function(){ return range(a, b); }); };
      q.upsert = function(row){ row = JSON.parse(JSON.stringify(row)); return slow('writes', function(){ var r = upsert(row); setTimeout(function(){ NET.subs.forEach(function(f){ f({ eventType: 'UPDATE', new: JSON.parse(JSON.stringify(row)), old: {} }); }); }, 120); return r; }); };
      q.then = function(a, b){ return slow('writes', function(){ return new Promise(function(r){ then.call(q, r); }).then(function(r){ if (q._up && r.data && r.data.length) { var row = JSON.parse(JSON.stringify(Object.assign({ col: q._col, id: q._id }, q._up))); setTimeout(function(){ NET.subs.forEach(function(f){ f({ eventType: 'UPDATE', new: row, old: {} }); }); }, 120); } return r; }); }).then(a, b); };
      return q; };
    c.channel = function(){ var o = { on: function(a, b, f){ NET.subs.push(f); return o; }, subscribe: function(f){ if (f) f('SUBSCRIBED'); return o; } }; return o; };
    return c; };
})();"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        c = await b.new_context(viewport={'width': 393, 'height': 852}, is_mobile=True, has_touch=True, bypass_csp=True)
        await c.add_init_script("localStorage.setItem('coach.xmasHello.2026','1'); window.__r = 0;")
        pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        async def stub(route):
            r = await route.fetch(); await route.fulfill(response=r, body=await r.text() + NETT)
        async def index(route):
            r = await route.fetch(); t = await r.text(); assert 'function render() {' in t
            await route.fulfill(response=r, body=t.replace('function render() {', 'function render() { window.__r++;', 1))
        await pg.route('**/stub.js', stub); await pg.route('**/index.html', index)
        await pg.goto(URL); await pg.wait_for_timeout(5000)
        ev = pg.evaluate

        # 1) To måltider slettes raskt etter hverandre
        day = "(() => { const d = window.__D().days, k = Object.keys(d).sort().pop(); return [k, d[k].meals.length]; })()"
        await ev("""(() => { const d = window.__D().days, k = new Date(), s = k.getFullYear() + '-' + String(k.getMonth()+1).padStart(2,'0') + '-' + String(k.getDate()).padStart(2,'0');
          const src = Object.values(d).filter(x => (x.meals||[]).length).pop(); const day = d[s] = d[s] || { date: s, meals: [] };
          day.meals = ['A','B','C'].map((n, i) => Object.assign(JSON.parse(JSON.stringify(src.meals[0])), { id: 'mx' + i, name: 'Test ' + n, type: ['frokost','lunsj','middag'][i] }));
          window.__net.subs.forEach(f => f({ eventType: 'UPDATE', new: { col: 'days', id: s, data: day, updated_at: '2020-01-01T00:00:00Z' }, old: {} })); })()""")
        await pg.wait_for_timeout(2500)
        n0 = await ev("document.querySelectorAll('[data-delmeal]').length")
        await ev("(() => { ['mx0','mx1'].forEach(id => document.querySelector('[data-delmeal=\"' + id + '\"]').click()); })()")
        await pg.wait_for_timeout(3000)
        print('slett to måltider: knapper', n0, '-> igjen i databasen (skal være 1):', (await ev(day))[1], '| på skjermen:', await ev("document.querySelectorAll('[data-delmeal]').length"))

        # 2) Kladden til økta lagres mens profilsiden/treningen vises
        await pg.tap('nav.tabs >> text=Trening'); await pg.wait_for_timeout(1200)
        sp = await pg.query_selector('[data-split="Push"]')
        if sp: await sp.tap()
        await pg.wait_for_timeout(800)
        await ev("(() => { const b = document.querySelector('#v-trening [data-lg=\"tplall\"]'); if (b) b.click(); })()")
        await pg.wait_for_timeout(4500)
        await ev("window.__r = 0; window.__net.reads = 0; window.__net.writes = 0")
        n = await ev("document.querySelectorAll('#v-trening .setrow input').length")
        for i in range(6):
            await ev("""(i) => { const f = [...document.querySelectorAll('#v-trening .setrow input[data-f="r"]')][i]; f.value = String(5 + i); f.dispatchEvent(new Event('input', { bubbles: true })); }""", i)
            await pg.wait_for_timeout(3600)
        print('6 tall i loggen (%d felt): tegninger' % n, await ev('window.__r'), '| hentinger', await ev('window.__net.reads'), '| skrivinger', await ev('window.__net.writes'))

        # 3) Uten nett: slett det siste måltidet, last siden på nytt, få nettet tilbake
        await pg.tap('nav.tabs >> text=I dag'); await pg.wait_for_timeout(600)
        await ev("window.__net.online = false")
        await ev("(() => { const b = document.querySelector('[data-delmeal]'); if (b) b.click(); })()"); await pg.wait_for_timeout(1500)
        print('uten nett: på skjermen', await ev("document.querySelectorAll('[data-delmeal]').length"), '| melding:', await ev("(document.querySelector('#toastHost') || {}).innerText"))
        await pg.reload(); await pg.wait_for_timeout(5000)
        print('etter ny start med nett: i databasen (skal være 0)', (await ev(day))[1], '| på skjermen', await ev("document.querySelectorAll('[data-delmeal]').length"))
        print('feil:', errs[:3]); await b.close()
asyncio.run(main())
