/* Syntetiske testdata for tests/test.js. Oppdiktede varer og merker – aldri ekte brukerdata (repoet er offentlig).
 * Tallene er valgt slik at summene i testene går opp:
 *  - Yoghurtbowl (1 porsjon): 300 g yoghurt + 30 g proteinpulver + 30 g havregryn + 100 g bær + 10 g peanøttsmør
 *    = 176,1 + 114 + 110,7 + 47 + 60,2 = 508,0 kcal; protein 57,72; karbo 45,66; fett 10,66.
 *  - Kyllingpasta (5 porsjoner): 1060 g kylling + 400 g pasta + 150 g revet ost
 *    = 1123,6 + 1388 + 602,1 = 3113,7 kcal; protein 243,8 + 48 + 31,2 = 323 (64,6 per porsjon).
 *  - Egg: 235 g med skall × 88 % = 206,8 g × 149 kcal/100 = 308,13 kcal. */
function product(id, name, per100, extra) {
  return Object.assign({ id, name, brand: '', aliases: [], basis: 'g', state: 'ferdig', status: 'offentlig', per100, source: { type: 'offentlig', name: 'Testdata' } }, extra || {});
}

const products = [
  product('havregryn', 'Havregryn', { kcal: 369, protein: 13, carbs: 59, fat: 7, fiber: 10 }),
  product('egg-ra', 'Egg, rå', { kcal: 149, protein: 13, carbs: 0.7, fat: 10.6 }, { edibleFactor: 0.88 }),
  product('jasminris-torr', 'Jasminris, tørr', { kcal: 355, protein: 7, carbs: 79, fat: 0.6 }),
  product('jasminris-kokt', 'Jasminris, kokt', { kcal: 115, protein: 2.4, carbs: 25, fat: 0.3 }),
  product('testmerke-karamellsaus', 'Karamellsaus uten sukker', { kcal: 79, protein: 0.5, carbs: 25, fat: 1 }, { brand: 'Alfamerke', status: 'etikett', polyols: 20 }),
  product('smor', 'Smør', { kcal: 744, protein: 0.6, carbs: 0.6, fat: 82 }),
  product('karbonadedeig-5', 'Karbonadedeig 5 %', { kcal: 123, protein: 20, carbs: 0, fat: 5 }, { status: 'estimat', needsVerification: true }),
  product('thousand-island-3', 'Dressing, lett', { kcal: 75, protein: 1, carbs: 12, fat: 3 }),
  product('yoghurt-naturell', 'Yoghurt naturell, mager', { kcal: 58.7, protein: 9.44, carbs: 5.12, fat: 0.52 }),
  product('alfamerke-whey', 'Proteinpulver vanilje', { kcal: 380, protein: 74, carbs: 8, fat: 5 }, { brand: 'Alfamerke', aliases: ['proteinpulver', 'whey'], status: 'etikett' }),
  product('betamerke-whey', 'Proteinpulver naturell', { kcal: 375, protein: 78, carbs: 5, fat: 4 }, { brand: 'Betamerke', aliases: ['proteinpulver', 'whey'], status: 'etikett' }),
  product('baermiks-fryst', 'Bærmiks, fryst', { kcal: 47, protein: 0.8, carbs: 9, fat: 0.5, fiber: 3 }),
  product('peanottsmor', 'Peanøttsmør', { kcal: 602, protein: 25, carbs: 12, fat: 50, fiber: 6 }),
  product('kyllingfilet-ra', 'Kyllingfilet, rå', { kcal: 106, protein: 23, carbs: 0, fat: 1.5 }),
  product('pasta-torr', 'Pasta, tørr', { kcal: 347, protein: 12, carbs: 70, fat: 1.5, fiber: 3 }),
  product('revet-ost', 'Revet ost', { kcal: 401.4, protein: 20.8, carbs: 1, fat: 34 })
];

const t = '2026-10-01T08:00:00.000Z';
const recipes = [
  {
    id: 'yoghurtbowl', name: 'Yoghurtbowl', kind: 'oppskrift', aliases: ['vanlig bowl'], defaultMealType: 'frokost', currentVersion: 1, createdAt: t, updatedAt: t,
    versions: [{ version: 1, portions: 1, cookedWeightG: null, notes: '', createdAt: t, items: [
      { key: 'yoghurt', productId: 'yoghurt-naturell', amount: 300, unit: 'g' },
      { key: 'proteinpulver', productId: 'alfamerke-whey', amount: 30, unit: 'g' },
      { key: 'havregryn', productId: 'havregryn', amount: 30, unit: 'g' },
      { key: 'baer', productId: 'baermiks-fryst', amount: 100, unit: 'g' },
      { key: 'peanottsmor', productId: 'peanottsmor', amount: 10, unit: 'g' }
    ] }],
    variants: [{ name: '47 g protein, 41 g havre, uten bær', mods: { set: { proteinpulver: 47, havregryn: 41 }, remove: ['baer'] } }]
  },
  {
    id: 'kyllingpasta', name: 'Kyllingpasta', kind: 'oppskrift', aliases: [], defaultMealType: 'lunsj', currentVersion: 1, createdAt: t, updatedAt: t,
    versions: [{ version: 1, portions: 5, cookedWeightG: null, notes: '', createdAt: t, items: [
      { key: 'kylling', productId: 'kyllingfilet-ra', amount: 1060, unit: 'g' },
      { key: 'pasta', productId: 'pasta-torr', amount: 400, unit: 'g' },
      { key: 'ost', productId: 'revet-ost', amount: 150, unit: 'g' }
    ] }],
    variants: []
  }
];

const profile = { sex: 'mann', age: 30, heightCm: 180, weightKg: 80, kcalTarget: 2100, proteinTarget: 160, goalType: 'fettreduksjon', pace: 'moderat' };

module.exports = { products, recipes, profile };
