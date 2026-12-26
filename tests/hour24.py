"""Readability, project navigation and search regression, actual native browsers."""
import json,os,tempfile,threading
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ['HOUR24_OUT']);OUT.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
rows=[]
with tempfile.TemporaryDirectory() as d:
 Path(d,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
 s=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}/Portfolio/'
 with sync_playwright() as p:
  for browser in ('chromium','firefox','webkit'):
   with getattr(p,browser).launch(executable_path=os.environ[browser.upper()+'_EXECUTABLE'],**({'args':['--no-sandbox','--disable-dev-shm-usage']} if browser=='chromium' else {})) as b:
    for js in (True,False):
     for theme in (('light','dark') if browser=='chromium' else ('light',)):
      c=b.new_context(java_script_enabled=js,color_scheme=theme,reduced_motion='reduce')
      page=c.new_page()
      for w in (320,390,1440):
       page.set_viewport_size({'width':w,'height':844});page.goto(url)
       for mode,flow in [('program','Source + contract → Compare → Evidence'),('runtime','Signals → Timeline → Hypothesis')]:
        page.locator('label[for=atlas-'+mode+']').click()
        text=page.locator('.atlas-figure-'+mode+' .atlas-flow')
        expect(text).to_have_text(flow);expect(text).to_be_visible()
        expect(page.locator('.atlas-figure:not(.atlas-figure-'+mode+') .atlas-flow')).not_to_be_visible()
        if js:assert text.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')>=16
        if js:assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if js:
         for stage in ('0','2'):
          page.locator('#atlas-step').select_option(stage)
          expect(page.locator('.premium-atlas')).to_have_attribute('data-step',stage)
        if browser=='chromium' and js and theme=='light' and w==390:page.locator('.atlas-figure-'+mode).screenshot(path=str(OUT/f'{mode}-390.png'))
        if js:
         override=page.add_style_tag(content='html{font-size:200%!important}main>.section{content-visibility:visible!important}')
         assert text.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')>=32
         assert text.evaluate('(e)=>{let r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().right<=innerWidth+1}')
        if js:assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if js:override.evaluate('e=>e.remove()')
        rows.append(dict(browser=browser,js=js,theme=theme,width=w,mode=mode,result='pass'));print(browser,js,theme,w,mode,flush=True)
      c.close()
    c=b.new_context(viewport={'width':320,'height':844});page=c.new_page()
    page.goto(url+'profile/#review-path')
    expected=[('Trace an API contract','repolens/#demo'),('Inspect durable incident workflows','opsblaze/#engineering-decisions'),('Read the evaluation','opsblaze/#benchmark-insights')]
    for label,destination in expected:
     page.goto(url+'profile/#review-path');a=page.locator('#review-path').get_by_role('link',name=label);expect(a).to_have_attribute('href','/Portfolio/'+destination);a.click();assert page.url.endswith(destination)
     rows.append(dict(browser=browser,route=destination,result='pass'))
    page.goto(url+'evidence/');expect(page.locator('#search-status')).to_have_text('19 results')
    for query in ('open source','open-source','merged pull requests','Tesseract','PR-Agent'):
     page.locator('#search').fill(query);expect(page.locator('#search-results li:visible')).to_have_count(1);expect(page.locator('#search-results li:visible a')).to_have_attribute('href','/Portfolio/profile/#open-source')
     rows.append(dict(browser=browser,query=query,result='pass'))
    page.locator('#search-results li:visible a').click();expect(page.locator('#open-source a.upstream-pr')).to_have_count(7)
    c.close()
    c=b.new_context(java_script_enabled=False);page=c.new_page();page.goto(url+'evidence/');expect(page.locator('#search-results li:visible')).to_have_count(19);page.get_by_role('link',name='Open source contributions',exact=True).click();expect(page.locator('#open-source a.upstream-pr')).to_have_count(7);rows.append(dict(browser=browser,nojs_search=True,result='pass'));c.close()
 (OUT/'results.json').write_text(json.dumps(rows,indent=2));print(len(rows),'checks passed')
