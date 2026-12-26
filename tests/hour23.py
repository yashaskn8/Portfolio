"""Native checks for editorial, orientation and touch behavior. Local static site only."""
import os,json,tempfile,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get("HOUR23_OUT",str(ROOT.parent/"v7-hour23-final"/"hour23")))
OUT.mkdir(parents=True,exist_ok=True)
BASELINE=Path(os.environ.get("HOUR23_BASELINE",str(ROOT.parent/"PortfolioUpstreamRecovered"/"source"/"dist")))
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
PROBE="""(() => {const Native=window.IntersectionObserver;window.orientationReceipts=[];window.IntersectionObserver=class extends Native {constructor(cb,options){super((entries,observer)=>{const e=entries.find(v=>['benchmarks','benchmark-insights'].includes(v.target.id));if(e&&e.rootBounds)window.orientationReceipts.push({margin:observer.rootMargin,height:e.rootBounds.height,top:e.rootBounds.top,viewport:[innerWidth,innerHeight]});cb(entries,observer)},options)}}})()"""
rows=[]
def record(browser,check,**kw):rows.append(dict(browser=browser,check=check,**kw))
def rect(loc):return loc.bounding_box()
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp);(tmp/'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True);(tmp/'baseline').mkdir();(tmp/'baseline'/'Portfolio').symlink_to(BASELINE,target_is_directory=True)
 # Baseline must use /Portfolio path too, so serve a separate local server.
 servers=[]
 for directory in [tmp,tmp/'baseline']:
  http=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(directory)))
  threading.Thread(target=http.serve_forever,daemon=True).start();servers.append(http)
 url=f'http://127.0.0.1:{servers[0].server_port}/Portfolio/'
 old=f'http://127.0.0.1:{servers[1].server_port}/Portfolio/'
 with sync_playwright() as p:
  for browser in os.environ.get('BROWSERS','chromium,firefox,webkit').split(','):
   exe=os.environ[browser.upper()+'_EXECUTABLE']
   with getattr(p,browser).launch(executable_path=exe,**({'args':['--no-sandbox','--disable-dev-shm-usage']} if browser=='chromium' else {})) as b:
    c=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');c.add_init_script(PROBE)
    page=c.new_page()
    for width,height in [(390,844),(1440,900),(844,390)]:
     page.set_viewport_size({'width':width,'height':height});page.goto(old+'opsblaze/#benchmarks');page.reload()
     page.wait_for_function("([w,h])=>orientationReceipts.some(r=>r.viewport[0]===w&&r.viewport[1]===h&&r.margin.includes('%'))",arg=[width,height],timeout=4000)
     prior=page.evaluate("orientationReceipts.filter(r=>r.margin.includes('%')).at(-1)")
     assert abs(prior['height']-.30*height)<=2 and abs(prior['top']-.12*height)<=2,(browser,width,height,prior)
     page.goto(url+'opsblaze/#benchmarks')
     page.locator('#benchmarks').evaluate('e=>e.scrollIntoView({block:"start",behavior:"instant"})')
     page.wait_for_function("([w,h])=>orientationReceipts.some(r=>r.viewport[0]===w&&r.viewport[1]===h&&r.margin.includes('%'))",arg=[width,height],timeout=4000)
     cur=page.evaluate("orientationReceipts.filter(r=>r.margin.includes('%')).at(-1)")
     assert abs(cur['height']-.30*height)<=2 and abs(cur['top']-.12*height)<=2,(browser,width,height,cur)
     expect(page.locator('.case-index a[href="#benchmarks"]')).to_have_attribute('aria-current','location')
     page.locator('.case-index a[href="#benchmark-insights"]').click();assert page.url.endswith('#benchmark-insights')
     expect(page.locator('.case-index a[href="#benchmark-insights"]')).to_have_attribute('aria-current','location')
     expect(page.locator('.case-index a[aria-current="location"]')).to_have_count(1)
     record(browser,'native observer root geometry, fragment navigation',width=width,height=height,baseline=prior,candidate=cur)
    page.set_viewport_size({'width':1440,'height':900})
    page.locator('#benchmarks').evaluate('e=>e.scrollIntoView({block:"start",behavior:"instant"})')
    page.wait_for_function("orientationReceipts.some(r=>r.viewport[0]===1440&&Math.abs(r.height-270)<=2)",timeout=4000)
    expect(page.locator('.case-index a[href="#benchmarks"]')).to_have_attribute('aria-current','location')
    record(browser,'native observer retained correct geometry after resize without reload',receipt=page.evaluate("orientationReceipts.filter(r=>r.viewport[0]===1440).at(-1)"))
    # Original hero layout retained, clearer text and evidence entry visible.
    for w in [320,390,768,1440]:
     page.set_viewport_size({'width':w,'height':844 if w<900 else 900})
     page.goto(url)
     expect(page.locator('.hero-main .lead')).to_contain_text('functional correctness and operational reliability')
     expect(page.locator('.hero-main .role-line')).to_contain_text('agentic AI infrastructure')
     expect(page.locator('.role-line a')).to_have_attribute('href','/Portfolio/profile/#open-source')
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(browser,w,'home overflow')
    record(browser,'first-fold copy at four widths, original proof entry')
    page.set_viewport_size({'width':1440,'height':900});page.goto(old+'writing/');page.reload()
    old_note=page.locator('#note-1')
    old_gap=rect(old_note.locator('.note-figure'))['y']-rect(old_note.locator('.note-heading'))['y']
    assert old_gap>2,(browser,'baseline note alignment',old_gap)
    if browser=='chromium':old_note.screenshot(path=str(OUT/'baseline-note-1-1440.png'))
    for w in [320,390,768,1440]:
     page.set_viewport_size({'width':w,'height':844 if w<900 else 900})
     for theme in ['light','dark'] if w in (390,1440) else ['light']:
      page.emulate_media(color_scheme=theme);page.goto(url+'writing/');page.reload()
      cues=page.locator('.notes-contents a small')
      assert cues.all_text_contents()==['Contract walkthrough','Transactional outbox','Scoped evaluation','Controlled workflow']
      expect(page.locator('.note-evidence a')).to_have_count(8)
      assert page.locator('.notes-contents a,.note-evidence a').evaluate_all('els=>els.every(e=>e.getBoundingClientRect().height>=44&&e.getBoundingClientRect().left>=-1&&e.getBoundingClientRect().right<=innerWidth+1)')
      assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
      for i in range(1,5):
       note=page.locator(f'#note-{i}');heading=rect(note.locator('.note-heading'));figure=rect(note.locator('.note-figure'));lead=rect(note.locator('.magazine-standfirst'))
       assert heading and figure and lead
       if w>780:
        assert abs(heading['y']-figure['y'])<=2 and heading['x']+heading['width']<=figure['x']+1,(browser,w,i,heading,figure)
       else:
        assert heading['y']+heading['height']<=lead['y']+1 and lead['y']+lead['height']<=figure['y']+1,(browser,w,i)
      if browser=='chromium' and w in [390,1440]:
       page.locator('.notes-contents').screenshot(path=str(OUT/f'notes-index-{w}-{theme}.png'))
       page.locator('#note-1').screenshot(path=str(OUT/f'note-1-{w}-{theme}.png'))
     if w in [320,390]:
      page.add_style_tag(content='html{font-size:200%!important}main>.section{content-visibility:visible!important}')
      assert page.evaluate('parseFloat(getComputedStyle(document.documentElement).fontSize)')==32
      assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(browser,w,'200% font overflow')
      assert page.locator('.notes-contents a,.note-evidence a,.note-heading h2').evaluate_all('els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth+1&&e.getBoundingClientRect().left>=-1)')
    record(browser,'notes editorial reading order, 8 accessible evidence links, artifact cues, standard and 200% fonts',baseline_figure_heading_gap_px=old_gap,candidate_figure_heading_gap_px='<=2 verified for all four articles')
    page.goto(url+'profile/#competencies');expect(page.locator('#competencies a[href="#open-source"]')).to_have_count(1)
    page.locator('#competencies a[href="#open-source"]').click();expect(page.locator('#open-source a.upstream-pr')).to_have_count(7)
    record(browser,'competency evidence routes to reviewed upstream record')
    c.close()
    if browser in ('chromium','webkit'):
     t=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
     page=t.new_page();page.goto(url);page.locator('.hero-brief a').first.tap();expect(page).to_have_url(url+'repolens/#demo')
     page.locator('.contract-choice span').tap();expect(page.locator('#toy-contract')).to_be_checked();expect(page.locator('#toy-verdict')).to_contain_text('Unknown')
     page.locator('.contract-choice span').tap();expect(page.locator('#toy-contract')).not_to_be_checked();expect(page.locator('#toy-verdict')).to_contain_text('Mismatch')
     page.goto(url);page.locator('.hero-brief a').last.tap();expect(page).to_have_url(url+'opsblaze/#demo')
     page.locator('label').filter(has=page.locator('#toy-missing')).tap();expect(page.locator('#toy-missing')).to_be_checked();expect(page.locator('#ops-player')).to_have_attribute('data-compare','on')
     page.locator('[data-ops-stage="2"]').tap();expect(page.locator('#ops-stage-heading')).to_have_text('P13 · Abstained');expect(page.locator('#ops-stage-text')).to_contain_text('No ranked root')
     page.locator('label').filter(has=page.locator('#toy-missing')).tap();expect(page.locator('#toy-missing')).not_to_be_checked();expect(page.locator('#ops-stage-heading')).to_have_text('P06 · Ranked origin');expect(page.locator('#ops-stage-text')).to_contain_text('prom-app-target')
     for w in [320,390]:
      page.set_viewport_size({'width':w,'height':844});page.goto(url);expect(page.locator('.hero-brief a')).to_have_count(2)
      assert page.locator('.hero-brief a').evaluate_all('els=>els.every(e=>e.getBoundingClientRect().height>=44)')
      page.goto(url+'repolens/#demo');assert page.locator('.contract-choice').evaluate('e=>e.getBoundingClientRect().height>=44')
      page.goto(url+'opsblaze/#demo');assert page.locator('.ops-case-mode label').evaluate('e=>e.getBoundingClientRect().height>=44')
     record(browser,'emulated touch: native taps on both project entries and interactive demos; not physical devices')
     t.close()
 for http in servers:http.shutdown()
(OUT/'results.json').write_text(json.dumps(rows,indent=2))
print(json.dumps({'checks':len(rows),'failures':0}))
