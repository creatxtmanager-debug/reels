import asyncio, sys, subprocess, http.server, threading, functools, os
from playwright.async_api import async_playwright
FPS = 30
DUR = 32.41
os.chdir('/home/claude/dots')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8765), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.'))
srv.RequestHandlerClass.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()

async def stills(times):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-accelerated-2d-canvas'])
        pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto('http://127.0.0.1:8765/scene.html'); await pg.evaluate('window.ready')
        for t in times:
            await pg.evaluate(f'render({t})')
            await pg.locator('canvas').screenshot(path=f'/tmp/st_{t:g}.png')
        await b.close()

async def part(a, b, out):
    async with async_playwright() as p:
        br = await p.chromium.launch(args=['--disable-accelerated-2d-canvas'])
        pg = await br.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.goto('http://127.0.0.1:8765/scene.html'); await pg.evaluate('window.ready')
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(a, b):
            await pg.evaluate(f'render({f / FPS})')
            ff.stdin.write(await pg.locator('canvas').screenshot(type='jpeg', quality=93))
        ff.stdin.close(); ff.wait(); await br.close()

async def full():
    n = int(DUR * FPS); h = n // 2
    await asyncio.gather(part(0, h, 'p0.mp4'), part(h, n, 'p1.mp4'))
    open('parts.txt', 'w').write("file 'p0.mp4'\nfile 'p1.mp4'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'parts.txt', '-c', 'copy', 'video.mp4'], check=True)

if sys.argv[1] == 'stills':
    asyncio.run(stills([float(x) for x in sys.argv[2:]]))
else:
    asyncio.run(full())
