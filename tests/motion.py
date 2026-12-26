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
    field=page.locator('#hero-field');button=page.locator('#section-motion')
    expect(field.locator('img')).to_be_visible()
    expect(field.locator('canvas,svg,button,video')).to_have_count(0)
    expect(page.locator('#hero-motion,#hero-live')).to_have_count(0)
    assert field.locator('img').evaluate('(e)=>e.complete&&e.naturalWidth>0')
    def still():
     snap=field.screenshot(animations='allow')
     page.wait_for_timeout(600)
     assert field.screenshot(animations='allow')==snap,(name,'approved static hero changed')
     assert field.evaluate('(e)=>e.getAnimations({subtree:true}).every(a=>a.playState!=="running")')
     return snap
    snap=still()
    box=field.bounding_box();page.mouse.move(box['x']+box['width']*.25,box['y']+box['height']*.3)
    page.wait_for_timeout(350);assert field.screenshot(animations='allow')==snap
    page.mouse.move(box['x']+box['width']*.75,box['y']+box['height']*.7)
    page.wait_for_timeout(350);assert field.screenshot(animations='allow')==snap
    add(name,'approved hero remains pixel-static before and after pointer input; no graphical overlay or animated descendant')
    expect(button).to_have_accessible_name('Pause graphics')
    button.focus();page.keyboard.press('Space');expect(button).to_have_accessible_name('Resume graphics')
    assert page.locator('html').get_attribute('data-motion-paused')=='true'
    page.emulate_media(reduced_motion='reduce');expect(button).to_have_accessible_name('Motion disabled')
    page.emulate_media(reduced_motion='no-preference');expect(button).to_have_accessible_name('Resume graphics')
    assert page.locator('html').get_attribute('data-motion-paused')=='true'
    add(name,'section graphics pause is keyboard operable and manual pause survives reduced-motion preference toggling')
    # User-chosen domain, actual geometry under global section pause/reduced.
    page.locator('label[for="atlas-runtime"]').click()
    expect(page.locator('#atlas-runtime')).to_be_checked();expect(page.locator('.atlas-figure-runtime')).to_be_visible()
    def atlas_state():
     return page.locator('.atlas-figure-runtime svg:visible').evaluate("""e=>[...e.querySelectorAll('.atlas-packet,.atlas-gate-top,.atlas-gate-bottom,.atlas-result,.atlas-route')].map(x=>[x.getAttribute('transform'),x.getAttribute('d'),getComputedStyle(x).transform,getComputedStyle(x).strokeDashoffset])""")
    scene=page.locator('.atlas-figure-runtime svg:visible');scene.scroll_into_view_if_needed()
    page.wait_for_timeout(350);still_atlas=atlas_state();assert len(still_atlas)>=6
    page.wait_for_timeout(500);assert atlas_state()==still_atlas,(name,'paused Atlas advances')
    button.click();expect(button).to_have_text('Pause graphics');scene.scroll_into_view_if_needed()
    page.wait_for_timeout(350);start=atlas_state();page.wait_for_timeout(550);assert atlas_state()!=start,(name,'Atlas resumes without real geometry')
    add(name,'global section pause/resume freezes and advances actual visible atlas geometry')
    page.locator('#atlas-step').select_option('2');expect(page.locator('.premium-atlas')).to_have_attribute('data-step','2')
    page.emulate_media(reduced_motion='reduce');expect(button).to_have_text('Motion disabled')
    page.wait_for_timeout(350);stopped=atlas_state();page.wait_for_timeout(500);assert atlas_state()==stopped,(name,'reduced motion Atlas advances')
    page.locator('label[for="atlas-program"]').click();expect(page.locator('.atlas-figure-program')).to_be_visible()
    page.locator('#atlas-step').select_option('0');expect(page.locator('#atlas-state')).to_have_text('Read source and contract')
    page.emulate_media(reduced_motion='no-preference');expect(button).to_have_text('Pause graphics')
    add(name,'domain and stage controls remain functional in reduced motion with actual geometry frozen')
    page.goto(url+'repolens/#demo');expect(page.locator('#repo-studio')).to_be_visible()
    page.locator('#toy-input').select_option('old');page.locator('#toy-operator').select_option('after');page.locator('input[name="repo-stage"][value="compare"]').check()
    check(page,'#trace-request','quantity');check(page,'#trace-contract','units');check(page,'#trace-verdict','Missing key')
    page.locator('#toy-contract').check();check(page,'#trace-contract','Not provided');check(page,'#trace-verdict','Unknown')
    page.locator('#toy-contract').uncheck();page.locator('#toy-input').select_option('new');check(page,'#trace-verdict','Key present')
    expect(page.locator('#repo-studio')).to_have_attribute('data-stage','compare')
    add(name,'technical trace reflects mismatch, unknown, compatible state')
    page.locator('#repo-tour-reset').click();expect(page.locator('input[name="repo-stage"][value="inputs"]')).to_be_checked()
    page.locator('#repo-tour-toggle').click();check(page,'#repo-tour-toggle','Pause walkthrough')
    expect(page.locator('input[name="repo-stage"][value="operator"]')).to_be_checked(timeout=3500)
    page.locator('#repo-tour-toggle').click();check(page,'#repo-tour-toggle','Play walkthrough')
    page.wait_for_timeout(1700);expect(page.locator('input[name="repo-stage"][value="operator"]')).to_be_checked()
    page.locator('#repo-tour-toggle').click()
    expect(page.locator('input[name="repo-stage"][value="compare"]')).to_be_checked(timeout=4000);check(page,'#repo-tour-toggle','Replay walkthrough')
    expect(page.locator('#repo-tour-status')).to_contain_text('Step 4 of 4. Complete.')
    page.emulate_media(reduced_motion='reduce');expect(page.locator('#repo-tour-toggle')).to_have_attribute('aria-disabled','true')
    page.emulate_media(reduced_motion='no-preference');expect(page.locator('#repo-tour-toggle')).to_have_attribute('aria-disabled','false')
    add(name,'finite RepoLens reasoning journey play/pause and reduced-motion manual fallback')
    page.locator('#repo-tour-reset').click();check(page,'#repo-tour-status','Step 1 of 4. Ready.')
    page.locator('#repo-tour-toggle').click();expect(page.locator('input[name="repo-stage"][value="operator"]')).to_be_checked(timeout=3500)
    page.emulate_media(reduced_motion='reduce');expect(page.locator('#repo-tour-toggle')).to_have_attribute('aria-disabled','true')
    page.locator('#repo-tour-toggle').focus();page.keyboard.press('Space');page.keyboard.press('Enter')
    page.wait_for_timeout(1650);expect(page.locator('input[name="repo-stage"][value="operator"]')).to_be_checked()
    page.locator('input[name="repo-stage"][value="compare"]').check();page.locator('#toy-contract').check();check(page,'#trace-verdict','Unknown');check(page,'#trace-contract','Not provided')
    page.locator('#toy-contract').uncheck();page.emulate_media(reduced_motion='no-preference');expect(page.locator('#repo-tour-toggle')).not_to_have_attribute('aria-disabled','true')
    page.locator('#repo-tour-reset').click();page.locator('#repo-tour-toggle').click();page.locator('#toy-input').select_option('old')
    check(page,'#repo-tour-toggle','Play walkthrough');check(page,'#trace-verdict','Missing key')
    page.locator('#repo-tour-toggle').click();page.locator('#repo-tour-reset').click();check(page,'#repo-tour-status','Step 1 of 4. Ready.')
    page.locator('#repo-tour-toggle').click();page.locator('footer').scroll_into_view_if_needed();check(page,'#repo-tour-toggle','Play walkthrough')
    page.locator('#repo-studio').scroll_into_view_if_needed();check(page,'#repo-tour-toggle','Play walkthrough')
    add(name,'active tour reduced motion, manual stage/fixture and offscreen/reset cancellation')


    page.goto(url+'opsblaze/#demo');scrub=page.locator('#ops-scrub');expect(scrub).to_be_visible();expect(scrub).to_have_value('0')
    scrub.focus();page.keyboard.press('ArrowRight');check(page,'#ops-stage-heading','P06 · Target unavailable');check(page,'#ops-replay-count','5')
    page.locator('#toy-missing').check();check(page,'#ops-stage-heading','P13 · Missing telemetry');check(page,'#ops-replay-count','1');expect(page.locator('.ops-event-marks [data-recorded]')).to_have_count(1)
    scrub.focus();page.keyboard.press('ArrowRight');check(page,'#ops-stage-heading','P13 · Abstained');check(page,'#ops-replay-result','Abstained; high uncertainty')
    page.keyboard.press('End');check(page,'#ops-stage-heading','P07 · Healthy after restoration');check(page,'#ops-replay-count','5')
    page.keyboard.press('Home');check(page,'#ops-stage-heading','P05 · Healthy')
    add(name,'recorded incident scrub preserves independent P13 comparison')
    source=page.locator('#ops-replay-source')
    ranges={'P05':'L344-L367','P06':'L369-L397','P07':'L399-L422','P13':'L562-L584'}
    for compared in (False,True):
     page.locator('#toy-missing').set_checked(compared)
     scrub.focus();page.keyboard.press('Home')
     cases=['P05','P13' if compared else 'P06','P13' if compared else 'P06','P07']
     for stage,case in enumerate(cases):
      if stage:page.keyboard.press('ArrowRight')
      check(page,'#ops-replay-source','Inspect recorded source row '+case+' ↗')
      expect(source).to_have_attribute('href','https://github.com/yashaskn8/OpsBlaze/blob/670e37c980a37fac04af9eb77176ce68884c6e55/docs/engineering/TITAN_LIVE_PROMETHEUS_QUALIFICATION.json#'+ranges[case])
    add(name,'exact stage-linked evidence receipt in all eight recorded replay states')
    page.locator('#ops-reset').click();page.locator('#ops-play').click();expect(page.locator('#ops-play')).to_have_text('Pause')
    page.emulate_media(reduced_motion='reduce');expect(page.locator('#ops-play')).to_have_attribute('aria-disabled','true')
    expect(page.locator('#ops-play')).to_have_text('Manual steps');paused=page.locator('#ops-stage-counter').inner_text()
    page.locator('#ops-play').focus();page.keyboard.press('Space');page.keyboard.press('Enter')
    page.wait_for_timeout(2200);expect(page.locator('#ops-stage-counter')).to_have_text(paused)
    scrub.focus();page.keyboard.press('End');expect(page.locator('#ops-stage-counter')).to_have_text('SIGNAL 04 / 04')
    page.emulate_media(reduced_motion='no-preference');expect(page.locator('#ops-play')).to_have_text('Play')
    add(name,'Ops reduced-motion change stops active playback; manual controls remain available and no auto-resume')
    for attempt in range(2):
     page.locator('#ops-reset').click();page.locator('#ops-play').click();expect(page.locator('#ops-play')).to_have_text('Pause')
     page.locator('footer').scroll_into_view_if_needed();expect(page.locator('#ops-play')).to_have_text('Play')
     const_stage=page.locator('#ops-stage-counter').inner_text()
     page.wait_for_timeout(250);expect(page.locator('#ops-stage-counter')).to_have_text(const_stage)
    add(name,'Ops active-only visibility observer cancels across two distinct play sessions')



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
    reduced_ctx=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce')
    rp=reduced_ctx.new_page();rp.goto(url);rb=rp.locator('#section-motion');rf=rp.locator('#hero-field')
    expect(rb).to_have_accessible_name('Motion disabled');expect(rb).to_have_attribute('aria-disabled','true')
    expect(rb).to_have_accessible_description('Your reduced-motion preference is active.')
    expect(rf.locator('canvas,svg,button,video')).to_have_count(0);expect(rp.locator('.hero-art img')).to_be_visible()
    rb.focus();rp.keyboard.press('Space');rp.keyboard.press('Enter');expect(rb).to_have_text('Motion disabled')
    assert rp.locator('html').get_attribute('data-motion-paused')=='true'
    rp.emulate_media(reduced_motion='no-preference');expect(rb).to_have_text('Pause graphics')
    assert rp.locator('html').get_attribute('data-motion-paused')=='false'
    reduced_ctx.close();add(name,'initial reduced-motion control resists native keyboard activation; static artwork preserved')
    if name=='chromium':
     touch=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='no-preference')
     tp=touch.new_page();tp.goto(url);tf=tp.locator('#hero-field')
     before=tf.screenshot(animations='allow');box=tf.bounding_box()
     for x,y in ((.25,.35),(.75,.6)):
      tp.touchscreen.tap(box['x']+box['width']*x,box['y']+box['height']*y)
      tp.wait_for_timeout(400);assert tf.screenshot(animations='allow')==before
     touch.close();add(name,'actual native touch does not alter approved hero artwork')
    static=b.new_context(java_script_enabled=False,viewport={'width':390,'height':844})
    sp=static.new_page();sp.goto(url);expect(sp.locator('.hero-art img')).to_be_visible();expect(sp.locator('#section-motion')).not_to_be_visible()
    assert sp.locator('.hero-art img').evaluate('(e)=>e.complete&&e.naturalWidth>0')
    expect(sp.locator('#hero-motion,#hero-live')).to_have_count(0)
    sp.goto(url+'repolens/#demo');expect(sp.locator('#repo-tour-toggle')).not_to_be_visible();expect(sp.locator('#repo-tour-reset')).not_to_be_visible();expect(sp.locator('#toy-verdict')).to_have_text('Mismatch');expect(sp.locator('#toy-reference tbody tr')).to_have_count(4)
    static.close();add(name,'non-JavaScript static image and contract fallback')
 server.shutdown()
print(json.dumps({'cases':rows,'errors':[]},indent=2))
