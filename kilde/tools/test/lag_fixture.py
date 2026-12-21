"""Lager fixture.json: helt oppdiktede testdata for Coach (ingen ekte brukerdata).
Kjør på nytt bare hvis du vil endre testdataene: python3 lag_fixture.py
Datoene er forankret rundt 2026-12-14; mk.py flytter dem så siste økt havner N dager før i dag."""
import json, random, datetime as dt, os
random.seed(42)
HERE = os.path.dirname(os.path.abspath(__file__))
SISTE = dt.date(2026, 12, 14)            # siste økt (ankerdato)
START = SISTE - dt.timedelta(weeks=6)

def d(x): return x.isoformat()

PUSH = [('Benkpress', 60, 8), ('Skulderpress med manualer', 18, 10), ('Skråbenk med manualer', 22, 10), ('Triceps pushdown', 25, 12)]
PULL = [('Markløft', 90, 5), ('Nedtrekk', 50, 10), ('Sittende roing', 45, 10), ('Bicepscurl med manualer', 12, 12)]
BEIN = [('Knebøy', 70, 8), ('Beinpress', 120, 10), ('Rumensk markløft', 60, 10), ('Leggpress', 80, 15)]
PLAN = [('Push', PUSH), ('Pull', PULL), ('Bein', BEIN)]

workouts = {}
day = START; k = 0; uke = 0
while day <= SISTE:
    if day.weekday() in (0, 2, 4):           # man, ons, fre
        title, ovelser = PLAN[k % 3]
        progr = 1 + 0.025 * (k // 3)          # litt fremgang over tid
        ex = []
        for navn, kg, reps in ovelser:
            w = round(kg * progr / 2.5) * 2.5
            ex.append({'name': navn, 'sets': [{'weightKg': w, 'reps': reps}, {'weightKg': w, 'reps': reps - 1}, {'weightKg': w - 2.5 if w > 5 else w, 'reps': reps}], 'notes': ''})
        wid = 'w-test-%02d' % k
        workouts[wid] = {'id': wid, 'date': d(day), 'type': 'styrke', 'source': 'manuell', 'title': title, 'exercises': ex}
        k += 1
    day += dt.timedelta(days=1)

VARER = [
    ('Havregryn', 'Testmølle', 'korn', 370, 13, 59, 7, 10, 1, 1.2, 0.0),
    ('Lettmelk', 'Testmeieri', 'meieri', 38, 3.5, 4.5, 0.5, 0, 4.5, 0.3, 0.1),
    ('Grovbrød', 'Testbakeri', 'brød', 240, 9, 40, 3.5, 7, 3, 0.6, 1.0),
    ('Gulost', 'Testmeieri', 'ost', 350, 27, 0, 27, 0, 0, 17, 1.3),
    ('Kyllingfilet', 'Testgården', 'kjøtt', 106, 23, 0, 1.5, 0, 0, 0.4, 0.1),
    ('Laks', 'Testfisk', 'fisk', 200, 20, 0, 13, 0, 0, 2.5, 0.1),
    ('Ris, kokt', 'Testris', 'ris', 130, 2.7, 28, 0.3, 0.4, 0, 0.1, 0.0),
    ('Pasta, kokt', 'Testpasta', 'pasta', 150, 5.5, 30, 1, 1.8, 0.5, 0.2, 0.0),
    ('Egg', 'Testgården', 'egg', 140, 12.5, 0.5, 10, 0, 0.5, 2.8, 0.3),
    ('Banan', '', 'frukt', 90, 1.1, 20, 0.3, 1.9, 15, 0.1, 0.0),
    ('Blåbær', '', 'bær', 45, 0.7, 9, 0.5, 3, 9, 0, 0.0),
    ('Brokkoli', '', 'grønn', 35, 3, 4, 0.4, 3, 1.5, 0.1, 0.0),
    ('Skyr naturell', 'Testmeieri', 'meieri', 60, 11, 4, 0.2, 0, 4, 0.1, 0.1),
    ('Proteinbar', 'Testmerke', 'protein', 360, 33, 30, 12, 8, 3, 5, 0.5),
]
products = {}
for i, (navn, merke, kat, kcal, p, c, f, fib, suk, mf, salt) in enumerate(VARER):
    pid = 'p-test-%02d' % i
    products[pid] = {'id': pid, 'name': navn, 'brand': merke, 'category': kat, 'basis': 'g', 'state': 'ferdig', 'status': 'ok',
                     'per100': {'kcal': kcal, 'protein': p, 'carbs': c, 'fat': f, 'fiber': fib, 'sugars': suk, 'satFat': mf, 'salt': salt},
                     'source': {'type': 'manuell', 'name': 'Testdata'}}
products['p-test-01']['basis'] = 'ml'     # melk måles i ml
# Én egen vare per stk
products['p-test-egen'] = {'id': 'p-test-egen', 'name': 'Hjemmelaget smoothie', 'brand': '', 'category': '', 'basis': 'g', 'state': 'ferdig', 'status': 'ok',
                           'per100': {'kcal': 70, 'protein': 3, 'carbs': 13, 'fat': 1, 'fiber': 1.5, 'sugars': 10, 'satFat': 0.3, 'salt': 0.0},
                           'unitWeights': {'stk': 330}, 'perStk': True,
                           'source': {'type': 'manuell', 'name': 'Egen'}}

def item(pid, gram, idx):
    p = products[pid]; v = {k: round(x * gram / 100, 1) for k, x in p['per100'].items()}
    return {'id': 'i-%s-%d' % (pid, idx), 'productId': pid, 'name': p['name'], 'qty': gram, 'unit': 'g', 'amount': gram, 'values': v}

MALTID = [
    ('frokost', 'Frokost', [('p-test-00', 70), ('p-test-01', 250), ('p-test-10', 50)]),
    ('lunsj', 'Lunsj', [('p-test-02', 80), ('p-test-03', 20), ('p-test-08', 60)]),
    ('middag', 'Middag', [('p-test-04', 180), ('p-test-06', 200), ('p-test-11', 120)]),
    ('kvelds', 'Kvelds', [('p-test-12', 170), ('p-test-09', 120)]),
]
days = {}
for n in range(12):                       # 12 av de siste 14 dagene før siste økt har mat
    dag = SISTE - dt.timedelta(days=n + (1 if n >= 6 else 0))
    meals = []
    for j, (typ, navn, varer) in enumerate(MALTID):
        if n % 4 == 3 and typ == 'kvelds': continue
        meals.append({'id': 'm-%s-%s' % (d(dag), typ), 'name': navn, 'type': typ, 'status': 'ferdig',
                      'items': [item(pid, round(g * random.uniform(0.85, 1.15)), x) for x, (pid, g) in enumerate(varer)]})
    days[d(dag)] = {'date': d(dag), 'meals': meals}

weights = {}
for n, kg in [(35, 82.4), (21, 81.6), (7, 81.1)]:
    dag = SISTE - dt.timedelta(days=n)
    weights[d(dag)] = {'date': d(dag), 'kg': kg, 'note': '', 'source': 'manuell'}

fix = {'meta': {'profile': {'name': 'Testbruker', 'sex': 'mann', 'theme': '', 'onboarded': 1, 'kcalTarget': 2400, 'proteinTarget': 150, 'weightKg': 82}},
       'workouts': workouts, 'days': days, 'products': products, 'weights': weights}
json.dump(fix, open(os.path.join(HERE, 'fixture.json'), 'w'), ensure_ascii=False, indent=1)
print('fixture.json:', len(workouts), 'økter,', len(days), 'matdager,', len(products), 'varer,', len(weights), 'veiinger')
