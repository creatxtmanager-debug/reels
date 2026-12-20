import asyncio, sys, subprocess, http.server, threading, functools, os, random
from playwright.async_api import async_playwright
FPS = 30
D = sys.argv[1]; mode = sys.argv[2]
ROOT = '/home/claude/work'
PORT = random.randint(20000, 40000)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{PORT}/{D}/scene.html'

async def open_page(p):
    b = await p.chromium.launch(args=['--disable-accelerated-2d-canvas'])
    pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
    await pg.goto(URL); await pg.evaluate('window.ready')
    return b, pg

async def stills(times):
    async with async_playwright() as p:
        b, pg = await open_page(p)
        for t in times:
            await pg.evaluate(f'render({t})')
            await pg.locator('canvas').screenshot(path=f'{ROOT}/{D}/st_{t:g}.png')
        await b.close()

async def part(a, b_, out):
    async with async_playwright() as p:
        br, pg = await open_page(p)
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(a, b_):
            await pg.evaluate(f'render({f / FPS})')
            ff.stdin.write(await pg.locator('canvas').screenshot(type='jpeg', quality=90))
        ff.stdin.close(); ff.wait(); await br.close()

async def full():
    async with async_playwright() as p:
        b, pg = await open_page(p); dur = await pg.evaluate('DUR'); await b.close()
    n = int(dur * FPS); k = 3; cuts = [n * i // k for i in range(k + 1)]
    os.chdir(f'{ROOT}/{D}')
    await asyncio.gather(*[part(cuts[i], cuts[i + 1], f'p{i}.mp4') for i in range(k)])
    open('parts.txt', 'w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(k)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'parts.txt', '-c', 'copy', 'video.mp4'], check=True)

if mode == 'stills':
    asyncio.run(stills([float(x) for x in sys.argv[3:]]))
else:
    asyncio.run(full())
