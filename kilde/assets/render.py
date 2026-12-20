# Rendrer preview.html til preview.png (1200 × 630). Kjør: python3 render.py (fra assets-mappen).
import asyncio, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
        await pg.goto('file://' + os.path.join(HERE, 'preview.html')); await pg.wait_for_timeout(800)
        await pg.screenshot(path=os.path.join(HERE, 'preview.png'))
        await b.close()
asyncio.run(main())
