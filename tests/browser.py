"""Actual browser qualification. Requires playwright and installed browsers.
Optional CHROMIUM_EXECUTABLE and AXE_JS paths only for test runner.
"""
import json,os,sys,threading,tempfile,contextlib
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
ROUTES=['','repolens/','opsblaze/','writing/','evidence/','profile/','privacy/','accessibility/','404.html']
WIDTHS=[320,375,390,768,1024,1440,1920]
BROWSERS=os.environ.get('BROWSERS','chromium,firefox,webkit').split(',')
results=[];errors=[]
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as tmp:
 Path(tmp,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=tmp))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/Portfolio/'
 with sync_playwright() as pw:
  for name in BROWSERS:
   browser_type=getattr(pw,name)
   kwargs={}
   if name=='chromium' and os.environ.get('CHROMIUM_EXECUTABLE'):kwargs={'executable_path':os.environ['CHROMIUM_EXECUTABLE'],'args':['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']}
   with browser_type.launch(**kwargs) as browser:
    context=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce')
    page=context.new_page()
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda req:errors.append('External runtime request '+req.url) if not req.url.startswith(url) and not req.url.startswith('data:') else None)
    for width in WIDTHS:
     page.set_viewport_size({'width':width,'height':900 if width>=768 else 844})
     for route in ROUTES:
      response=page.goto(url+route)
      assert response and response.ok,(name,width,route)
      expect(page.locator('h1')).to_have_count(1)
      assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(name,width,route,'page overflow')
      results.append({'browser':name,'width':width,'route':route,'result':'pass'})
    page.goto(url);page.keyboard.press('Tab');expect(page.locator('.skip')).to_be_focused()
    page.locator('#theme').click();theme=page.evaluate('document.documentElement.dataset.theme')
    assert theme in ('light','dark');page.reload();assert page.evaluate('document.documentElement.dataset.theme')==theme
    page.goto(url+'repolens/');page.locator('details summary').first.click();expect(page.locator('details').first).to_have_attribute('open','')
    page.locator('#toy-input').select_option('even');expect(page.locator('#toy-output')).to_contain_text('toy output 3')
    page.locator('#toy-input').select_option('odd');expect(page.locator('#toy-output')).to_contain_text('2.5')
    page.goto(url+'opsblaze/');page.locator('#toy-missing').check();expect(page.locator('#toy-output')).to_contain_text('Dependency observation missing')
    page.locator('#filter').select_option('integration');expect(page.locator('tbody tr:visible')).to_have_count(1)
    page.locator('#filter').select_option('ranking');expect(page.locator('tbody tr:visible')).to_have_count(6)
    page.locator('#filter').select_option('all');expect(page.locator('tbody tr:visible')).to_have_count(7)
    page.goto(url+'evidence/');page.locator('#search').fill('localization');expect(page.locator('#search-results li:visible')).to_have_count(2)
    page.locator('#search').fill('not-a-real-term');expect(page.locator('#search-status')).to_have_text('0 results')
    page.locator('#search').fill('');expect(page.locator('#search-results li:visible')).to_have_count(8)
    results.append({'browser':name,'interactions':'theme persistence, skip link, details, toy controls, filters, search','result':'pass'})
    if os.environ.get('AXE_JS'):
     for route in ROUTES:
      for theme in ('light','dark'):
       page.goto(url+route)
       if page.evaluate('document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")')!=theme:page.locator('#theme').click()
       page.add_script_tag(path=os.environ['AXE_JS'])
       axe=page.evaluate("async()=>{const r=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {violations:r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)})),passes:r.passes.length}}")
       results.append({'browser':name,'route':route,'theme':theme,'axe':axe})
       if axe['violations']:errors.append(str((route,theme,axe['violations'])))
    if os.environ.get('SCREENSHOTS') and name=='chromium':
     out=Path(os.environ['SCREENSHOTS']);out.mkdir(parents=True,exist_ok=True)
     for route in ('','repolens/','opsblaze/'):
      for width in (390,1440):
       page.set_viewport_size({'width':width,'height':844 if width==390 else 900});page.goto(url+route);
       if page.locator('#theme').get_attribute('aria-label')=='Switch to light mode':page.locator('#theme').click()
       page.screenshot(path=str(out/f'{route.strip("/") or "home"}-{width}.png'),full_page=True)
       page.locator('#theme').click();page.screenshot(path=str(out/f'{route.strip("/") or "home"}-{width}-dark.png'),full_page=True)
    nojs=browser.new_context(java_script_enabled=False)
    np=nojs.new_page();np.goto(url+'repolens/');expect(np.locator('h1')).to_have_text('RepoLens');np.locator('details summary').first.click();expect(np.locator('details').first).to_have_attribute('open','')
    assert not np.locator('#theme').is_visible()
    nojs.close();context.close()
 server.shutdown()
report={'cases':results,'errors':errors}
print(json.dumps(report,indent=2))
if errors:sys.exit(1)
