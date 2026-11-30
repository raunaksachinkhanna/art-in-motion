"""Frame-perfect capture of Art in Motion pieces: screenshots, videos and GIFs.

The page's clock is replaced by a virtual one, so every frame is rendered at an
exact time no matter how slow the machine is.

Requires: pip install playwright && playwright install chromium ; ffmpeg on PATH.
Set CHROME=/path/to/chrome to use an installed Chrome instead of Playwright's.

Examples (run from the repo root):
  python tools/capture.py shot  india-gate --phase 0.6 --size 1440x900
  python tools/capture.py video india-gate --cycle 40 --seconds 28 --size 1080x1350 --endcard
  python tools/capture.py gif   taj-mahal  --cycle 10 --seconds 8
"""
import argparse, asyncio, os, re, subprocess, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent

INIT = """
window.__vt = 0; const __q = [];
window.requestAnimationFrame = cb => { __q.push(cb); return __q.length; };
performance.now = () => window.__vt;
window.setTimeout = () => 0;
window.__step = ms => { window.__vt += ms; const q = __q.splice(0); q.forEach(cb => cb(window.__vt)); };
"""
HIDE_UI = ".fade,.hint,.dots{display:none!important}.ui,.ui.hidden{opacity:1!important;transition:none!important}"
HIDE_ALL = ".fade,.hint,.ui{display:none!important}"
ENDCARD_CSS = """
#endcard{position:fixed;inset:0;display:grid;place-items:center;opacity:0;text-align:center;color:#f4efe2;
 background:radial-gradient(ellipse at center,rgba(5,7,15,.55),rgba(5,7,15,.85));font-family:Georgia,serif}
#endcard .a{font-size:58px;font-style:italic}
#endcard .b{font-family:system-ui,sans-serif;font-size:22px;letter-spacing:.16em;text-transform:uppercase;opacity:.8;margin-top:22px}
#endcard .c{font-family:system-ui,sans-serif;font-size:26px;margin-top:46px;opacity:.95}
"""
ENDCARD_HTML = ('<div id="endcard"><div><div class="a">Every frame drawn in code</div>'
                '<div class="b">vibe coded with Claude Code</div>'
                '<div class="c">raunaksachinkhanna.github.io/art-in-motion</div></div></div>')


def prepared_page(cycle, phase):
    """Copy index.html with an optional faster day cycle and a fixed starting phase."""
    html = (ROOT / 'index.html').read_text()
    if cycle:
        html = re.sub(r'this\.CYCLE = \d+;', f'this.CYCLE = {cycle};', html)
    if phase is not None:
        html = re.sub(r'const p = \(t / this\.CYCLE \+ ([\d.]+)\) % 1;',
                      f'const p = (t / this.CYCLE + {phase}) % 1;', html)
    tmp = Path(tempfile.mkdtemp()) / 'index.html'
    tmp.write_text(html)
    return tmp


async def run(a):
    w, h = map(int, a.size.split('x'))
    page_file = prepared_page(a.cycle, a.phase)
    out = Path(a.out or f'{a.piece}.{ {"shot": "png", "video": "mp4", "gif": "gif"}[a.mode] }')
    async with async_playwright() as p:
        kw = {'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {}
        b = await p.chromium.launch(args=['--no-sandbox'], **kw)
        pg = await b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        await pg.add_init_script(INIT)
        await pg.goto(f'file://{page_file}#{a.piece}')
        await pg.add_style_tag(content=HIDE_ALL if a.mode == 'gif' else HIDE_UI)
        if a.endcard:
            await pg.add_style_tag(content=ENDCARD_CSS)
            await pg.evaluate(f"document.body.insertAdjacentHTML('beforeend', {ENDCARD_HTML!r})")
        for _ in range(int(a.warmup * 30)):
            await pg.evaluate('window.__step(1000/30)')

        if a.mode == 'shot':
            await pg.evaluate('window.__step(1000/30)')
            await pg.screenshot(path=str(out))
        else:
            fps = a.fps or (15 if a.mode == 'gif' else 30)
            end = a.seconds + (3.5 if a.endcard else 0)
            mp4 = out if a.mode == 'video' else out.with_suffix('.tmp.mp4')
            part = mp4.with_name(mp4.stem + '.part.mp4')
            even = 'scale=trunc(iw/2)*2:trunc(ih/2)*2'
            vf = ['-vf', even if a.mode == 'gif' else f'{even},fade=t=in:st=0:d=0.6,fade=t=out:st={end - 0.5}:d=0.5']
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(fps),
                                   '-c:v', 'mjpeg', '-i', '-', *vf, '-c:v', 'libx264', '-crf', '18',
                                   '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(part)],
                                  stdin=subprocess.PIPE)
            for i in range(int(end * fps)):
                op = max(0.0, min(1.0, (i / fps - a.seconds) / 0.8)) if a.endcard else 0
                js = f"window.__step({1000 / fps});"
                if a.endcard:
                    js += f"document.getElementById('endcard').style.opacity={op};"
                await pg.evaluate(js)
                ff.stdin.write(await pg.screenshot(type='jpeg', quality=92))
            ff.stdin.close()
            if ff.wait() != 0:
                raise SystemExit('ffmpeg failed')
            part.replace(mp4)
            if a.mode == 'gif':
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp4), '-vf',
                                f'scale={a.gif_width}:-1:flags=lanczos,split[x][y];[x]palettegen=max_colors={a.gif_colors}'
                                ':stats_mode=diff[p];[y][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',
                                '-loop', '0', str(out)], check=True)
                mp4.unlink()
        await b.close()
    print(f'wrote {out} ({out.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['shot', 'video', 'gif'])
    ap.add_argument('piece', help='starry-night | great-wave | water-lilies | taj-mahal | india-gate')
    ap.add_argument('--size', default='600x750', help='viewport WxH in CSS px (default 600x750)')
    ap.add_argument('--seconds', type=float, default=8)
    ap.add_argument('--fps', type=int)
    ap.add_argument('--cycle', type=int, help='override the day/night CYCLE length in seconds (Taj, India Gate)')
    ap.add_argument('--phase', type=float, help='starting phase 0..1 of the day/night cycle (Taj, India Gate)')
    ap.add_argument('--warmup', type=float, default=0, help='seconds to run before recording')
    ap.add_argument('--endcard', action='store_true', help='add the "Every frame drawn in code" end card (video)')
    ap.add_argument('--gif-width', type=int, default=320)
    ap.add_argument('--gif-colors', type=int, default=160)
    ap.add_argument('--out')
    asyncio.run(run(ap.parse_args()))
