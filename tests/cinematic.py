"""State-linked visual enhancements; no engine execution or external services."""
import json,os,threading,tempfile,re
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('CINEMATIC_OUT',str(ROOT/'reports'/'cinematic')));OUT.mkdir(parents=True,exist_ok=True)
rows=[]
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def add(browser,check,**detail):rows.append(dict(browser=browser,check=check,**detail))
with tempfile.TemporaryDirectory() as tmp:
 Path(tmp,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=tmp));threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/Portfolio/'
 with sync_playwright() as p:
  for name in os.environ.get('BROWSERS','chromium,firefox,webkit').split(','):
   kw={'executable_path':os.environ[name.upper()+'_EXECUTABLE']} if os.environ.get(name.upper()+'_EXECUTABLE') else {}
   if name=='chromium' and kw:kw['args']=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']
   with getattr(p,name).launch(**kw) as b:
    c=b.new_context(viewport={'width':390,'height':844},reduced_motion='no-preference')
    page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url);proof=page.locator('.role-line a[href="/Portfolio/profile/#open-source"]')
    expect(proof).to_be_visible();box=proof.bounding_box();assert box and box['y']+box['height']<844,(name,box)
    proof.focus();page.keyboard.press('Enter');expect(page).to_have_url(url+'profile/#open-source');expect(page.locator('#open-source a.upstream-pr')).to_have_count(7)
    for width in [320,390,768,1440]:
     page.set_viewport_size({'width':width,'height':844});page.goto(url+'profile/#open-source');page.reload()
     assert page.evaluate('parseFloat(getComputedStyle(document.documentElement).fontSize)')==16,(name,width,'standard font')
     s=page.locator('#open-source');expect(s.locator('time')).to_have_count(7);expect(s.locator('h2')).to_have_text('Open source contributions')
     assert s.locator('time').evaluate_all("els=>els.every(e=>e.getClientRects().length===1&&e.getBoundingClientRect().right<=innerWidth)")
     expect(s.locator('a.upstream-review')).to_have_count(7);expect(s.locator('a.upstream-test')).to_have_count(6)
     assert s.locator('.upstream-meta a').evaluate_all("els=>els.every(e=>e.getBoundingClientRect().height>=44&&getComputedStyle(e).whiteSpace==='nowrap')")
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width)
     if name=='chromium':s.screenshot(path=str(OUT/f'upstream-{width}.png'))
     if width in [320,390]:
      page.add_style_tag(content='html{font-size:200%!important}main>.section{content-visibility:visible!important}')
      assert page.evaluate('parseFloat(getComputedStyle(document.documentElement).fontSize)')==32,(name,width,'200% font')
      assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(name,width,'200% font override')
      assert s.locator('h2').evaluate("e=>{let r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().right<=innerWidth+1}"),(name,width,'200% heading')
      assert s.locator('.upstream-meta a,.upstream-meta span,.upstream-meta time').evaluate_all("els=>els.every(e=>{let r=e.getBoundingClientRect();return r.right<=innerWidth+1&&r.left>=-1})"),(name,width,'200% metadata')
     if width in [390,1440]:
      for theme in ['light','dark']:
       page.emulate_media(color_scheme=theme)
       page.goto(url+'profile/#open-source');page.reload()
       links=page.locator('#open-source .upstream-meta a')
       expect(links).to_have_count(20)
       links.first.focus();page.keyboard.press('Shift+Tab');page.keyboard.press('Tab')
       for i in range(links.count()):
        el=links.nth(i);label=el.get_attribute('aria-label');assert label and label.startswith(el.inner_text()+': ')
        expect(el).to_have_accessible_name(label);expect(el).to_be_focused()
        page.wait_for_function("()=>{let e=document.activeElement,r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.top<innerHeight&&r.bottom>0&&s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0}",timeout=1000)
        if i+1<links.count():page.keyboard.press('Tab')
      page.emulate_media(color_scheme='light')
    add(name,'upstream firstfold link and date/link ledger at four widths')
    for width in [390,1440]:
     page.set_viewport_size({'width':width,'height':900 if width>400 else 844});page.goto(url)
     field=page.locator('#hero-field');btn=page.locator('#section-motion')
     expect(btn).to_have_accessible_name('Pause graphics')
     expect(field.locator('canvas,svg,button,video')).to_have_count(0)
     expect(field.locator('img')).to_be_visible();assert field.locator('img').evaluate('(e)=>e.complete&&e.naturalWidth>0')
     prior=field.screenshot(animations='allow');page.wait_for_timeout(450);after=field.screenshot(animations='allow')
     assert prior==after,(name,width,'approved static hero pixels changed')
     assert field.evaluate('(e)=>e.getAnimations({subtree:true}).every(a=>a.playState!=="running")')
     if name=='chromium':field.screenshot(path=str(OUT/f'hero-static-{width}.png'),animations='allow')
     btn.click();expect(btn).to_have_accessible_name('Resume graphics')
     page.emulate_media(reduced_motion='reduce');expect(btn).to_have_accessible_name('Motion disabled')
     expect(page.locator('.hero-art img')).to_be_visible()
     page.emulate_media(reduced_motion='no-preference');expect(btn).to_have_accessible_name('Resume graphics')
    add(name,'static approved artwork across mobile/desktop; separate section pause and reduced-motion control')
    page.set_viewport_size({'width':1440,'height':900});page.goto(url+'repolens/#demo')
    studio=page.locator('#repo-studio');studio.scroll_into_view_if_needed();page.wait_for_timeout(120)
    page.locator('input[name="repo-stage"][value="compare"]').check();expect(studio).to_have_attribute('data-trace-pulse',re.compile('[ab]'))
    assert studio.locator('[data-node=request]').evaluate("e=>getComputedStyle(e,'::before').animationName").startswith('repo-arrive-')
    first=studio.get_attribute('data-trace-pulse');page.locator('#toy-operator').select_option('before');expect(studio).not_to_have_attribute('data-trace-pulse',first);expect(page.locator('#toy-verdict')).to_have_text('Matches this contract')
    page.locator('#toy-contract').check();expect(studio).not_to_have_attribute('data-trace-pulse',re.compile('[ab]'));expect(page.locator('#toy-verdict')).to_have_text('Unknown')
    page.emulate_media(reduced_motion='reduce');page.locator('#toy-contract').uncheck();assert studio.get_attribute('data-trace-pulse') is None;page.emulate_media(reduced_motion='no-preference')
    add(name,'known compare evidence pulse; withheld and reduced stay static')
    page.goto(url+'opsblaze/#demo');player=page.locator('.ops-player');top=player.locator('.ops-topology li')
    assert top.evaluate_all("els=>els.slice(0,3).every(e=>getComputedStyle(e,'::after').display!=='none')")
    page.locator('#toy-missing').check();expect(player).to_have_attribute('data-compare','on')
    assert top.evaluate_all("els=>els.slice(0,3).map(e=>getComputedStyle(e,'::after').display==='none')")==[True,False,True]
    page.locator('#toy-missing').uncheck();assert top.evaluate_all("els=>els.slice(0,3).every(e=>getComputedStyle(e,'::after').display!=='none')")
    add(name,'independent telemetry-gap case visually separates reference stages')
    page.set_viewport_size({'width':390,'height':844});page.goto(url+'writing/#note-1')
    titles={'flow-contract':'Follow the interface change','flow-outbox':'Persist intent before delivery','flow-review':'Investigation and permission'}
    for fid,title in titles.items():
     li=page.locator('#'+fid+' li');fig=page.locator('#'+fid).locator('..');toggle=fig.locator('.note-flow-toggle')
     expect(toggle).to_have_accessible_name('Trace stages: '+title)
     toggle.click();expect(fig).to_have_attribute('data-reading','on');expect(toggle).to_have_accessible_name('Pause trace: '+title)
     for i in range(li.count()):
      li.nth(i).evaluate("e=>{e.scrollIntoView({block:'center'});window.scrollBy(0,innerHeight*.125)}")
      expect(li.nth(i)).to_have_attribute('data-stage','',timeout=5000);expect(fig.locator('li[data-reached]')).to_have_count(i)
     li.first.evaluate("e=>{e.scrollIntoView({block:'center'});window.scrollBy(0,innerHeight*.125)}");expect(li.first).to_have_attribute('data-stage','',timeout=5000)
     if name=='chromium':fig.screenshot(path=str(OUT/f'{fid}.png'))
     toggle.click();expect(fig).not_to_have_attribute('data-reading','on');expect(toggle).to_have_accessible_name('Trace stages: '+title)
    page.emulate_media(reduced_motion='reduce');expect(page.locator('.note-flow-toggle').first).to_have_attribute('aria-disabled','true')
    add(name,'three opt-in scroll traces follow and reverse actual reading stages')
    assert not errors,(name,errors)
    c.close()
    c=b.new_context(java_script_enabled=False,viewport={'width':390,'height':844});page=c.new_page();page.goto(url+'writing/');expect(page.locator('.note-flow-toggle:visible')).to_have_count(0);expect(page.locator('.note-flow li')).to_have_count(10)
    c.close();add(name,'no-script reading figures preserve all ten steps')
(out:=OUT/'results.json').write_text(json.dumps(rows,indent=2));print(json.dumps({'checks':len(rows),'failures':0}))
