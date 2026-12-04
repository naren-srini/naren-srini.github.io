from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.impeccable/review'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'http://127.0.0.1:4322'
CASES = [
    ('desktop.png', 1440, 1000, 'light', '/'),
    ('desktop-dark.png', 1440, 1000, 'dark', '/'),
    ('mobile.png', 390, 844, 'light', '/'),
    ('mobile-dark.png', 390, 844, 'dark', '/'),
    ('user-756.png', 756, 900, 'light', '/'),
    ('work-desktop.png', 1440, 1000, 'light', '/work/evaluation-observability/'),
    ('work-mobile.png', 390, 844, 'dark', '/work/evaluation-observability/'),
]
records = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    for name, width, height, mode, path in CASES:
        context = browser.new_context(viewport={'width':width,'height':height},color_scheme=mode,reduced_motion='reduce',device_scale_factor=1)
        page = context.new_page()
        errors, failures = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('requestfailed', lambda req: failures.append({'url':req.url,'error':req.failure}))
        response = page.goto(BASE+path,wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(OUT/name),full_page=True)
        metrics = page.evaluate('''() => ({title:document.title, width:innerWidth, scrollWidth:document.documentElement.scrollWidth, height:document.documentElement.scrollHeight, theme:document.documentElement.dataset.theme, h1Font:getComputedStyle(document.querySelector('h1')).fontFamily, h1Size:getComputedStyle(document.querySelector('h1')).fontSize, colors:{ground:getComputedStyle(document.body).backgroundColor, ink:getComputedStyle(document.body).color, muted:getComputedStyle(document.documentElement).getPropertyValue('--muted').trim()}, primaryAction:document.querySelector('a.arrow-link')?.getBoundingClientRect().toJSON()})''')
        records.append({'file':str(OUT/name),'url':BASE+path,'status':response.status,'metrics':metrics,'page_errors':errors,'failed_requests':failures})
        context.close()
    browser.close()
(OUT/'capture-metrics.json').write_text(json.dumps(records,indent=2))
print(json.dumps(records,indent=2))
