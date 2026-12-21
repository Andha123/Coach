"""Felles oppsett for testskriptene: adresse, port og hvilken Chrome som brukes."""
import os
PORT = int(os.environ.get('PORT', '8765'))
URL = os.environ.get('URL', 'http://localhost:%d/index.html' % PORT)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'ut')
os.makedirs(OUT, exist_ok=True)

def launch_args():
    """CHROME_PATH hvis satt, ellers /usr/bin/google-chrome hvis den finnes, ellers Playwrights egen Chromium."""
    path = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    kw = {'args': ['--no-sandbox']}
    if path: kw['executable_path'] = path
    return kw

def out(name): return os.path.join(OUT, name)
