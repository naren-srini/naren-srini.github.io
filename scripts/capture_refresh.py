import json
import os
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
base=os.environ.get('PORTFOLIO_URL','http://127.0.0.1:4324')
out=root/'.impeccable/review'
out.mkdir(parents=True,exist_ok=True)
views=[
    ('desktop','/',1440,1000,'light','viewport'),
    ('mobile','/',390,844,'light','viewport'),
    ('tablet','/',768,1024,'light','viewport'),
    ('desktop-dark','/',1440,1000,'dark','viewport'),
    ('home-flow','/',1440,1000,'light','full'),
    ('story-desktop','/story/',1440,1000,'light','viewport'),
    ('story-mobile','/story/',390,844,'dark','viewport'),
    ('case-desktop','/research/safety-signals/',1440,1000,'light','viewport'),
    ('case-mobile','/research/safety-signals/',390,844,'dark','viewport'),
    ('explorer-desktop','/research/safety-signals/',1440,1000,'light','component'),
    ('explorer-mobile','/research/safety-signals/',390,844,'dark','component'),
]
if os.environ.get('CAPTURE_SCOPE')=='home':views=[v for v in views if v[1]=='/']
if os.environ.get('CAPTURE_SCOPE')=='explorer':views=[v for v in views if v[-1]=='component']
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    for name,path,width,height,theme,mode in views:
        context=browser.new_context(viewport={'width':width,'height':height},color_scheme=theme,reduced_motion='reduce')
        page=context.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        response=page.goto(base+path,wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        page.evaluate("document.documentElement.style.scrollBehavior='auto'")
        if mode=='component':
            page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
            box=page.locator('[data-research-explorer]').bounding_box()
            full=out/(name.replace('explorer','case-flow')+'.png')
            page.screenshot(path=str(full),full_page=True,animations='disabled')
            subprocess.run(['node',str(root/'scripts/crop_capture.mjs'),str(full),str(out/(name+'.png')),json.dumps(box)],cwd=root,check=True)
        else:page.screenshot(path=str(out/(name+'.png')),full_page=mode=='full',animations='disabled')
        measurements=page.evaluate("""() => ({overflow:document.documentElement.scrollWidth-innerWidth,h1:document.querySelector('h1')?.innerText,ground:getComputedStyle(document.body).backgroundColor,action:(()=>{let e=document.querySelector('.intro-actions .button');if(!e)return null;let b=e.getBoundingClientRect();return {bottom:b.bottom,visible:b.bottom<=innerHeight}})()})""")
        results.append({'view':name,'path':path,'status':response.status,'width':width,'height':height,'errors':errors,**measurements})
        context.close()
    browser.close()
(out/'measurements.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
