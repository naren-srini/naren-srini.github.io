from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
font=base64.b64encode((root/'node_modules/@fontsource-variable/figtree/files/figtree-latin-wght-normal.woff2').read_bytes()).decode()
html=f"""<!doctype html><html><head><style>
@font-face{{font-family:Figtree;src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:300 900;}}
*{{box-sizing:border-box;}}body{{margin:0;width:1200px;height:630px;padding:58px 66px;background:#f8fafc;color:#142235;font-family:Figtree,sans-serif;}}
h1{{font-size:88px;line-height:1.04;letter-spacing:-.04em;font-weight:650;margin:0;}}span{{color:#1757dc;}}.role{{font-size:24px;color:#536579;margin-top:18px;}}.statement{{font-size:52px;line-height:1.15;letter-spacing:-.025em;font-weight:500;margin-top:44px;}}.footer{{border-top:1px solid #c8d3e2;padding-top:22px;font-size:23px;margin-top:44px;}}
</style></head><body><h1>Naren Srini<span>.</span></h1><div class='role'>Senior AI Research Engineer</div><div class='statement'>I research, design<br>and <span>build AI products.</span></div><div class='footer'>Research · Product design · Engineering · Production</div></body></html>"""
path=root/'public/social.png'
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':1200,'height':630},device_scale_factor=1)
    page.set_content(html,wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    page.screenshot(path=str(path))
    browser.close()
print('Rendered public/social.png at 1200 x 630 with self-hosted Figtree. Origin: original authored typography, not a generated photograph.')
