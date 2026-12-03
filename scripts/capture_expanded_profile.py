from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.impeccable/review/profile-expanded'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'http://127.0.0.1:4322'
CASES = [
    ('home-desktop.png', 1440, 1100, 'light', '/', True, None),
    ('home-mobile-dark.png', 390, 844, 'dark', '/', True, None),
    ('research-desktop.png', 1440, 1100, 'light', '/research/', True, None),
    ('research-mobile-dark.png', 390, 1300, 'dark', '/research/', False, None),
    ('experience-desktop.png', 1440, 1300, 'light', '/experience/', False, None),
    ('projects-mobile.png', 390, 1300, 'light', '/projects/', False, None),
    ('community-desktop.png', 1440, 1200, 'light', '/community/', False, None),
    ('recommendations-mobile-dark.png', 390, 1300, 'dark', '/community/', False, '#recommendations'),
    ('about-mobile.png', 390, 844, 'light', '/about/', True, None),
    ('credentials-desktop-dark.png', 1440, 1200, 'dark', '/credentials/', False, None),
    ('home-tablet.png', 756, 1100, 'light', '/', False, None),
]
records = []
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    for name, width, height, mode, path, full, scroll in CASES:
        context = browser.new_context(viewport={'width': width, 'height': height}, color_scheme=mode, reduced_motion='reduce')
        page = context.new_page()
        errors, failures = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('requestfailed', lambda req: failures.append({'url': req.url, 'error': req.failure}))
        response = page.goto(BASE + path, wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        if scroll:
            page.locator(scroll).scroll_into_view_if_needed()
        else:
            page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(OUT / name), full_page=full)
        metrics = page.evaluate('''() => ({title:document.title,width:innerWidth,scrollWidth:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,theme:document.documentElement.dataset.theme,fonts:document.fonts.status,h1Size:getComputedStyle(document.querySelector('h1')).fontSize,primaryAction:document.querySelector('.home-opening a.arrow-link')?.getBoundingClientRect().toJSON()})''')
        records.append({'file': str(OUT / name), 'route': path, 'status': response.status, 'metrics': metrics, 'page_errors': errors, 'failed_requests': failures})
        context.close()
    browser.close()
(OUT / 'metrics.json').write_text(json.dumps(records, indent=2))
print(json.dumps(records, indent=2))
