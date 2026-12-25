"""Actual safe browser motion controls and recorded state transitions; no engine/network tests."""
import json,os,threading,tempfile,time
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
rows=[]
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
def check(page,selector,expected):
 expect(page.locator(selector)).to_have_text(expected)
def add(browser,check_name,**extra):rows.append(dict(browser=browser,check=check_name,result='pass',**extra))
with tempfile.TemporaryDirectory() as temp:
 Path(temp,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=temp))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/Portfolio/'
 with sync_playwright() as p:
  for name in os.environ.get('BROWSERS','chromium,firefox,webkit').split(','):
   kw={}
   if os.environ.get(name.upper()+'_EXECUTABLE'):kw['executable_path']=os.environ[name.upper()+'_EXECUTABLE']
   if name=='chromium' and kw:kw['args']=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']
   with getattr(p,name).launch(**kw) as b:
    ctx=b.new_context(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    page=ctx.new_page();page.goto(url)
    field=page.locator('#hero-field');button=page.locator('#hero-motion');trace=page.locator('.hero-signal-amber')
    expect(button).to_be_visible();expect(button).to_have_text('Animate artwork');expect(button).to_have_accessible_name('Animate artwork');expect(field).not_to_have_attribute('data-pulse','on')
    assert field.evaluate("(e)=>e.getAnimations({subtree:true}).filter(a=>a.playState==='running').length")==0
    initial=field.bounding_box()
    button.focus();page.keyboard.press('Space');expect(button).to_have_text('Pause artwork');expect(button).to_have_accessible_name('Pause artwork')
    expect(field).to_have_attribute('data-pulse','on')
    page.wait_for_function("()=>document.querySelector('.hero-signal-amber').getAnimations().some(a=>a.playState==='running'&&a.currentTime>30)")
    t0=trace.evaluate("(e)=>e.getAnimations()[0].currentTime")
    page.wait_for_timeout(160)
    t1=trace.evaluate("(e)=>e.getAnimations()[0].currentTime")
    assert t1>t0,(name,t0,t1)
    new=field.bounding_box()
    assert initial and new and abs(initial['width']-new['width'])<1 and abs(initial['height']-new['height'])<1
    add(name,'opt-in actual CSS animation time advances, image geometry stable',first_ms=t0,second_ms=t1)
    if page.evaluate("matchMedia('(hover:hover) and (pointer:fine)').matches"):
     box=field.bounding_box();page.mouse.move(box['x']+box['width']*.25,box['y']+box['height']*.3)
     expect(field).to_have_attribute('data-light','on')
     old=page.locator('#hero-light').evaluate("(e)=>e.style.transform")
     page.mouse.move(box['x']+box['width']*.67,box['y']+box['height']*.6)
     page.wait_for_function("(old)=>document.getElementById('hero-light').style.transform!==old",arg=old)
     page.mouse.move(8,8);expect(field).not_to_have_attribute('data-light','on')
     add(name,'pointer position changes lighting; leave cancels')
    button.focus();page.keyboard.press('Enter');expect(button).to_have_text('Animate artwork');expect(button).to_have_accessible_name('Animate artwork');expect(field).not_to_have_attribute('data-motion-active','on');expect(field).not_to_have_attribute('data-pulse','on')
    page.wait_for_timeout(250);assert field.evaluate("(e)=>e.getAnimations({subtree:true}).filter(a=>a.playState==='running').length")==0
    add(name,'keyboard pause stops motion')
    page.locator('footer').scroll_into_view_if_needed();field.scroll_into_view_if_needed();expect(field).not_to_have_attribute('data-motion-active','on')
    button.click();button.click();expect(button).to_have_text('Animate artwork');expect(field).not_to_have_attribute('data-motion-active','on')
    add(name,'manual pause survives offscreen reentry and rapid toggles')
    button.click();expect(field).to_have_attribute('data-motion-active','on')
    page.locator('footer').scroll_into_view_if_needed();expect(field).not_to_have_attribute('data-motion-active','on')
    field.scroll_into_view_if_needed();expect(field).to_have_attribute('data-motion-active','on')
    page.emulate_media(reduced_motion='reduce');expect(button).to_have_attribute('aria-disabled','true');expect(button).to_have_text('Motion disabled');expect(button).to_have_accessible_name('Motion disabled');expect(field).not_to_have_attribute('data-motion-active','on')
    assert field.evaluate("(e)=>e.getAnimations({subtree:true}).filter(a=>a.playState==='running').length")==0
    page.emulate_media(reduced_motion='no-preference');expect(button).to_have_attribute('aria-disabled','false');expect(button).to_have_text('Animate artwork');expect(button).to_have_accessible_name('Animate artwork')
    add(name,'offscreen suspension and dynamic reduced motion; no auto re-enable')
    button.click();expect(field).to_have_attribute('data-motion-active','on')
    page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))");expect(field).not_to_have_attribute('data-motion-active','on');expect(field).not_to_have_attribute('data-pulse','on')
    page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow'))");expect(field).to_have_attribute('data-motion-active','on')
    button.click();expect(field).not_to_have_attribute('data-motion-active','on')
    add(name,'controlled simulated pagehide/pageshow lifecycle state; not a real background-tab measurement')
    # User-chosen domain reveals current conceptual signal, not focus-triggered movement.
    page.locator('label[for="atlas-runtime"]').click();expect(page.locator('#atlas-runtime')).to_be_checked();expect(page.locator('.atlas-figure-runtime')).to_be_visible()
    page.wait_for_function("()=>document.querySelector('.atlas-figure-runtime .premium-trace').getAnimations().some(a=>a.playState==='running')")
    add(name,'domain selection draws active path')
    page.emulate_media(reduced_motion='reduce')
    page.locator('label[for="atlas-program"]').click();expect(page.locator('.atlas-figure-program')).to_be_visible()
    assert page.locator('.atlas-figure-program .premium-trace').evaluate("(e)=>e.getAnimations().filter(a=>a.playState==='running').length")==0
    page.emulate_media(reduced_motion='no-preference')
    add(name,'domain transition stops under reduced motion')
    page.goto(url+'repolens/#demo');expect(page.locator('#repo-studio')).to_be_visible()
    page.locator('#toy-input').select_option('old');page.locator('#toy-operator').select_option('after');page.locator('input[name="repo-stage"][value="compare"]').check()
    check(page,'#trace-request','quantity');check(page,'#trace-contract','units');check(page,'#trace-verdict','Missing key')
    page.locator('#toy-contract').check();check(page,'#trace-contract','Not provided');check(page,'#trace-verdict','Unknown')
    page.locator('#toy-contract').uncheck();page.locator('#toy-input').select_option('new');check(page,'#trace-verdict','Key present')
    expect(page.locator('#repo-studio')).to_have_attribute('data-stage','compare')
    add(name,'technical trace reflects mismatch, unknown, compatible state')
    page.goto(url+'opsblaze/#demo');scrub=page.locator('#ops-scrub');expect(scrub).to_be_visible();expect(scrub).to_have_value('0')
    scrub.focus();page.keyboard.press('ArrowRight');check(page,'#ops-stage-heading','P06 · Target unavailable');check(page,'#ops-replay-count','5')
    page.locator('#toy-missing').check();check(page,'#ops-stage-heading','P13 · Missing telemetry');check(page,'#ops-replay-count','1');expect(page.locator('.ops-event-marks [data-recorded]')).to_have_count(1)
    scrub.focus();page.keyboard.press('ArrowRight');check(page,'#ops-stage-heading','P13 · Abstained');check(page,'#ops-replay-result','Abstained; high uncertainty')
    page.keyboard.press('End');check(page,'#ops-stage-heading','P07 · Healthy after restoration');check(page,'#ops-replay-count','5')
    page.keyboard.press('Home');check(page,'#ops-stage-heading','P05 · Healthy')
    add(name,'recorded incident scrub preserves independent P13 comparison')
    page.goto(url+'opsblaze/#benchmarks')
    active=page.locator('.case-index a[href="#benchmarks"]')
    expect(active).to_have_attribute('aria-current','location')
    page.locator('.case-index a[href="#benchmark-insights"]').click()
    assert page.url.endswith('#benchmark-insights')
    expect(page.locator('.case-index a[href="#benchmark-insights"]')).to_have_attribute('aria-current','location')
    add(name,'native scroll and fragment orientation without hijacking')
    page.goto(url+'opsblaze/#benchmarks')
    f=page.locator('#filter');f.select_option('integration')
    page.evaluate("""()=>{document.getElementById('filter').addEventListener('change',()=>{window.chartMotion=[...document.querySelectorAll('#benchmarks tr:not([hidden]) .bar span')].flatMap(e=>e.getAnimations()).map(a=>a.effect.getTiming().duration)})}""")
    f.select_option('ranking');expect(page.locator('#benchmarks tbody tr:visible')).to_have_count(6)
    assert page.evaluate("window.chartMotion") == [240,240,240,240]
    assert page.locator('#benchmarks tr:visible .count').all_text_contents()==['9/43','7/43','22/43','33/43','0/9','0/1']
    page.emulate_media(reduced_motion='reduce');f.select_option('integration');f.select_option('ranking')
    assert page.evaluate("window.chartMotion")==[]
    assert page.locator('#benchmarks tr:visible .count').all_text_contents()==['9/43','7/43','22/43','33/43','0/9','0/1']
    add(name,'rank filter animates real bars only, exact values unchanged and reduced-motion static')

    ctx.close()
    if name=='chromium':
     # Real-time observation of finite ambient activation and no fourth pulse.
     finite=b.new_context(viewport={'width':1440,'height':900},reduced_motion='no-preference')
     fp=finite.new_page();fp.goto(url)
     fp.locator('#hero-motion').scroll_into_view_if_needed()
     fp.locator('#hero-field').evaluate("""e=>{window.motionPulses=0;new MutationObserver(rs=>{for(const r of rs)if(r.attributeName==='data-pulse'&&r.oldValue===null)window.motionPulses++}).observe(e,{attributes:true,attributeOldValue:true})}""")
     fp.locator('#hero-motion').click()
     fp.wait_for_function("()=>window.motionPulses===1")
     fp.wait_for_timeout(28500)
     assert fp.evaluate("window.motionPulses")==3,fp.evaluate("window.motionPulses")
     expect(fp.locator('#hero-field')).not_to_have_attribute('data-pulse','on')
     finite.close();add(name,'three bounded ambient pulses; no fourth within full next interval')
     touch=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='no-preference')
     tp=touch.new_page();tp.goto(url);tp.locator('#hero-motion').tap();expect(tp.locator('#hero-field')).to_have_attribute('data-pulse','on')
     expect(tp.locator('#hero-field')).not_to_have_attribute('data-pulse','on',timeout=4000)
     box=tp.locator('#hero-field').bounding_box();tp.touchscreen.tap(box['x']+box['width']*.25,box['y']+box['height']*.35)
     expect(tp.locator('#hero-field')).to_have_attribute('data-pulse','on')
     assert tp.locator('#hero-field').get_attribute('data-light')!='on'
     tp.locator('#hero-motion').tap();expect(tp.locator('#hero-field')).not_to_have_attribute('data-motion-active','on')
     touch.close();add(name,'actual native touch tap creates finite pulse without hover lighting')

    static=b.new_context(java_script_enabled=False,viewport={'width':390,'height':844})
    sp=static.new_page();sp.goto(url);expect(sp.locator('.hero-art img')).to_be_visible();expect(sp.locator('#hero-motion')).not_to_be_visible()
    assert sp.locator('.hero-art img').evaluate('(e)=>e.complete&&e.naturalWidth>0')
    assert sp.locator('.hero-signal-amber').evaluate("(e)=>getComputedStyle(e).opacity")== '0'
    static.close();add(name,'non-JavaScript static image fallback')
 server.shutdown()
print(json.dumps({'cases':rows,'errors':[]},indent=2))
