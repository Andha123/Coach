  /* ---------- Myke bytter ----------
   * Settes inn i app.js på merket MYKT av build.js. Alt innhold som byttes på skjermen, går rolig over i det nye:
   * det som er likt står i ro, det som er flyttet glir på plass, det nye tones inn og det gamle tones ut i et eget lag over siden
   * (.mykspok). Bare opacity og translate, aldri i veien for et trykk, og alt kan avbrytes: neste bytte fortsetter fra der
   * det forrige var. Ved redusert bevegelse brukes bare en kort toning mellom fanene. */
  var MYK_INN = 'cubic-bezier(.3, .4, .4, 1)', MYK_GLI = 'cubic-bezier(.35, .3, .2, 1)', MYK_FLYTT = 900;
  /* Hva neste tegning skyldes: { dir: 1 framover / -1 bakover, dyp: hvor finmasket, topp: siden begynner øverst }. */
  var mykValg = null;
  function mykNeste(o) { mykValg = MOTION ? o : null; }
  function mykSynlig(r) { return r.height > 0 && r.width > 0 && r.bottom > 0 && r.top < window.innerHeight; }
  function mykFlate(el) {
    if (!MOTION || !el || !el.animate || document.hidden) return null;
    var v = el.closest('.view'); if (!v || v.hidden || v.classList.contains('chatview') || document.querySelector('.splash:not(.out), .onb')) return null;
    if (document.documentElement.classList.contains('pg-covered')) return null;
    /* Mens du skriver i et felt på siden, skal ingenting bevege seg. */
    var a = document.activeElement; return a && v.contains(a) && /^(INPUT|TEXTAREA)$/.test(a.tagName) && !/^(checkbox|radio|button)$/.test(a.type) && !v.querySelector('.kpfocus') ? null : v;
  }

  /* --- Sammenligning av gammelt og nytt innhold --- */
  function mykNokkel(n) { var d = n.dataset || {}; return d.exid || d.setid || d.item || d.meal || d.slotk || d.pid || d.rid || d.wid || n.id || ''; }
  function mykSamme(a, b) { return a.tagName === b.tagName && mykNokkel(a) === mykNokkel(b) && (a.classList[0] || '') === (b.classList[0] || ''); }
  function mykLik(a, b) {
    if (a === b || a.isEqualNode(b)) return true;
    if (/^(INPUT|TEXTAREA)$/.test(a.tagName)) return a.type === b.type && a.value === b.value;
    /* Velgere får en markør som glir (segGli); ringer og stolper har sin egen bevegelse i setHTML. */
    return !mykSamme(a, b) ? false : a.classList.contains('seg') ? a.textContent === b.textContent : a.classList.contains('bar') || !!(a.querySelector && a.tagName === 'svg' && a.querySelector('.arc') && b.querySelector('.arc'));
  }
  function mykBarn(n) { return Array.prototype.filter.call(n.children, function (c) { return !c.classList.contains('xscene') && !/^(DATALIST|STYLE|SCRIPT)$/.test(c.tagName); }); }
  function mykTekst(n) { for (var t = '', c = n.firstChild; c; c = c.nextSibling) if (c.nodeType === 3) t += c.data; return t.trim(); }
  function mykRekke(gml, nye, dyp) {
    var brukt = [], p = 0, L = [];
    nye.forEach(function (n) {
      var j = -1, k = mykNokkel(n), i;
      for (i = p; i < gml.length && i < p + 8; i++) if (!brukt[i] && gml[i].tagName === n.tagName && mykLik(gml[i], n)) { j = i; break; }
      if (j < 0) for (i = k ? 0 : p; i < gml.length; i++) if (!brukt[i] && mykSamme(gml[i], n)) { j = i; break; }
      if (j < 0) { L.push({ n: n }); return; }
      brukt[j] = 1; if (j >= p) p = j + 1;
      L.push(mykPar(gml[j], n, dyp));
    });
    gml.forEach(function (o, i) { if (!brukt[i]) L.push({ o: o, r: o.getBoundingClientRect(), p: o.parentElement }); });
    return L;
  }
  function mykPar(o, n, dyp) {
    var x = { o: o, n: n, r: o.getBoundingClientRect(), p: o.parentElement };
    if (mykLik(o, n)) { x.lik = 1; return x; }
    if (!mykSynlig(x.r) && x.r.height) { x.lik = 1; return x; }
    if (dyp > 0 && n.children.length && o.children.length && o.tagName !== 'svg' && o.tagName !== 'BUTTON' && o.tagName !== 'TR' && mykTekst(o) === mykTekst(n)) x.kids = mykRekke(mykBarn(o), mykBarn(n), dyp - 1);
    return x;
  }
  function mykTell(L) { return L.reduce(function (s, x) { return s + (x.kids ? mykTell(x.kids) : x.lik ? 0 : 1); }, 0); }

  /* --- Laget med det gamle innholdet --- */
  function mykLag(v) {
    var lag = document.createElement('div'); lag.className = 'mykspok'; lag.setAttribute('aria-hidden', 'true'); lag.inert = true;
    lag._skall = new Map(); lag._v = v; return lag;
  }
  function mykRens(n) { ['id', 'data-exid', 'data-setid', 'data-ex', 'data-set', 'data-key'].forEach(function (a) { n.removeAttribute(a); }); }
  /* Tomme kopier av foreldrene (uten egen boks), så stilene som avhenger av dem fortsatt gjelder. */
  function mykSkall(lag, p, topp) {
    if (!p) return topp && topp !== p ? mykSkall(lag, topp, null) : lag;
    if (lag._skall.has(p)) return lag._skall.get(p);
    var c = p.cloneNode(false); mykRens(c); c.removeAttribute('style'); c.classList.add('mykskall'); if (c.classList.contains('view')) c.hidden = true;
    lag._skall.set(p, c); (p === lag._v ? lag : mykSkall(lag, p.parentElement, topp)).appendChild(c); return c;
  }
  function mykLegg(lag, base, topp, x, node) {
    var n = node || x.o, r = x.r, h = mykSkall(lag, x.p, topp);
    if (n.tagName === 'TR') { var tb = document.createElement('table'), tw = x.td || []; tb.className = 'items mykdel'; tb.appendChild(document.createElement('tbody')).appendChild(n); Array.prototype.forEach.call(n.children, function (c, i) { if (tw[i]) { c.style.width = tw[i] + 'px'; c.style.boxSizing = 'border-box'; } }); n = tb; }
    n.classList.add('mykdel');
    var s = n.style; s.left = (r.left - base.left) + 'px'; s.top = (r.top - base.top) + 'px'; s.width = r.width + 'px'; s.height = r.height + 'px';
    if (x.op !== undefined && x.op < 1) s.opacity = x.op;
    h.appendChild(n); return n;
  }
  /* Høye lister: bare det som synes, deles opp i sine synlige barn (et lag på titusener av punkter er tungt på iPhone). */
  function mykSynlige(n, r, ut, dyp) {
    if (!mykSynlig(r)) return;
    if (r.height < window.innerHeight * 1.4 || !dyp || !n.children.length) { ut.push([n, r]); return; }
    mykBarn(n).forEach(function (c) { mykSynlige(c, c.getBoundingClientRect(), ut, dyp - 1); });
  }

  function mykStopp(n) { if (n._mykT) { n._mykT.cancel(); n._mykT = null; } }
  function mykGli(n, dy, dx) {
    mykStopp(n);
    var a = n._mykT = n.animate([{ translate: (dx || 0) + 'px ' + dy.toFixed(1) + 'px' }, { translate: '0px 0px' }], { duration: Math.abs(dy) > 300 ? 320 : 240, easing: MYK_GLI });
    a.onfinish = function () { if (n._mykT === a) n._mykT = null; };
  }
  function mykInn(n, dx) {
    var a = n.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: MYK_INN }); n._mykO = a;
    a.onfinish = function () { if (n._mykO === a) n._mykO = null; };
    if (dx) mykGli(n, 0, dx);
  }
  /* Hvor langt en rad er fra plassen sin akkurat nå (brukes når siden skal rulles til den). */
  function mykAvvik(n) { var y = 0; for (; n && n !== document.body; n = n.parentElement) if (n._mykT) y += parseFloat((getComputedStyle(n).translate || '').split(' ')[1]) || 0; return y; }

  /* Inngangsanimasjoner i CSS (stolper som vokser, kort som stiger) hører til første visning, ikke til hver ny tegning. */
  function mykFerdig(n) {
    if (!n.getAnimations || !window.CSSAnimation) return;
    n.getAnimations({ subtree: true }).forEach(function (a) { if (a instanceof CSSAnimation && isFinite(a.effect.getComputedTiming().endTime)) a.cancel(); });
  }
  /* Før: mål det som står der. gml er elementene på skjermen, nye er de som kommer (samme elementer hvis de beholdes). */
  function mykFor(el, gml, nye) {
    var v = mykFlate(el), o = mykValg || {}; mykValg = null; if (!v) return null;
    var dyp = o.dyp === undefined ? 7 : o.dyp, L;
    do { L = mykRekke(gml, nye, dyp); } while (dyp-- > 0 && mykTell(L) > 28);
    if (!mykTell(L)) return null;
    var st = { v: v, el: el, o: o, L: L };
    (function les(M) { M.forEach(function (x) {
      if (!x.o) return;
      if (x.o._mykO) x.op = +getComputedStyle(x.o).opacity;
      if (x.kids) return les(x.kids);
      if (x.lik) return;
      x.ut = []; mykSynlige(x.o, x.r, x.ut, 3);
      x.ut = x.ut.map(function (q) { return { o: q[0], r: q[1], p: q[0].parentElement, op: x.op, td: q[0].tagName === 'TR' ? Array.prototype.map.call(q[0].children, function (c) { return c.getBoundingClientRect().width; }) : null }; });
    }); })(L);
    return st;
  }
  /* Etter: siden er tegnet og rullet dit den skal. Mål alt først, sett så i gang alle bevegelsene samlet. */
  function mykEtter(st) {
    if (!st) return;
    var v = st.v, dir = st.o.dir || 0, gli = [], inn = [], ut = [], kant = [];
    function nyInn(n, r) { var Q = []; mykSynlige(n, r, Q, 3); Q.forEach(function (q) { inn.push(q[0]); }); }
    (function gaa(M, pdy) { M.forEach(function (x) {
      if (!x.n) { ut.push.apply(ut, x.ut || []); return; }
      var r = x.n.getBoundingClientRect(); if (!x.r) { nyInn(x.n, r); return; }
      var dy = x.r.top - r.top, rel = dy - pdy, synes = mykSynlig(r) || mykSynlig(x.r);
      if (!synes) return;
      if (!x.lik && !x.kids) { ut.push.apply(ut, x.ut || []); nyInn(x.n, r); return; }
      if (Math.abs(rel) >= 1) { if (Math.abs(dy) <= MYK_FLYTT && x.r.height) gli.push([x.n, rel]); else { nyInn(x.n, r); return; } } else dy = pdy;
      if (!x.kids) return;
      /* Kortet ble lavere: den gamle nedre delen av selve kortet tones bort i stedet for å klippes av. */
      if (x.r.height - r.height > 8) { var cs = getComputedStyle(x.n); if (cs.backgroundImage !== 'none' || !/^(transparent|rgba\(0, 0, 0, 0\))$/.test(cs.backgroundColor)) kant.push([x, r.height]); }
      gaa(x.kids, dy);
    }); })(st.L, 0);
    if (!inn.length && !ut.length && !gli.length) return;
    /* Bare hele flater flyttes sidelengs. Tall og korte tekster tones på stedet; ellers ser man dobbelt. */
    var grov = st.o.dyp !== undefined, main = v.parentElement, base = main.getBoundingClientRect();
    function vis(lag, x, foran) {
      if (foran) main.insertBefore(lag, foran); else main.appendChild(lag);
      /* Zoom (stor tekst, lange tall i ringen): boksene fikk feil størrelse og plass. Rett opp etter én måling. */
      { var B = lag.querySelectorAll('.mykdel'), W = Array.prototype.map.call(B, function (b) { return b.getBoundingClientRect().width / (parseFloat(b.style.width) || 1); }); Array.prototype.forEach.call(B, function (b, i) { if (Math.abs(W[i] - 1) > .01) ['left', 'top', 'width', 'height'].forEach(function (p) { b.style[p] = parseFloat(b.style[p]) / W[i] + 'px'; }); }); }
      var a = lag.animate([{ opacity: 1, translate: '0px 0px' }, { opacity: 0, translate: -x + 'px 0px' }], { duration: 180, easing: MYK_INN, fill: 'forwards' }), bort = function () { lag.remove(); };
      a.onfinish = a.oncancel = bort; setTimeout(bort, 1500);
    }
    if (kant.length) {
      /* Ligger bak siden, så radene som glir oppover, ikke dekkes. */
      var bak = mykLag(v); bak.classList.add('mykbak');
      kant.forEach(function (k) { var c = mykLegg(bak, base, st.el, k[0], k[0].n.cloneNode(false)); mykRens(c); c.style.clipPath = 'inset(' + Math.max(0, k[1] - 14) + 'px -4px -8px -4px)'; });
      vis(bak, 0, main.firstChild);
    }
    if (ut.length) {
      var lag = mykLag(v); ut.forEach(function (x) { mykStopp(x.o); mykLegg(lag, base, st.el, x); });
      vis(lag, grov ? dir * 12 : 0);
    }
    inn.forEach(function (n) { mykInn(n, grov || n.closest('.datenav') ? dir * 14 : 0); });
    gli.forEach(function (g) { mykGli(g[0], g[1]); });
  }
  /* Endringer rett i siden (økta, forklaringer som åpnes): de samme elementene måles før og etter. */
  function mykRundt(el, fn) {
    var v = mykFlate(el); if (!v) { mykValg = null; return fn(); }
    var antall = 0;
    function les(p, dyp) { return mykBarn(p).map(function (o) {
      var x = { o: o, r: o.getBoundingClientRect(), p: p, op: o._mykO ? +getComputedStyle(o).opacity : undefined }; antall++;
      if (mykSynlig(x.r)) { if (dyp && antall < 400 && o.tagName !== 'svg' && o.tagName !== 'BUTTON' && !o.classList.contains('setrow')) x.kids = les(o, dyp - 1); } else x.borte = !x.r.height;
      return x; }); }
    var L = les(el, 7), svar = fn(), st = { v: v, el: el, o: {}, L: [] };
    st.L = (function par(M, p) {
      var kjent = new Set(M.map(function (x) { return x.o; })), S = [];
      M.forEach(function (x) {
        if (x.o.parentElement !== p || !el.contains(x.o)) { if (mykSynlig(x.r)) S.push({ o: x.o, r: x.r, p: x.p, ut: [x] }); return; }
        mykStopp(x.o);
        if (x.borte) { if (x.o.offsetHeight) S.push({ n: x.o }); return; }
        /* Ble skjult i stedet for fjernet («Hvorfor»): en kopi tones ut der den sto. */
        if (mykSynlig(x.r) && !x.o.getClientRects().length) { var k = x.o.cloneNode(true); k.hidden = false; S.push({ o: k, r: x.r, p: x.p, ut: [{ o: k, r: x.r, p: x.p }] }); return; }
        x.n = x.o; if (x.kids) x.kids = par(x.kids, x.o); else x.lik = 1; S.push(x);
      });
      mykBarn(p).forEach(function (n) { if (!kjent.has(n)) S.push({ n: n }); });
      return S;
    })(L, el);
    mykEtter(st); return svar;
  }

  /* --- Velgere: markøren glir til det nye valget, også når raden tegnes på nytt underveis --- */
  var segNaa = null;
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.seg > button'), seg = b && b.parentElement; if (!b || !MOTION || !b.animate) return;
    var fra = seg.querySelector('[aria-pressed="true"]'); if (!fra || fra === b) return;
    var att = Array.prototype.filter.call(b.attributes, function (a) { return /^data-/.test(a.name); })[0], i = Array.prototype.indexOf.call(seg.children, fra), p = seg.querySelector('.segmark');
    var r = (p || fra).getBoundingClientRect(), s = seg.getBoundingClientRect();
    segNaa = { b: b, q: att ? '.seg > button[' + att.name + '="' + CSS.escape(att.value) + '"]' : '', rot: b.closest('.view, .sheet, .page') || document.body, x: r.left - s.left, w: r.width, i: i, t: 0 };
    requestAnimationFrame(segSteg);
  }, true);
  function segSteg(naa) {
    var g = segNaa; if (!g) return; if (!g.t) g.t = naa;
    var gaatt = naa - g.t; if (gaatt >= 260) { segNaa = null; return; }
    if (!g.m || !g.m.isConnected) {
      var b = g.b.isConnected ? g.b : g.q ? g.rot.querySelector(g.q) : null;
      if (b && b.getAttribute('aria-pressed') === 'true') segGli(b, g, gaatt); else if (gaatt > 120) { segNaa = null; return; }
    }
    requestAnimationFrame(segSteg);
  }
  /* Raden ble tegnet på nytt mens markøren var på vei: sett den tilbake med en gang, før noe rekker å vises. */
  function segFest() { var g = segNaa, q = g && g.t && g.q && !(g.m && g.m.isConnected) && g.rot.querySelector(g.q); if (q && q.getAttribute('aria-pressed') === 'true') segGli(q, g, Math.max(0, performance.now() - g.t)); }
  function segGli(b, g, gaatt) {
    var seg = b.parentElement, s = seg.getBoundingClientRect(), r = b.getBoundingClientRect(), c = getComputedStyle(b), m = document.createElement('i'), fra = seg.children[g.i], k = seg.offsetWidth / s.width || 1;
    if (!r.width || Math.abs(r.left - s.left - g.x) < 1) { segNaa = null; return; }
    var gml = seg.querySelector('.segmark'); if (gml) gml.remove();
    m.className = 'segmark'; m.setAttribute('aria-hidden', 'true');
    m.style.cssText = 'left:' + ((r.left - s.left) * k - seg.clientLeft) + 'px;top:' + ((r.top - s.top) * k - seg.clientTop) + 'px;width:' + b.offsetWidth + 'px;height:' + b.offsetHeight + 'px';
    ['backgroundColor', 'backgroundImage', 'borderRadius', 'boxShadow'].forEach(function (p) { m.style[p] = c[p]; });
    var farge = c.color, fra0 = fra && fra !== b ? getComputedStyle(fra).color : farge, o = { duration: 240, easing: MYK_GLI };
    seg.classList.add('segglir'); seg.appendChild(m); g.m = m;
    var A = [m.animate([{ transform: 'translateX(' + ((g.x - (r.left - s.left)) * k).toFixed(1) + 'px) scaleX(' + (g.w / r.width).toFixed(4) + ')' }, { transform: 'none' }], o), b.animate([{ color: fra0 }, { color: farge }], o)];
    if (fra && fra !== b) A.push(fra.animate([{ color: farge }, { color: fra0 }], o));
    A.forEach(function (a) { a.currentTime = gaatt; });
    A[0].onfinish = A[0].oncancel = function () { m.remove(); if (!seg.querySelector('.segmark')) seg.classList.remove('segglir'); };
  }

  /* --- Faner: den gamle glir og tones ut mens den nye kommer fra siden man bytter mot --- */
  function mykFane(ut, inn, dir) {
    if (!inn.animate) return;
    var kort = !MOTION, X = kort ? 0 : dir * 22;
    function stilling(v, o, x) { if (!v._faneA) return [o, x]; var c = getComputedStyle(v), r = [+c.opacity, parseFloat(c.translate) || 0]; v._faneA.onfinish = null; v._faneA.cancel(); v._faneA = null; return r; }
    var a = ut && ut !== inn ? stilling(ut, 1, 0) : null, b = stilling(inn, 0, X);
    if (a) {
      ut.classList.add('fanut');
      var A = ut._faneA = ut.animate([{ opacity: a[0], translate: a[1] + 'px 0px' }, { opacity: 0, translate: -X + 'px 0px' }], { duration: kort ? 100 : 170, easing: MYK_INN, fill: 'forwards' });
      A.onfinish = function () { if (ut._faneA !== A) return; ut._faneA = null; ut.classList.remove('fanut'); A.cancel(); };
    }
    inn.classList.remove('fanut');
    var B = inn._faneA = inn.animate([{ opacity: b[0], translate: b[1] + 'px 0px' }, { opacity: 1, translate: '0px 0px' }], { duration: kort ? 120 : 240, easing: MYK_INN });
    B.onfinish = function () { if (inn._faneA === B) inn._faneA = null; };
  }

  /* --- Utvid/lukk med <details> på sidene --- */
  document.addEventListener('click', function (e) {
    var s = e.target.closest && e.target.closest('summary'), d = s && s.parentElement; if (!d || d.tagName !== 'DETAILS' || e.defaultPrevented || !d.closest('.view') || !mykFlate(d)) return;
    e.preventDefault(); mykRundt(d.closest('.view'), function () { d.open = !d.open; });
  });
