"""Tar bilder tett gjennom en overgang, med klokka satt på pause, og måler hvor mye som endres fra bilde til bilde.
Brukes av start_mykt.py. Animasjonene flyttes for hånd i takt med klokka, så bildene viser det ekte forløpet."""
import io
import numpy as np
from PIL import Image
STEG = """D=>{let n=0;for(const a of document.getAnimations({subtree:true})){if(a._t===undefined){a._t=0;try{a.pause();a.currentTime=0}catch(e){}}else a._t+=D;
 let e=Infinity;try{e=a.effect.getComputedTiming().endTime}catch(x){} try{if(e!==Infinity&&a._t>=e)a.finish();else{a.currentTime=a._t;n++}}catch(x){}}return n}"""
def bilde(pg):
    return Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=92, timeout=60000))).convert('RGB')
def film(pg, ms, steg=25, bilder=True):
    """Går ms millisekunder fram. Gir [(tid, bilde)]."""
    ut = []; t = 0
    while t <= ms:
        pg.evaluate(STEG, steg if t else 0)
        if bilder: ut.append((t, bilde(pg)))
        pg.clock.run_for(steg); pg.wait_for_timeout(5); t += steg
    return ut
def maal(f, topp=0):
    """For hvert nabopar: (tid, snittforskjell 0-255, andel piksler som endres mer enn 60 av 255)."""
    ut = []
    for (t0, a), (t1, b) in zip(f, f[1:]):
        d = np.abs(np.asarray(a, np.int16)[topp:] - np.asarray(b, np.int16)[topp:]).max(axis=2)
        ut.append((t1, round(float(d.mean()), 2), round(float((d > 60).mean()) * 100, 2)))
    return ut
def ark(f, sti, hver=1, bredde=196, kol=8):
    f = f[::hver]; h = round(bredde * f[0][1].height / f[0][1].width); r = -(-len(f) // kol)
    from PIL import ImageDraw
    s = Image.new('RGB', (kol * (bredde + 4), r * (h + 18)), '#888'); d = ImageDraw.Draw(s)
    for i, (t, b) in enumerate(f):
        x, y = i % kol * (bredde + 4), i // kol * (h + 18); s.paste(b.resize((bredde, h)), (x, y + 16)); d.text((x + 4, y + 2), '%d ms' % t, fill='white')
    s.save(sti, quality=88)
