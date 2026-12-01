"""Generates documentation/specimen.html and index.html (self-contained, font embedded) from the
built font, plus specimen.png (README cover), social-preview.png (1280x640) and the images of
the Google Fonts article when Playwright is available (--png)."""
import base64, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / 'documentation'
ART = DOC / 'article'
WOFF2 = ROOT / 'fonts/webfonts/AredeDisplay[wght].woff2'
GROTESK = DOC / 'fonts/AredeGrotesk-Regular.woff2'  # Arede Grotesk 1.1, for the pairing section
VERSION = '2.0'

font = base64.b64encode(WOFF2.read_bytes()).decode()
grotesk = base64.b64encode(GROTESK.read_bytes()).decode()
FACE = f'@font-face {{ font-family: "Arede Display"; src: url(data:font/woff2;base64,{font}) format("woff2"); font-weight: 300 700; }}'
FACE_G = f'@font-face {{ font-family: "Arede Grotesk"; src: url(data:font/woff2;base64,{grotesk}) format("woff2"); font-weight: 600; }}'
CSS = '''
:root { --verde: #29553D; --verde2: #6A8D82; --bege: #F6EBDB; --terra: #8F5447; --laranja: #D67457; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bege); color: var(--verde); font-family: "Arede Display", sans-serif; }
.pg { padding: 48px 56px; max-width: 1400px; margin: 0 auto; }
h1 { font-size: 22px; font-weight: 600; margin: 0 0 6px; color: var(--verde2); }
h1 a { color: var(--verde); text-decoration: none; }
.sec { margin-top: 34px; border-top: 1px solid rgba(41,85,61,.18); padding-top: 18px; }
.lbl { font-size: 15px; color: var(--verde2); margin-bottom: 10px; }
.hero { font-size: clamp(120px, 20vw, 300px); line-height: .95; letter-spacing: -.005em; }
.alpha { font-size: clamp(34px, 4.6vw, 66px); line-height: 1.22; word-break: break-all; }
.r { font-size: clamp(48px, 7.4vw, 108px); line-height: 1; white-space: nowrap; }
.r .k { color: var(--laranja); }
.txt { font-size: clamp(24px, 2.9vw, 40px); line-height: 1.22; max-width: 1260px; }
.txt.m { font-size: 30px; line-height: 1.3; }
.txt.s { font-size: 22px; line-height: 1.4; max-width: 1100px; }
.pitch { font-size: clamp(44px, 5.5vw, 76px); line-height: 1.05; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }
.pair div { font-size: clamp(40px, 5vw, 72px); line-height: 1.1; }
.pair small { display: block; font-size: 14px; color: var(--verde2); margin-top: 8px; }
.dark { background: var(--verde); color: var(--bege); padding: 40px 56px; }
.foot { font-size: 14px; color: var(--verde2); padding: 24px 56px 40px; }
.foot a { color: var(--verde); }
@media (max-width: 700px) { .pg, .dark, .foot { padding-left: 16px; padding-right: 16px; } .pair { grid-template-columns: 1fr; } .txt.m { font-size: 22px; } }
'''

html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arede Display — specimen</title>
<meta name="description" content="Arede Display, the display typeface of the Arede brand, where every curve grows out of the hooked r of the arede wordmark. Free and open source under the SIL Open Font License.">
<style>{FACE}{FACE_G}{CSS}</style></head><body>
<div class="pg">
<h1><a href="https://github.com/aredebr/arede-display">Arede Display</a> · version {VERSION} · by Marcel Arêde and Marcio Arêde · SIL Open Font License</h1>

<div class="sec"><div class="lbl">1 · The wordmark</div>
<div class="hero">arede</div></div>

<div class="sec"><div class="lbl">2 · Everything grows out of the r: its shoulder is the corner of every arch, bowl and hook</div>
<div class="r"><span class="k">r</span> n m u <span class="k">r</span> a e <span class="k">r</span> g y j t</div></div>

<div class="sec"><div class="lbl">3 · Character set</div>
<div class="alpha">abcdefghijklm<br>nopqrstuvwxyz<br>ABCDEFGHIJKLM<br>NOPQRSTUVWXYZ<br>0123456789 &amp;@#%?!<br>áàâãä éêë íï óôõö úü ç ñ</div></div>

<div class="sec"><div class="lbl">4 · Portuguese — the language it was made for</div>
<div class="pitch">A rede é nossa,<br>o sistema é seu.</div>
<div class="txt" style="margin-top:22px">Organização, ação, coração, mãe, pão, açaí, Belém, Pará, Amazônia, você, também, música, saúde, informação, país, ônibus, à noite.</div>
<div class="txt m" style="margin-top:18px">pequenos projetos viram grandes festivais · quanto vale o show? faz um pix e já era.</div></div>

