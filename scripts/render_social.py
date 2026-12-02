from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
font = base64.b64encode((root / 'node_modules/@fontsource-variable/archivo/files/archivo-latin-wght-normal.woff2').read_bytes()).decode()
html = f"""<!doctype html><html><head><style>
@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:100 900;}}
*{{box-sizing:border-box;}}body{{margin:0;width:1200px;height:630px;padding:55px 65px;background:#f5f2ea;color:#242923;font-family:Archivo,sans-serif;}}
.name{{font-size:32px;font-weight:650;}}h1{{font-size:85px;line-height:1.04;letter-spacing:-.03em;font-weight:620;margin:56px 0 38px;}}span{{color:#a73a20;}}.footer{{border-top:1px solid #c3c9bc;padding-top:24px;font-size:24px;}}
</style></head><body><div class='name'>Naren Srini</div><h1>From exploratory AI<br>to <span>dependable systems.</span></h1><div class='footer'>Agentic systems · Evaluation · Research to production</div></body></html>"""
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    page = browser.new_page(viewport={'width':1200,'height':630},device_scale_factor=1)
    page.set_content(html,wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    page.screenshot(path=str(root/'public/social.png'))
    browser.close()
print('Rendered public/social.png at 1200 x 630 with the self-hosted Archivo font.')
