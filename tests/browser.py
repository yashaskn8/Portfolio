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
RECOUNT_COMMAND='python recount_published_ranks.py TITAN_OMEGA_IX_FRESH_EVALUATION_RESULTS.json TITAN_OMEGA_IX_FRESH_EVALUATION_MANIFEST.json'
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
   print(f"Qualifying browser: {name}",file=sys.stderr,flush=True)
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
      if route=='':
       art=page.locator('.hero-art img')
       expect(art).to_be_visible();assert art.evaluate('(e)=>e.complete&&e.naturalWidth>0'),(name,width,'hero image unavailable')
       actual=art.evaluate('(e)=>e.currentSrc')
       assert any(actual.endswith('/hero-sculpture-'+str(v)+'.webp') for v in (480,960,1280)),actual

      # Audit the entire DOM even where production rendering defers offscreen sections.
      page.add_style_tag(content='main>.section,main .note{content-visibility:visible!important}')
      assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),(name,width,route,'page overflow')
      if route in ('opsblaze/','repolens/'):
       selector='#benchmarks .table-scroll' if route=='opsblaze/' else '#toy-reference'
       region=page.locator(selector)
       assert region.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'),(name,width,route,'unnecessary table horizontal scroll')
       if route=='opsblaze/':
        expect(region.locator('thead th[scope=col]')).to_have_count(2)
        expect(region.locator('tbody th[scope=row]')).to_have_count(7)
        assert region.locator('.count').all_text_contents()==['9/43','7/43','22/43','33/43','0/9','0/1','150/150']
        assert region.locator('.measurement-percent').all_text_contents()==['20.9%','16.3%','51.2%','76.7%','0.0%','0.0%','100.0%']
        expect(region.locator('.measurement-source a')).to_have_count(7)
        assert region.evaluate('(e)=>[...e.querySelectorAll(".measurement-source a")].every(a=>{const r=a.getBoundingClientRect(),b=e.getBoundingClientRect();return r.left>=b.left-1&&r.right<=b.right+1})')
        expect(region.locator('.bar')).to_have_count(4)
        command=page.locator('#recount-command')
        assert command.locator('code').text_content()==RECOUNT_COMMAND
        assert command.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'),(name,width,'command overflow')
        assert command.locator('code').evaluate('(e)=>{const r=document.createRange();r.selectNodeContents(e);return r.toString()}')==RECOUNT_COMMAND
        if width in (320,390):
         for scope,num in [('ranking',6),('integration',1),('all',7)]:
          page.locator('#filter').select_option(scope);expect(region.locator('tbody tr:visible')).to_have_count(num)
       else:
        expect(region.locator('tbody th[scope=row]')).to_have_count(4)
      results.append({'browser':name,'width':width,'route':route,'result':'pass'})
    page.goto(url);page.keyboard.press('Tab');expect(page.locator('.skip')).to_be_focused()
    page.locator('#theme').click();theme=page.evaluate('document.documentElement.dataset.theme')
    assert theme in ('light','dark');page.reload();assert page.evaluate('document.documentElement.dataset.theme')==theme
    # A real same-origin peer tab must reflect the saved preference without reload.
    shared=browser.new_context(color_scheme='light')
    first=shared.new_page();peer=shared.new_page();first.goto(url);peer.goto(url+'opsblaze/')
    expect(first.locator('#theme')).to_have_attribute('aria-label','Switch to dark mode')
    expect(peer.locator('#theme')).to_have_attribute('aria-label','Switch to dark mode')
    first.locator('#theme').click()
    expect(peer.locator('html')).to_have_attribute('data-theme','dark');expect(peer.locator('#theme')).to_have_attribute('aria-label','Switch to light mode')
    peer.locator('#theme').click()
    expect(first.locator('html')).to_have_attribute('data-theme','light');expect(first.locator('#theme')).to_have_attribute('aria-label','Switch to dark mode')
    first.locator('#theme').click();expect(peer.locator('html')).to_have_attribute('data-theme','dark')
    peer.evaluate("window.__unrelatedStorageSeen=false;window.addEventListener('storage',e=>{if(e.key==='unrelated-test-key'){window.__unrelatedStorageSeen=true}})")
    first.evaluate("localStorage.setItem('unrelated-test-key','light')")
    peer.wait_for_function("window.__unrelatedStorageSeen===true")
    expect(peer.locator('html')).to_have_attribute('data-theme','dark')
    first.evaluate("localStorage.removeItem('portfolio-theme')")
    expect(peer.locator('html')).not_to_have_attribute('data-theme','dark');expect(peer.locator('#theme')).to_have_attribute('aria-label','Switch to dark mode')
    shared.close()
    blocked=browser.new_context(color_scheme='light')
    blocked.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('simulated blocked storage')},configurable:true})")
    bp=blocked.new_page();bp.goto(url);bp.locator('#theme').click();expect(bp.locator('html')).to_have_attribute('data-theme','dark');expect(bp.locator('#theme')).to_have_attribute('aria-label','Switch to light mode');bp.locator('#theme').click();expect(bp.locator('html')).to_have_attribute('data-theme','light');blocked.close()
    page.goto(url+'repolens/');page.locator('.case-actions .button.primary').focus();page.keyboard.press('Enter');assert page.url.endswith('#demo')
    disclosure=page.locator('details').first; summary=disclosure.locator('summary')
    try:
     expect(disclosure).not_to_have_attribute('open','')
     summary.click();expect(disclosure).to_have_attribute('open','')
    except Exception:
     print(f'Native disclosure failed in {name}: {summary.bounding_box()}',file=sys.stderr,flush=True)
     raise
    summary.focus();page.keyboard.press('Enter');expect(disclosure).not_to_have_attribute('open','');page.keyboard.press('Enter');expect(disclosure).to_have_attribute('open','')
    # Explicit literal reference values; do not derive expectations with the UI algorithm.
    # Four fixed inputs x two operators x two presentation states = 16 UI configurations.
    # These are checks of the portfolio teaching interaction, not engine test cases.
    cases=[
     ('odd','floor','//','2','2.5','Mismatch'),
     ('odd','true','/','2.5','2.5','Agrees on this input'),
     ('even','floor','//','3','3','Agrees on this input'),
     ('even','true','/','3','3','Agrees on this input'),
     ('negative','floor','//','-3','-2.5','Mismatch'),
     ('negative','true','/','-2.5','-2.5','Agrees on this input'),
     ('zero','floor','//','0','0','Agrees on this input'),
     ('zero','true','/','0','0','Agrees on this input'),
    ]
    toy_states=0
    for pair,operator,symbol,observed,expected,known in cases:
     page.locator('#toy-input').select_option(pair)
     page.locator('#toy-operator').select_option(operator)
     for withheld in (False,True):
      page.locator('#toy-contract').set_checked(withheld)
      expect(page.locator('#toy-operator-code')).to_have_text(symbol)
      expect(page.locator('#toy-observed')).to_have_text(observed)
      expect(page.locator('#toy-expected')).to_have_text('Not provided' if withheld else expected)
      expect(page.locator('#toy-verdict')).to_have_text('Unknown' if withheld else known)
      if withheld:
       expect(page.locator('#toy-reference')).not_to_be_visible()
       expect(page.locator('#toy-output')).to_contain_text('without a behavior contract')
      else:
       expect(page.locator('#toy-reference')).to_be_visible()
       expect(page.locator('#toy-output')).to_contain_text('Mismatch' if known=='Mismatch' else 'Agrees on this input; no universal proof')
      toy_states+=1
     # Restore contract each time: no state leakage across subsequent operator/input.
     page.locator('#toy-contract').uncheck()
     expect(page.locator('#toy-expected')).to_have_text(expected)
     expect(page.locator('#toy-verdict')).to_have_text(known)
     expect(page.locator('#toy-reference')).to_be_visible()
    assert toy_states==16
    page.locator('nav[aria-label="Case study sections"] a[href="#architecture"]').click();assert page.url.endswith('#architecture')
    page.locator('nav[aria-label="Case study sections"] a[href="#overview"]').click();assert page.url.endswith('#overview')
    page.goto(url+'opsblaze/');expect(page.locator('#toy-observation')).to_be_visible();expect(page.locator('#filter-status')).to_have_text('7 measurements shown')
    page.locator('#toy-missing').check();expect(page.locator('#toy-output')).to_contain_text('Dependency observation missing');expect(page.locator('#toy-observation')).not_to_be_visible();assert 'database connection error' not in page.locator('#demo pre').inner_text()
    page.locator('#toy-missing').uncheck();expect(page.locator('#toy-observation')).to_be_visible()
    page.set_viewport_size({'width':390,'height':844})
    for fragment in ('workflow-controls','benchmark-insights','reproducibility'):
     page.locator(f'.case-index a[href="#{fragment}"]').click();assert page.url.endswith('#'+fragment)
     assert page.locator('#'+fragment+' h2').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight}'),(name,fragment,'heading outside viewport')
    page.set_viewport_size({'width':1440,'height':900})
    page.locator('nav[aria-label="Case study sections"] a[href="#benchmarks"]').click();assert page.url.endswith('#benchmarks')
    page.locator('#filter').select_option('integration');expect(page.locator('tbody tr:visible')).to_have_count(1);expect(page.locator('#filter-status')).to_have_text('1 measurement shown')
    page.locator('#filter').select_option('ranking');expect(page.locator('tbody tr:visible')).to_have_count(6)
    page.locator('#filter').select_option('all');expect(page.locator('tbody tr:visible')).to_have_count(7)
    expect(page.locator('#benchmarks tbody tr',has_text='Incumbent top-1').locator('.measurement-source')).to_have_text('Published aggregate')
    page.locator('nav[aria-label="Case study sections"] a[href="#reproducibility"]').click();assert page.url.endswith('#reproducibility');expect(page.locator('#reproducibility')).to_contain_text('supplied incident/injection time');expect(page.locator('#reproducibility a[href*="a38ff19d79e7851984c0505900c34e638d835c39"]')).to_be_visible()
    # Normal cross-document history traversal: compare derived views with actual restored controls,
    # not an assumption that every browser persists form state.
    history=browser.new_context(viewport={'width':390,'height':844})
    hp=history.new_page()
    hp.goto(url+'repolens/');hp.locator('#toy-input').select_option('negative');hp.locator('#toy-operator').select_option('true')
    try:
     hp.locator('#toy-contract').check();expect(hp.locator('#toy-contract')).to_be_checked()
    except Exception:
     probe=hp.locator('#toy-contract').evaluate('''e=>{const r=e.getBoundingClientRect(),hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return{checked:e.checked,rect:[r.x,r.y,r.width,r.height],viewport:[innerWidth,innerHeight],scroll:scrollY,hit:hit?.tagName,hitId:hit?.id,hitLabel:hit?.closest('label')?.textContent}}''')
     print(f'Native contract checkbox failed in {name}: {probe}',file=sys.stderr,flush=True);raise
    expect(hp.locator('#toy-verdict')).to_have_text('Unknown');expect(hp.locator('#toy-observed')).to_have_text('-2.5')
    hp.goto(url+'opsblaze/');hp.locator('#toy-missing').check();expect(hp.locator('#toy-observation')).not_to_be_visible()
    hp.go_back(wait_until='load')
    expected_values={'odd':('2','2.5'),'even':('3','3'),'negative':('-3','-2.5'),'zero':('0','0')}
    key=hp.locator('#toy-input').input_value();op=hp.locator('#toy-operator').input_value();withheld=hp.locator('#toy-contract').is_checked()
    floor,mean=expected_values[key];observed=floor if op=='floor' else mean
    expect(hp.locator('#toy-observed')).to_have_text(observed);expect(hp.locator('#toy-operator-code')).to_have_text('//' if op=='floor' else '/')
    expect(hp.locator('#toy-expected')).to_have_text('Not provided' if withheld else mean)
    expect(hp.locator('#toy-verdict')).to_have_text('Unknown' if withheld else 'Agrees on this input' if observed==mean else 'Mismatch')
    if withheld:expect(hp.locator('#toy-reference')).not_to_be_visible();expect(hp.locator('#toy-output')).to_contain_text('without a behavior contract')
    else:expect(hp.locator('#toy-reference')).to_be_visible()
    repo_history_state={'input':key,'operator':op,'withheld':withheld,'observed':observed}
    hp.go_forward(wait_until='load');hidden=hp.locator('#toy-missing').is_checked()
    if hidden:
     expect(hp.locator('#toy-observation')).not_to_be_visible();expect(hp.locator('#toy-output')).to_contain_text('Dependency observation missing')
    else:
     expect(hp.locator('#toy-observation')).to_be_visible();expect(hp.locator('#toy-output')).to_contain_text('Database error precedes')
    hp.goto(url);hp.go_back(wait_until='load');hidden_back=hp.locator('#toy-missing').is_checked()
    if hidden_back:expect(hp.locator('#toy-observation')).not_to_be_visible();expect(hp.locator('#toy-output')).to_contain_text('Dependency observation missing')
    else:expect(hp.locator('#toy-observation')).to_be_visible();expect(hp.locator('#toy-output')).to_contain_text('Database error precedes')
    history.close()
    native_checkbox=browser.new_context(viewport={'width':390,'height':844});native_page=native_checkbox.new_page();native_page.goto(url+'repolens/')
    native_page.locator('.contract-choice span').click();expect(native_page.locator('#toy-contract')).to_be_checked();expect(native_page.locator('#toy-verdict')).to_have_text('Unknown')
    native_page.locator('#toy-contract').focus();native_page.keyboard.press('Space');expect(native_page.locator('#toy-contract')).not_to_be_checked();expect(native_page.locator('#toy-verdict')).to_have_text('Mismatch');native_checkbox.close()
    page.goto(url+'evidence/');expect(page.locator('#claim-register .competency-row')).to_have_count(5)
    expect(page.locator('#claim-public-ui')).to_contain_text('16 finite UI configurations')
    ev=page.request.get(url+'evidence.json');assert ev.ok
    manifest=ev.json();assert next(r for r in manifest['opsblaze']['measurements'] if r['metric']=='Incumbent top-1')['commit'] is None
    assert manifest['repolens']['public_illustration']['prior_qualification_run'].endswith('/51680318679')
    expect(page.locator('#source-map tbody tr')).to_have_count(5);page.locator('#search').fill('localization');expect(page.locator('#search-results li:visible')).to_have_count(2)
    page.locator('#search').fill('not-a-real-term');expect(page.locator('#search-status')).to_contain_text('0 results. Try fewer')
    page.locator('#search').fill('SELECTION    tool');expect(page.locator('#search-results li:visible')).to_have_count(1);expect(page.locator('#search-status')).to_have_text('1 result')
    page.locator('#search-results li:visible a').click();assert page.url.endswith('profile/#competencies');expect(page.locator('.competency-row')).to_have_count(6)
    page.goto(url+'evidence/');expect(page.locator('#search-status')).to_have_text('18 results')
    page.locator('#search').fill('telemetry PostgreSQL');expect(page.locator('#search-results li:visible')).to_have_count(1)
    page.locator('#search').fill('functional   correctness');expect(page.locator('#search-results li:visible')).to_have_count(2)
    assert set(page.locator('#search-results li:visible a').evaluate_all('(xs)=>xs.map(a=>a.getAttribute("href"))'))=={'/Portfolio/repolens/','/Portfolio/writing/#note-1'}
    page.locator('#search').fill('recount');expect(page.locator('#search-results li:visible a')).to_have_attribute('href','/Portfolio/opsblaze/#reproducibility')
    page.locator('#search-clear').focus();page.keyboard.press('Enter');expect(page.locator('#search')).to_be_focused();expect(page.locator('#search-status')).to_have_text('18 results');expect(page.locator('#search-results li:visible')).to_have_count(18)
    for query,path,heading in [('authorship','evidence/#claim-register','Claims and evidence boundaries'),('source map','evidence/#source-map','Public architecture source map'),('privacy','privacy/','Privacy'),('accessibility','accessibility/','Accessibility')]:
     page.goto(url+'evidence/')
     page.locator('#search').fill(query)
     expect(page.locator('#search-results li:visible')).to_have_count(1)
     expect(page.locator('#search-results li:visible a')).to_have_attribute('href','/Portfolio/'+path)
     page.locator('#search-results li:visible a').click()
     assert page.url.endswith(path)
     expect(page.get_by_role('heading',name=heading,exact=True)).to_be_visible()

    page.goto(url);focus_link=page.locator('#focus a[href="/Portfolio/profile/#competencies"]')
    try:
     focus_link.click();expect(page).to_have_url(url+'profile/#competencies')
    except Exception:
     print(f'Native home competency navigation failed in {name}: actual URL {page.url}',file=sys.stderr,flush=True);raise
    expect(page.locator('#competencies')).to_contain_text('Not demonstrated')
    for query in ('runtime agent','model integration','planning','memory','context','trajectory','learning goals'):
     page.goto(url+'evidence/');page.locator('#search').fill(query)
     expect(page.locator('#search-results li:visible')).to_have_count(1)
     expect(page.locator('#search-results li:visible a')).to_have_attribute('href','/Portfolio/profile/#competencies')
    page.locator('#search-results li:visible a').click();assert page.url.endswith('profile/#competencies')
    expect(page.locator('#competencies .competency-row').last).to_contain_text('Not demonstrated')
    assert page.locator('#transferable-patterns').bounding_box()['y'] < page.locator('#agentic-gaps').bounding_box()['y']
    page.locator('a[href="#agentic-gaps"]').click();assert page.url.endswith('#agentic-gaps')
    expect(page.locator('#agentic-gaps')).to_be_visible()
    page.locator('#competencies a[href="/Portfolio/repolens/#proposal-vs-proof"]').click();assert page.url.endswith('repolens/#proposal-vs-proof');expect(page.locator('#proposal-vs-proof')).to_be_visible()
    page.goto(url+'profile/#competencies');page.locator('#competencies a[href="/Portfolio/opsblaze/#workflow-controls"]').click();assert page.url.endswith('opsblaze/#workflow-controls');expect(page.locator('#workflow-controls')).to_contain_text('historical test specifications using stub activities')

    page.goto(url);page.locator('#focus a[href="/Portfolio/repolens/#demo"]').click();assert page.url.endswith('repolens/#demo');expect(page.locator('#demo')).to_be_visible()
    page.goto(url+'profile/');expect(page.locator('#contact a',has_text='Connect on LinkedIn')).to_have_attribute('href','https://www.linkedin.com/in/yashas-kn-13b6672a1');assert page.locator('#review-path').bounding_box()['y'] < page.locator('#competencies').bounding_box()['y'];page.locator('#review-path a[href="/Portfolio/opsblaze/#benchmark-insights"]').click();assert page.url.endswith('opsblaze/#benchmark-insights');expect(page.locator('#benchmark-insights')).to_be_visible()
    page.set_viewport_size({'width':390,'height':844});page.goto(url)
    expect(page.locator('.hero-main h1')).to_have_text('Yashas K N.')
    expect(page.locator('.hero-brief')).to_contain_text('OpsBlaze')
    for el in page.locator('.hero-brief h2').all():
     box=el.bounding_box();assert box and box['y']+box['height']<=844,(name,'project heading below first fold',box)
    page.locator('.hero-brief a').first.click();assert page.url.endswith('repolens/#demo');expect(page.locator('h1')).to_have_text('RepoLens');expect(page.locator('#demo')).to_be_visible()
    if name=='chromium':
     context.grant_permissions(['clipboard-read','clipboard-write'],origin=url.split('/Portfolio/')[0])
     page.goto(url+'opsblaze/');page.locator('#toy-missing').check();page.locator('[data-copy]').click();expect(page.locator('.copy-status')).to_have_text('Copied.')
     assert 'database connection error' not in page.evaluate('navigator.clipboard.readText()')
     page.locator('#toy-missing').focus();page.keyboard.press('Space');expect(page.locator('.copy-status')).to_have_text('');assert 'database connection error' not in page.evaluate('navigator.clipboard.readText()');page.locator('[data-copy]').click();expect(page.locator('.copy-status')).to_have_text('Copied.')
     assert 'database connection error' in page.evaluate('navigator.clipboard.readText()')
     page.goto(url+'repolens/');page.locator('[data-copy]').focus();page.keyboard.press('Enter');expect(page.locator('.copy-status')).to_have_text('Copied.')
     assert '// 2' in page.evaluate('navigator.clipboard.readText()')
     page.locator('#toy-operator').select_option('true');expect(page.locator('.copy-status')).to_have_text('');assert '// 2' in page.evaluate('navigator.clipboard.readText()')
     page.locator('[data-copy]').click();expect(page.locator('.copy-status')).to_have_text('Copied.');assert ' / 2' in page.evaluate('navigator.clipboard.readText()') and '// 2' not in page.evaluate('navigator.clipboard.readText()')
    # Controlled local API stub tests delayed resolution and rejection, not clipboard permission behavior.
    simulated=browser.new_context()
    simulated.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>new Promise((resolve,reject)=>{window.finishCopy=resolve;window.failCopy=reject})},configurable:true});Object.defineProperty(window,'matchMedia',{value:()=>{throw new Error('simulated unavailable preference API')},configurable:true});""")
    sp=simulated.new_page();sp.goto(url+'evidence/');expect(sp.locator('#theme')).not_to_be_visible();sp.locator('#search').fill('recount');expect(sp.locator('#search-status')).to_have_text('1 result')
    sp.goto(url+'repolens/');sp.locator('[data-copy]').click();sp.locator('#toy-operator').select_option('true')
    sp.evaluate('async()=>{window.finishCopy();await Promise.resolve()}');expect(sp.locator('.copy-status')).to_have_text('')
    sp.locator('[data-copy]').click();sp.evaluate('async()=>{window.failCopy(new Error("simulated rejection"));await Promise.resolve()}');expect(sp.locator('.copy-status')).to_have_text('Clipboard unavailable; select the text and copy.')
    simulated.close()
    # The editorial notes index uses real native fragments, including after offscreen rendering.
    for width in (320,1440):
     page.set_viewport_size({'width':width,'height':844 if width==320 else 900})
     for i in range(1,5):
      page.goto(url+'writing/'); item=page.locator(f'#notes-contents a[href="#note-{i}"]');item.focus();page.keyboard.press('Enter')
      assert page.url.endswith(f'writing/#note-{i}'),(name,width,i,page.url)
      expect(page.locator(f'#note-{i} .note-figure')).to_be_visible()
      back=page.locator(f'#note-{i} + .note-return a');back.focus();page.keyboard.press('Enter');assert page.url.endswith('writing/#notes-contents')
      assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    # Contextual evidence bridges are real links to the correct article-specific evidence.
    note_paths=[('repolens/#demo','repolens/#evaluation'),('opsblaze/#benchmarks','opsblaze/#benchmark-insights'),('opsblaze/#reproducibility','evidence/#claim-register'),('opsblaze/#demo','opsblaze/#workflow-controls')]
    page.set_viewport_size({'width':320,'height':844});note_links=0
    for i,paths in enumerate(note_paths,1):
     for path in paths:
      page.goto(url+'writing/#note-'+str(i))
      assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
      anchor=page.locator(f'#note-{i} .note-evidence a[href="/Portfolio/{path}"]')
      expect(anchor).to_have_count(1)
      anchor.focus();page.keyboard.press('Enter')
      expect(page.locator('#'+path.split('#')[1])).to_be_visible()
      assert page.url.endswith(path),(name,i,path,page.url)
      note_links+=1
    assert note_links==8
    # Native return to the section index with keyboard and pointer on long mobile cases.
    section_returns=0
    for width in (320,390):
     page.set_viewport_size({'width':width,'height':844})
     for route in ('repolens/','opsblaze/'):
      page.goto(url+route+'#limitations')
      target=page.locator('#case-sections');back=page.locator('#limitations a[href="#case-sections"]')
      back.focus();page.keyboard.press('Enter')
      assert page.url.endswith('#case-sections')
      expect(target).to_be_focused()
      assert target.evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.top<innerHeight}')
      page.keyboard.press('Tab');expect(target.locator('a').first).to_be_focused()
      page.goto(url+route+'#limitations');back.click()
      assert page.url.endswith('#case-sections')
      assert target.evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.top<innerHeight}')
      section_returns+=1
    assert section_returns==4
    # V3 meaningful signature interactions: native atlas, actual toy state, controlled timer.
    page.set_viewport_size({'width':390,'height':844});page.goto(url)
    expect(page.locator('.atlas-figure-program')).to_be_visible();expect(page.locator('.atlas-figure-runtime')).not_to_be_visible()
    page.locator('label[for="atlas-runtime"]').click();expect(page.locator('.atlas-figure-runtime')).to_be_visible();expect(page.locator('.atlas-figure-program')).not_to_be_visible()
    expect(page.locator('.atlas-figure-runtime a')).to_have_attribute('href','/Portfolio/opsblaze/#demo')
    page.locator('#atlas-runtime').focus();page.keyboard.press('ArrowLeft');expect(page.locator('.atlas-figure-program')).to_be_visible()
    assert page.locator('.atlas-figure-program').evaluate('(e)=>getComputedStyle(e).animationName')=='none'
    page.goto(url+'repolens/#demo');expect(page.locator('#repo-studio')).to_be_visible()
    page.locator('#toy-input').select_option('negative');page.locator('#toy-operator').select_option('true')
    page.locator('input[name="repo-stage"][value="operator"]').check();expect(page.locator('#repo-stage-description')).to_contain_text('-2.5')
    page.locator('#toy-contract').check();page.locator('input[name="repo-stage"][value="compare"]').check()
    expect(page.locator('#repo-stage-description')).to_contain_text('Unknown')
    page.locator('input[name="repo-stage"][value="compare"]').focus();page.keyboard.press('ArrowLeft')
    expect(page.locator('#repo-stage-title')).to_have_text('Establish expected behavior')
    expect(page.locator('#repo-stage-description')).to_contain_text('Contract withheld')
    page.goto(url+'opsblaze/#demo');expect(page.locator('#ops-player')).to_be_visible();expect(page.locator('#ops-play')).to_have_text('Play')
    page.locator('#ops-next').click();expect(page.locator('#ops-stage-heading')).to_have_text('Dependency · connection error')
    page.locator('#toy-missing').check();expect(page.locator('#ops-stage-heading')).to_have_text('Dependency observation withheld')
    page.locator('[data-ops-stage="3"]').click();expect(page.locator('#ops-stage-text')).to_contain_text('origin unresolved')
    page.locator('#ops-reset').click();expect(page.locator('#ops-stage-counter')).to_have_text('SIGNAL 01 / 04')
    page.locator('#ops-play').click();expect(page.locator('#ops-play')).to_have_text('Pause')
    expect(page.locator('#ops-stage-counter')).to_have_text('SIGNAL 02 / 04',timeout=3500)
    page.locator('#ops-play').click();expect(page.locator('#ops-play')).to_have_text('Play')
    paused=page.locator('#ops-stage-counter').inner_text();page.wait_for_timeout(2200);expect(page.locator('#ops-stage-counter')).to_have_text(paused)
    page.locator('#ops-reset').focus();page.keyboard.press('Enter');expect(page.locator('#ops-stage-counter')).to_have_text('SIGNAL 01 / 04')
    results.append({'browser':name,'interactions':'theme persistence, skip link, details, 16 toy UI configurations and contract restoration, missing evidence, section anchors, filters, search, mobile project navigation, Chromium clipboard','toy_ui_configurations':toy_states,'curated_topics':18,'new_search_destinations_verified':4,'agentic_gap_queries_verified':7,'transferable_before_gap':True,'review_path_before_competencies':True,'mobile_direct_demo':True,'responsive_tables_checked':len(WIDTHS)*2,'copy_race_and_denial_stub':True,'search_resilience':True,'nojs_routes_checked':4,'cross_tab_theme_and_storage_fallback':True,'repo_history_state':repo_history_state,'ops_history_state':{'forward_hidden':hidden,'back_hidden':hidden_back},'note_evidence_destinations_verified':note_links,'case_section_returns_verified':section_returns,'v3_atlas_modes':2,'v3_repo_studio_verified':True,'v3_ops_playback_verified':True,'premium_responsive_art_verified':True,'integrated_workbenches_verified':True,'result':'pass'})
    if os.environ.get('AXE_JS'):
     for route in ROUTES:
      for theme in ('light','dark'):
       page.goto(url+route)
       if page.evaluate('document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")')!=theme:page.locator('#theme').click()
       page.add_style_tag(content='main>.section,main .note{content-visibility:visible!important}')
       page.add_script_tag(path=os.environ['AXE_JS'])
       axe=page.evaluate("async()=>{const r=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {violations:r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)})),passes:r.passes.length}}")
       results.append({'browser':name,'route':route,'theme':theme,'axe':axe})
       if axe['violations']:errors.append(str((route,theme,axe['violations'])))
    if os.environ.get('SCREENSHOTS') and name=='chromium':
     out=Path(os.environ['SCREENSHOTS']);out.mkdir(parents=True,exist_ok=True)
     for route in ('','repolens/','opsblaze/','writing/'):
      for width in (390,1440):
       page.set_viewport_size({'width':width,'height':844 if width==390 else 900});page.goto(url+route);
       if route=='': page.locator('.hero-art img').evaluate('(e)=>e.decode()')
       page.add_style_tag(content='main>.section,main .note{content-visibility:visible!important}')
       if page.locator('#theme').get_attribute('aria-label')=='Switch to light mode':page.locator('#theme').click()
       page.screenshot(path=str(out/f'{route.strip("/") or "home"}-{width}.png'),full_page=True)
       page.locator('#theme').click();page.screenshot(path=str(out/f'{route.strip("/") or "home"}-{width}-dark.png'),full_page=True)
    nojs=browser.new_context(java_script_enabled=False)
    np=nojs.new_page();np.goto(url+'repolens/');expect(np.locator('h1')).to_have_text('RepoLens');nojs_detail=np.locator('details').first;nojs_summary=nojs_detail.locator('summary')
    try:
     expect(nojs_detail).not_to_have_attribute('open','');nojs_summary.click();expect(nojs_detail).to_have_attribute('open','')
    except Exception:
     print(f'No-JS native disclosure failed in {name}: {nojs_summary.bounding_box()}',file=sys.stderr,flush=True);raise
    nojs_summary.focus();np.keyboard.press('Enter');expect(nojs_detail).not_to_have_attribute('open','');np.keyboard.press('Enter');expect(nojs_detail).to_have_attribute('open','')
    assert not np.locator('#theme').is_visible()
    expect(np.locator('#toy-input')).not_to_be_visible();expect(np.locator('[data-copy]')).not_to_be_visible();expect(np.locator('#toy-reference tbody tr')).to_have_count(4);expect(np.locator('#toy-verdict')).to_have_text('Mismatch')
    assert 'fixed example is shown' in np.locator('#demo noscript').text_content()
    np.goto(url+'opsblaze/');expect(np.locator('#filter')).not_to_be_visible();expect(np.locator('#benchmarks tbody tr:visible')).to_have_count(7);expect(np.locator('#toy-observation')).to_be_visible();expect(np.locator('#toy-missing')).not_to_be_visible()
    assert 'All seven measurements' in np.locator('#benchmarks noscript').text_content()
    expect(np.locator('#recount-command')).to_be_visible();assert np.locator('#recount-command code').text_content()==RECOUNT_COMMAND
    np.locator('.case-index a[href="#benchmark-insights"]').click();assert np.url.endswith('#benchmark-insights')
    np.goto(url+'evidence/');expect(np.locator('#search-controls')).not_to_be_visible();expect(np.locator('#search-results li:visible')).to_have_count(18)
    for path in ('evidence/#claim-register','evidence/#source-map','privacy/','accessibility/'):
     expect(np.locator('#search-results a[href="/Portfolio/'+path+'"]')).to_be_visible()
    assert 'all topic links' in np.locator('#topic-search noscript').text_content()
    np.locator('#search-results a[href="/Portfolio/opsblaze/#reproducibility"]').click();assert np.url.endswith('opsblaze/#reproducibility')
    np.goto(url+'profile/#competencies');expect(np.locator('#competencies .competency-row').last).to_contain_text('Not demonstrated')
    expect(np.get_by_role('heading',name='Evidence still needed (learning goals, not completed work)')).to_be_visible()
    expect(np.locator('#competencies a[href="/Portfolio/repolens/#proposal-vs-proof"]')).to_be_visible()
    np.set_viewport_size({'width':320,'height':844});np.goto(url+'writing/#note-4')
    np.locator('#note-4 .note-evidence a[href="/Portfolio/opsblaze/#workflow-controls"]').click()
    assert np.url.endswith('opsblaze/#workflow-controls');expect(np.locator('#workflow-controls')).to_be_visible()
    nojs_section_returns=0
    for width in (320,390):
     np.set_viewport_size({'width':width,'height':844})
     for route in ('repolens/','opsblaze/'):
      np.goto(url+route+'#limitations');native_return=np.locator('#limitations a[href="#case-sections"]')
      native_return.focus();np.keyboard.press('Enter');assert np.url.endswith('#case-sections')
      expect(np.locator('#case-sections')).to_be_focused()
      assert np.locator('#case-sections').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.top<innerHeight}')
      np.keyboard.press('Tab');expect(np.locator('#case-sections a').first).to_be_focused()
      assert np.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
      np.goto(url+route+'#limitations');native_return.click();assert np.url.endswith('#case-sections')
      assert np.locator('#case-sections').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.top<innerHeight}')
      nojs_section_returns+=1
    assert nojs_section_returns==4
    next(row for row in results if row.get('browser')==name and 'interactions' in row)['case_section_returns_nojs_verified']=nojs_section_returns
    np.goto(url);expect(np.locator('.atlas-figure-program')).to_be_visible();np.locator('label[for="atlas-runtime"]').click();expect(np.locator('.atlas-figure-runtime')).to_be_visible()
    np.goto(url+'repolens/#demo');expect(np.locator('#repo-studio')).not_to_be_visible();expect(np.locator('#toy-reference')).to_be_visible()
    np.goto(url+'opsblaze/#demo');expect(np.locator('#ops-player')).not_to_be_visible();expect(np.locator('#toy-observation')).to_be_visible()
    next(row for row in results if row.get('browser')==name and 'interactions' in row)['v3_nojs_verified']=True
    nojs.close();context.close()
 server.shutdown()
report={'cases':results,'errors':errors}
print(json.dumps(report,indent=2))
if errors:sys.exit(1)