<div class="sec"><div class="lbl">5 · English</div>
<div class="txt m">The quick brown fox jumps over the lazy dog. A display face for wordmarks, titles and posters, drawn from one letter: the hooked r of the arede wordmark.</div></div>

<div class="sec"><div class="lbl">6 · Arede Display for titles, Arede Grotesk for text</div>
<div class="pair"><div>arede<small>Arede Display — wordmark, titles, posters</small></div><div style="font-family: 'Arede Grotesk', 'Space Grotesk', sans-serif">arede<small>Arede Grotesk — text, interfaces (github.com/aredebr/arede-grotesk)</small></div></div></div>
</div>
<div class="dark"><div class="pitch">arede<span style="color:var(--verde2)">.me</span> &nbsp; arede<span style="color:var(--laranja)">.dev</span></div></div>
<div class="foot">Arede Display is free and open source under the <a href="https://openfontlicense.org">SIL Open Font License 1.1</a>. Designed by Marcel Arêde and Marcio Arêde. Derived from <a href="https://github.com/floriankarsten/space-grotesk">Space Grotesk</a> by Florian Karsten and Květoslav Bartoš. <a href="https://github.com/aredebr/arede-display/releases/latest">Download</a> · <a href="https://github.com/aredebr/arede-display">Source on GitHub</a></div>
</body></html>'''
(DOC / 'specimen.html').write_text(html, encoding='utf-8')
(DOC / 'index.html').write_text(html, encoding='utf-8')


def card(w, h, body, css=''):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{FACE}
body {{ margin:0; width:{w}px; height:{h}px; font-family:"Arede Display",sans-serif; position:relative; overflow:hidden; }}
{css}</style></head><body>{body}</body></html>'''


cards = {
    'social-preview.png': (1280, 640, card(1280, 640,
        '<div class="w">arede</div><div class="t">Arede Display · free &amp; open source typeface</div><div class="s">SIL Open Font License · github.com/aredebr/arede-display</div>',
        'body{background:#29553D;color:#F6EBDB}.w{position:absolute;left:80px;top:130px;font-size:300px;line-height:1}.t{position:absolute;left:84px;top:470px;font-size:36px}.s{position:absolute;left:84px;top:520px;font-size:26px;color:#6A8D82}')),
    'cover.png': (1600, 800, card(1600, 800,
        '<div class="w">arede</div><div class="a">abcdefghijklm<br>nopqrstuvwxyz</div><div class="t">Arede Display</div>',
        'body{background:#F6EBDB;color:#29553D}.w{position:absolute;left:90px;top:40px;font-size:330px;line-height:1}.a{position:absolute;left:96px;top:430px;font-size:86px;line-height:1.15}.t{position:absolute;right:90px;top:70px;font-size:30px;color:#6A8D82}')),
    'article/image1.png': (2048, 1024, card(2048, 1024,
        '<div class="w">arede</div>',
        'body{background:#F6EBDB;color:#29553D;display:flex;align-items:center;justify-content:center}.w{font-size:520px;line-height:1}')),
    'article/image2.png': (2048, 1024, card(2048, 1024,
        '<div class="w"><span class="k">r</span> n m u<br><span class="k">r</span> a e g y</div>',
        'body{background:#29553D;color:#F6EBDB;display:flex;align-items:center;justify-content:center}.w{font-size:260px;line-height:1.1}.k{color:#D67457}')),
    'article/image3.png': (2048, 1024, card(2048, 1024,
        '<div class="w">A rede é nossa,<br>o sistema é seu.</div>',
        'body{background:#F6EBDB;color:#29553D;display:flex;align-items:center;padding-left:140px}.w{font-size:170px;line-height:1.08}')),
}

if '--png' in sys.argv:
    from playwright.sync_api import sync_playwright
    ART.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1400, 'height': 900})
        pg.goto((DOC / 'specimen.html').as_uri()); pg.wait_for_timeout(800)
        pg.screenshot(path=str(DOC / 'specimen.png'), full_page=True)
        for name, (w, h, src) in cards.items():
            tmp = DOC / '_card.html'
            tmp.write_text(src, encoding='utf-8')
            pc = b.new_page(viewport={'width': w, 'height': h})
            pc.goto(tmp.as_uri()); pc.wait_for_timeout(500)
            pc.screenshot(path=str(DOC / name))
            pc.close()
            os.remove(tmp)
        b.close()
print('specimen written')
