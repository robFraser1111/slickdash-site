#!/usr/bin/env python3
"""Build the SlickDash Open Graph image (1200x630 PNG) via HTML + headless Chromium.

Sources:
  icon:       slickdash-mobile/gran-turismo-telemetry-ios/SlickDash/Assets.xcassets/AppIcon.appiconset/icon.png
  screenshot: slickdash/mobile/reddit-pitwall-portrait-hires.png  (Pit wall, 1170x2532)
Colours sampled from the icon / app CSS: bg #0B1220, accent #22D3EE.
"""
import base64, pathlib, io
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
WS = pathlib.Path("/workspace")
ICON = WS / "slickdash-mobile/gran-turismo-telemetry-ios/SlickDash/Assets.xcassets/AppIcon.appiconset/icon.png"
SHOT = WS / "slickdash/mobile/reddit-pitwall-portrait-hires.png"
OUT = pathlib.Path("/workspace/slickdash/landing/assets/og-image.png")
SCALE = 2  # render at 2x, downsample with Lanczos for crisp edges

BG, ACCENT = "#0B1220", "#22D3EE"

def data_uri(p):
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()

FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"

HTML = f"""<!doctype html><html><head><style>
@font-face {{ font-family: 'InterOG'; src: url('file://{FONT}'); font-weight: 100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1200px; height:630px; overflow:hidden; background:{BG}; }}
body {{ font-family:'InterOG','Inter','DejaVu Sans',sans-serif; color:#F8FAFC; position:relative; }}
.glow {{ position:absolute; right:-120px; top:-60px; width:760px; height:760px;
        background:radial-gradient(circle, rgba(34,211,238,0.16) 0%, rgba(34,211,238,0) 62%); }}
.left {{ position:absolute; left:60px; top:60px; bottom:60px; width:600px;
        display:flex; flex-direction:column; justify-content:center; }}
.brand {{ display:flex; align-items:center; gap:22px; margin-bottom:34px; }}
.brand img {{ width:104px; height:104px; border-radius:24px;
             box-shadow:0 0 0 1px rgba(34,211,238,0.35), 0 10px 30px rgba(0,0,0,0.5); }}
.brand span {{ font-size:46px; font-weight:800; letter-spacing:-0.01em; }}
h1 {{ font-size:60px; line-height:1.08; font-weight:800; letter-spacing:-0.025em; }}
h1 em {{ font-style:normal; color:{ACCENT}; }}
.sub {{ margin-top:28px; font-size:27px; font-weight:500; color:#B6C3D6; }}
.phone {{ position:absolute; left:772px; top:52px; width:368px; height:700px;
         background:#05080F; border-radius:52px; padding:12px;
         box-shadow:0 0 0 2px #2A3A55, 0 30px 80px rgba(0,0,0,0.6); }}
.screen {{ width:100%; height:100%; border-radius:40px; overflow:hidden; background:{BG}; }}
.screen img {{ width:100%; display:block; }}
</style></head><body>
<div class="glow"></div>
<div class="left">
  <div class="brand"><img src="{data_uri(ICON)}"><span>SlickDash</span></div>
  <h1>Your race telemetry, on a <em>second&nbsp;screen</em></h1>
  <div class="sub">Free on iPhone, Android &amp; Windows</div>
</div>
<div class="phone"><div class="screen"><img src="{data_uri(SHOT)}"></div></div>
</body></html>"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=SCALE)
        pg.set_content(HTML, wait_until="load")
        pg.evaluate("document.fonts.ready")
        png = pg.screenshot(type="png")
        b.close()
    im = Image.open(io.BytesIO(png)).convert("RGB").resize((1200, 630), Image.LANCZOS)
    im.save(OUT, optimize=True)
    print(OUT, im.size, OUT.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
