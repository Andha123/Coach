// Slår sammen restaurantmenyene i data/rest/*.json til src/restaurants.js (window.COACH_REST).
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, 'data', 'rest');
const all = { chains: {}, items: [] };
fs.readdirSync(dir).filter(f => f.endsWith('.json')).sort().forEach(f => {
  const d = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  Object.assign(all.chains, d.chains); all.items.push(...d.items);
});
const ids = new Set(); all.items.forEach(i => { if (ids.has(i.id)) throw new Error('Dobbel id ' + i.id); ids.add(i.id); });
fs.writeFileSync(path.join(__dirname, 'src', 'restaurants.js'),
  '/* Restaurantmenyer med næringsinnhold fra kjedenes egne tabeller. Lages av tools-mkrest.js fra data/rest/. */\nwindow.COACH_REST = ' + JSON.stringify(all) + ';\n');
console.log('src/restaurants.js', Object.keys(all.chains).length, 'kjeder', all.items.length, 'retter');
