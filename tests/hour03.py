"""V8H11 requalification: static hero pixel identity; responsive living atlas geometry and accessibility."""
import os,json,tempfile,threading,hashlib
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]; BASE=Path(os.environ['HOUR03_BASELINE']);OUT=Path(os.environ['HOUR03_OUT']);OUT.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def read(page,mode):
 return page.evaluate("""mode=>{const f=document.querySelector('.atlas-figure-'+mode),svg=[...f.querySelectorAll('svg')].find(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0}),s=svg.getBoundingClientRect(),a=f.querySelector('figcaption a').getBoundingClientRect(),select=document.querySelector('#atlas-step').getBoundingClientRect(),flow=f.querySelector('.atlas-flow'),r=flow.getBoundingClientRect(),h=document.querySelector('.premium-atlas').getBoundingClientRect(),ls=[...svg.querySelectorAll('text')].map(e=>{const t=e.getBoundingClientRect();return {text:e.textContent,px:parseFloat(getComputedStyle(e).fontSize)*e.getScreenCTM().a,inside:t.left>=s.left-1&&t.right<=s.right+1&&t.top>=s.top-1&&t.bottom<=s.bottom+1}});return {w:s.width,h:s.height,ratio:s.width/s.height,distance:a.bottom-select.top,panel:h.height,flow_px:parseFloat(getComputedStyle(flow).fontSize),flow_text:flow.textContent,flow_contained:r.left>=-1&&r.right<=innerWidth+1,cta_height:a.height,labels:ls,overflow:document.documentElement.scrollWidth-innerWidth,root:parseFloat(getComputedStyle(document.documentElement).fontSize)}}""",mode)
rows=[]
with tempfile.TemporaryDirectory() as d:
 d=Path(d);urls={}
 for role,src in [('base',BASE),('candidate',ROOT/'dist')]:
  t=d/role;t.mkdir();(t/'Portfolio').symlink_to(src,target_is_directory=True)
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=t));threading.Thread(target=server.serve_forever,daemon=True).start();urls[role]=f'http://127.0.0.1:{server.server_port}/Portfolio/'
 with sync_playwright() as p:
  for browser in ('chromium','firefox','webkit'):
   kw={'executable_path':os.environ[browser.upper()+'_EXECUTABLE']}
   if browser=='chromium':kw['args']=['--no-sandbox','--disable-dev-shm-usage']
   with getattr(p,browser).launch(**kw) as b:
    c=b.new_context(reduced_motion='reduce',color_scheme='light')
    pages={role:c.new_page() for role in urls}
    for w in (320,390,768,1024,1100,1440,1920):
     for role,page in pages.items():
      page.set_viewport_size({'width':w,'height':900});page.goto(urls[role]);expect(page.locator('#atlas-inspect')).to_be_visible()
      if browser=='chromium' and w in (390,1440):
       page.locator('.hero-art img').evaluate('(e)=>e.decode()')
       path=OUT/f'{role}-hero-{w}.png';page.locator('.premium-hero').screenshot(path=str(path),animations='disabled')
     for mode in ('program','runtime'):
      rec={}
      for role,page in pages.items():
       label=page.locator('label[for=atlas-'+mode+']');label.click()
       ex=page.locator('.atlas-figure-'+mode+' .atlas-flow');expect(ex).to_be_visible()
       if w==1440:
        for step in ('0','1','2'):
         page.locator('#atlas-step').select_option(step);expect(page.locator('.premium-atlas')).to_have_attribute('data-step',step)
        page.locator('.atlas-figure-'+mode+' figcaption a').focus();expect(page.locator('.atlas-figure-'+mode+' figcaption a')).to_be_focused()
       v=read(page,mode);rec[role]=v
       assert v['overflow']<=1 and v['flow_contained'] and v['flow_px']>=16 and v['cta_height']>=44
       expected_ratio=(340/480 if w<=1000 else 680/360) if role=='candidate' else 680/460
       assert abs(v['ratio']-expected_ratio)<.02 and v['labels'] and all(x['inside'] for x in v['labels']), (browser,role,w,mode,v)
       if role=='candidate':assert min(x['px'] for x in v['labels'])>=11,(browser,role,w,mode,v)
       if browser=='chromium' and w in (390,1440):
        page.locator('.premium-atlas').screenshot(path=str(OUT/f'{role}-{mode}-{w}.png'),animations='disabled')
      ba,ca=rec['base'],rec['candidate']
      # New layout intentionally changes internal SVG geometry/labels; equal visible
      # content flow, no clipping and real typography/CTA/reflow invariants remain.
      assert ba['flow_text']==ca['flow_text']
      if w>=1100:assert ca['w']<=768+1
      assert ca['distance']<ca['panel'] and ca['panel']>0
      rows.append(dict(browser=browser,width=w,mode=mode,**rec,delta=ba['distance']-ca['distance']))
     if w in (390,1440):
      page=pages['candidate'];override=page.add_style_tag(content='html{font-size:200%!important}main>.section{content-visibility:visible!important}')
      for mode in ('program','runtime'):
       page.locator('label[for=atlas-'+mode+']').click();v=read(page,mode);assert v['root']==32 and v['flow_px']>=32 and v['overflow']<=1 and v['flow_contained'] and all(x['inside'] for x in v['labels']),(browser,w,mode,v)
       rows.append(dict(browser=browser,width=w,mode=mode,root200=True,candidate=v))
      override.evaluate('e=>e.remove()')
    c.close()
    c=b.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce',color_scheme='dark',java_script_enabled=False)
    page=c.new_page();page.goto(urls['candidate']);expect(page.locator('#atlas-inspect')).not_to_be_visible()
    for mode in ('program','runtime'):
     page.locator('label[for=atlas-'+mode+']').click();f=page.locator('.atlas-figure-'+mode);expect(f.locator('.atlas-flow')).to_be_visible();expect(f.locator('figcaption a')).to_be_visible()
     rows.append(dict(browser=browser,mode=mode,nojs=True,theme='dark',result='pass'))
    c.close()
 # Compare actual settled hero screenshots, PNG bytes use pixels to avoid metadata differences.
 from PIL import Image,ImageChops
 for w in (390,1440):
  a=Image.open(OUT/f'base-hero-{w}.png').convert('RGB');z=Image.open(OUT/f'candidate-hero-{w}.png').convert('RGB');assert a.size==z.size and ImageChops.difference(a,z).getbbox() is None, (w,a.size,z.size)
  rows.append(dict(browser='chromium',width=w,hero_pixels_identical=True,size=a.size))
 (OUT/'results.json').write_text(json.dumps(rows,indent=2));print(len(rows),'checks passed')
