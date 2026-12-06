"""Capture actual native scroll positions from the running static site."""
import argparse
import hashlib
import json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
def settle(page):
    page.evaluate("() => new Promise(r => requestAnimationFrame(()=>requestAnimationFrame(r)))")

def go(page, p):
    page.evaluate("(p)=>scrollTo(0,Math.round(p*(document.querySelector('#film').offsetHeight-document.querySelector('.screen').offsetHeight)))",p)
    settle(page)

def sheet(files, dest, mobile):
    width,height=(166,360) if mobile else (360,225)
    out=Image.new('RGB',(width*3,(height+24)*2),'#e8e4d9')
    draw=ImageDraw.Draw(out)
    for i,f in enumerate(files):
        with Image.open(f) as im: tile=ImageOps.contain(im,(width,height))
        x,y=(i%3)*width,(i//3)*(height+24)
        out.paste(tile,(x,y))
        draw.text((x+8,y+height+3),f.stem.replace('-','  '), fill='#342e29')
    out.save(dest,quality=92)

def ready(page,url):
    response=page.goto(url,wait_until='networkidle')
    assert response.status == 200
    page.evaluate("() => document.fonts.ready")
    page.evaluate("() => Promise.all([...document.images].map(im => im.decode()))")
    settle(page)

def run(args):
    out=ROOT/'evidence'/args.pass_name
    out.mkdir(exist_ok=True,parents=True)
    results={'console_errors':[], 'page_errors':[], 'failed_requests':[], 'viewports':{}}
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        results['browser']=browser.version
        for name,(width,height) in {'desktop':(1440,900),'mobile':(390,844)}.items():
            ctx=browser.new_context(viewport={'width':width,'height':height}, device_scale_factor=1)
            page=ctx.new_page()
            page.on('pageerror',lambda e:results['page_errors'].append(str(e)))
            page.on('console',lambda m:results['console_errors'].append(m.text) if m.type=='error' else None)
            page.on('requestfailed',lambda r:results['failed_requests'].append(r.url))
            ready(page,args.url)
            files=[]
            authored={}
            snapshot="() => [scrollY,...[...document.querySelectorAll('.scene,.scene [style]')].map(el=>[el.id,el.className,el.style.cssText,el.inert])]"
            states=[0,.17,.29,.51,.74,1]
            for p in states:
                go(page,p)
                file=out/f'{name}-forward-{round(100*p):03}.png'
                page.screenshot(path=file)
                files.append(file)
                authored[p]=page.evaluate(snapshot)
            sheet(files,out/f'{name}-contact.jpg',name=='mobile')
            parity={}
            matching_state={}
            difference={}
            for p in [.74,.51,.29,0]:
                go(page,p)
                file=out/f'{name}-reverse-{round(100*p):03}.png'
                page.screenshot(path=file)
                forward=out/file.name.replace('reverse','forward')
                parity[str(p)]=hashlib.sha256(file.read_bytes()).digest()==hashlib.sha256(forward.read_bytes()).digest()
                matching_state[str(p)]=authored[p]==page.evaluate(snapshot)
                with Image.open(file) as a, Image.open(forward) as b:
                    delta=np.abs(np.asarray(a,dtype=np.int16)-np.asarray(b,dtype=np.int16))
                difference[str(p)]={'mean_levels_0_255':round(float(delta.mean()),4),
                                    'fraction_above_8_levels':round(float((delta.max(axis=2)>8).mean()),6)}
            page.locator('.skip').click()
            settle(page)
            assert page.locator('.profile').evaluate("e=>!e.inert && e===document.activeElement")
            page.locator('.source-link').click()
            assert page.evaluate("location.hash==='#notes' && document.activeElement.id==='notes'")
            settle(page)
            if args.video:
                page.screenshot(path=out/f'{name}-notes.png')
            page.locator('.back').click()
            settle(page)
            assert page.locator('[aria-current="step"]').get_attribute('data-beat')=='sitting'
            results['viewports'][name]={'dimensions':[width,height],'forward_reverse_identical':parity,
                'matching_timeline_state':matching_state,'pixel_difference':difference,
                'overflow':page.evaluate('document.documentElement.scrollWidth-innerWidth'),
                'resource_bytes':page.evaluate("performance.getEntriesByType('resource').reduce((a,e)=>a+e.encodedBodySize,0)")}
            ctx.close()
        for mode,options in [('reduced',{'reduced_motion':'reduce'}),('noscript',{'java_script_enabled':False})]:
            page=browser.new_page(viewport={'width':390,'height':844},**options)
            page.goto(args.url, wait_until='networkidle')
            positions=page.locator('.scene').evaluate_all("es=>es.map(e=>[e.id,e.getBoundingClientRect().top,e.offsetHeight])")
            assert len(set(row[1] for row in positions))==3
            page.locator('.skip').click()
            page.wait_for_url('**/#photographer')
            page.wait_for_load_state('load')
            if mode=='reduced':
                page.evaluate("() => Promise.all([...document.images].map(im => im.decode().catch(()=>null)))")
                settle(page)
            else:
                page.wait_for_timeout(300)
            assert abs(page.locator('.profile').bounding_box()['y'])<2
            assert page.locator('.profile-plate img').evaluate("im => im.complete && im.naturalWidth > 0")
            page.screenshot(path=out/f'{mode}-profile.png')
            results[mode]=positions
            page.close()
        if args.video:
            test=browser.new_page(viewport={'width':1440,'height':900})
            ready(test,args.url)
            results['scripted_scroll_rAF_ms']=test.evaluate("""()=>new Promise(resolve=>{
                const intervals=[], distance=document.querySelector('#film').offsetHeight-document.querySelector('.screen').offsetHeight;
                let last=0;
                function sample(t){
                    if(last) intervals.push(t-last);
                    last=t;
                    scrollTo(0,distance*intervals.length/100);
                    if(intervals.length<100) requestAnimationFrame(sample);
                    else {intervals.sort((a,b)=>a-b);resolve({samples:100,median:intervals[49],p95:intervals[94],max:intervals[99]});}
                }
                requestAnimationFrame(sample);
            })""")
            test.close()
            for label,size in [('small',(320,568)),('tablet',(768,1024)),('landscape',(844,390))]:
                extra=browser.new_page(viewport={'width':size[0],'height':size[1]})
                ready(extra,args.url)
                extra.screenshot(path=out/f'{label}-opening.png')
                assert extra.evaluate('document.documentElement.scrollWidth===innerWidth')
                extra.close()
        if args.video:
            page=browser.new_page(viewport={'width':960,'height':600},record_video_dir=out,record_video_size={'width':960,'height':600})
            ready(page,args.url)
            page.wait_for_timeout(550)
            for target in [0.51,1,.51,0]:
                duration=2500 if target in [.51,1] else 1900
                page.evaluate("""([target,duration])=>new Promise(resolve=>{
                    const start=performance.now(),from=scrollY,to=target*(document.querySelector('#film').offsetHeight-document.querySelector('.screen').offsetHeight);
                    function tick(t){const p=Math.min(1,(t-start)/duration);scrollTo(0,from+(to-from)*p*p*(3-2*p));if(p<1)requestAnimationFrame(tick);else resolve()}requestAnimationFrame(tick)
                })""",[target,duration])
                page.wait_for_timeout(550)
            video=page.video
            page.context.close()
            path=Path(video.path())
            path.replace(out/'preview.webm')
        browser.close()
    (out/'validation.json').write_text(json.dumps(results,indent=2))
    assert not any(results[k] for k in ('console_errors','page_errors','failed_requests'))
    for view in results['viewports'].values():
        assert view['overflow']==0 and all(view['matching_timeline_state'].values())
        # Chromium may rerasterize rotated type at a slightly different subpixel phase.
        assert all(d['mean_levels_0_255']<.5 and d['fraction_above_8_levels']<.005
                   for d in view['pixel_difference'].values())
    print(json.dumps(results,indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('pass_name')
    ap.add_argument('--url',default='http://127.0.0.1:4176/')
    ap.add_argument('--video',action='store_true')
    run(ap.parse_args())

