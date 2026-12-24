/* Øvelsessøket skal tåle skrivefeil, norsk/engelsk om hverandre og vanlige kallenavn. */
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const C = require('../src/core.js'), w = {};
for (const f of ['exercises-db.js', 'exercises.js']) new Function('window', 'module', fs.readFileSync(path.join(__dirname, '..', 'src', f), 'utf8')).call(w, w, undefined);
const L = w.COACH_EXERCISES.list, forst = (q, n = 3) => C.exSearch(L, q).list.slice(0, n).map(x => x.name);
const PAR = { 'Side delts cabel': 'Cable lateral raise', 'side delt kabel': 'Cable lateral raise', 'sidehev kabel': 'Cable lateral raise', 'lateral rase cable': 'Cable lateral raise', 'side delts maskin': 'Machine lateral raise', 'side delts': 'Lateral raise',
  'benkpres': 'Bench press', 'nedtrekk': 'Lat pulldown', 'latt pulldown': 'Lat pulldown', 'beinpress': 'Leg press', 'knebøyy': 'Back squat', 'rear delts cabel': 'Cable rear delt fly', 'hammer crul': 'Hammer curl', 'tricep pushdwon': null };
module.exports = { forst, PAR, L };
test('øvelsessøk finner øvelsen med skrivefeil og andre navn', () => { for (const [q, n] of Object.entries(PAR)) { const f = forst(q); assert.ok(n ? f.includes(n) : f.length, q + ' → ' + f.join(', ')); } });
test('øvelsessøk gir ingenting på tull', () => { for (const q of ['qwxzy', 'pizza', '']) assert.equal(C.exSearch(L, q).list.length, 0, q + ': ' + forst(q)); });
