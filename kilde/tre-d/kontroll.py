"""Kontrollark: python3 kontroll.py <gruppe> [start] -> /tmp/k_<gruppe>_<n>.png  Hver øvelse: fase 0 og 1 ved siden av hverandre, 30 per ark"""
import sys,json,io,base64;from playwright.sync_api import sync_playwright;from PIL import Image,ImageDraw,ImageFont
g_=sys.argv[1];d=json.load(open(f'/home/claude/m3/ov/ut_{g_}.json'));N=[n for n in open(f'/home/claude/m3/ov/liste_{g_}.txt').read().split('\n')[:-1] if n in d];w=200;F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.goto('http://localhost:8860/test2.html');g.evaluate(f'init({w*2},{w*2})')
    for s in range(0,len(N),30):
        L=N[s:s+30];W=Image.new('RGB',(5*(2*w+8),-(-len(L)//5)*(w+20)),(26,21,17));D=ImageDraw.Draw(W)
        for i,n in enumerate(L):
            x,y=(i%5)*(2*w+8),(i//5)*(w+20);g.evaluate('([d])=>sett(d)',[d[n]]);D.text((x+4,y+2),n[:52],fill='white',font=F)
            for c,t in enumerate((0,1)):
                m=Image.open(io.BytesIO(base64.b64decode(g.evaluate('([t,a])=>vis(t,a)',[t,None]).split(',')[1]))).convert('RGBA').resize((w,w),Image.LANCZOS);W.paste(m,(x+c*w,y+18),m)
        W.save(f'/tmp/k_{g_}_{s//30}.png');print(f'/tmp/k_{g_}_{s//30}.png',len(L))
    b.close()
