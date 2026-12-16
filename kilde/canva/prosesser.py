"""Gjør en Canva-tegning (svart strek på hvit bakgrunn, 2048 px) om til appens format:
lys strek på gjennomsiktig bakgrunn, slik at alle tema kan farge den (lyse tema gjør streken mørk med CSS).
Bruk: python3 prosesser.py inn.png <slug>   → ex/cv/<slug>a.webp (stor) og ex/cv/<slug>t.webp (liten)."""
import sys, os
from PIL import Image, ImageOps
CREAM = (246, 236, 225)
def convert(src, out_dir, slug):
    im = Image.open(src).convert('L')
    ink = ImageOps.invert(im)                      # strek = lys verdi
    ink = ink.point(lambda v: 0 if v < 28 else min(255, int((v - 28) * 1.25)))
    box = ink.getbbox() or (0, 0, im.width, im.height)
    pad = 24
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
    ink = ink.crop(box)
    rgba = Image.new('RGBA', ink.size, CREAM + (0,)); rgba.putalpha(ink)
    os.makedirs(out_dir, exist_ok=True)
    big = rgba.copy(); big.thumbnail((640, 640), Image.LANCZOS)
    big.save(os.path.join(out_dir, slug + 'a.webp'), 'WEBP', quality=82, method=6)
    th = rgba.copy(); th.thumbnail((220, 170), Image.LANCZOS)
    th.save(os.path.join(out_dir, slug + 't.webp'), 'WEBP', quality=80, method=6)
if __name__ == '__main__':
    convert(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(__file__), '..', '..', 'ex', 'cv'), sys.argv[2])
