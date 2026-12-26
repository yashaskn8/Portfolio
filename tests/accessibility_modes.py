"""Targeted browser stress checks, not full WCAG conformance or actual browser zoom."""
import json, os, threading, tempfile
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
ROOT=Path(__file__).resolve().parents[1]
ROUTES=['','repolens/','opsblaze/','writing/','evidence/','profile/','privacy/','accessibility/','404.html']
VIEWPORTS=[(320,844),(390,844),(844,390),(1440,900)]
SPACING='*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-block-end:2em!important}'
FONTS='html{font-size:200%!important}'
rows=[]; errors=[]
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):
  self.send_header("Cache-Control","no-store");super().end_headers()
with tempfile.TemporaryDirectory() as tmp:
 Path(tmp,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=tmp));threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/Portfolio/'
 with sync_playwright() as p:
  for name in os.environ.get('BROWSERS','chromium,firefox,webkit').split(','):
   override=os.environ.get(name.upper()+'_EXECUTABLE')
   kwargs={'executable_path':override} if override else {}
   if name=='chromium' and override:kwargs={'executable_path':os.environ['CHROMIUM_EXECUTABLE'],'args':['--no-sandbox','--disable-dev-shm-usage']}
   with getattr(p,name).launch(**kwargs) as b:
    page=b.new_page(reduced_motion='reduce')
    for width,height in VIEWPORTS:
     page.set_viewport_size({'width':width,'height':height})
     for route in ROUTES:
      for mode,css in [('spacing',SPACING),('font_size_override',FONTS)]:
       page.goto(url+route);before_font=page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
       page.add_style_tag(content=css+'main>.section,main .note{content-visibility:visible!important}')
       m=page.evaluate("""()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,font:parseFloat(getComputedStyle(document.documentElement).fontSize),motion:matchMedia('(prefers-reduced-motion: reduce)').matches,scrollBehavior:getComputedStyle(document.documentElement).scrollBehavior,code:[...document.querySelectorAll('#demo pre,#recount-command')].map(e=>({width:e.clientWidth,scroll:e.scrollWidth})),headings:[...document.querySelectorAll('h1,h2,h3')].map(e=>{let r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().right}).filter(x=>x>innerWidth+1)})""")
       ok=m['scroll']<=width+1 and not m['headings'] and m['motion'] and m['scrollBehavior']=='auto' and all(v['scroll']<=v['width']+1 for v in m['code'])
       if mode=='font_size_override':ok=ok and m['font']>=before_font*1.99
       row=dict(browser=name,height=height,route=route,mode=mode,**m,result='pass' if ok else 'fail')
       rows.append(row)
       if not ok:errors.append(row)
    # Keyboard traversal starts at the skip link, checks viewport visibility and
    # visible outline throughout the focus order. A full AT/zoom audit is separate.
    page.set_viewport_size({'width':320,'height':844})
    for route in ROUTES:
     page.goto(url+route);seen=[];finished=False;reverse_ok=False;settled=[]
     page.evaluate("window.__focusProbe={ids:new WeakMap(),next:0}")
     def focus_state():
      return page.evaluate("""()=>{let e=document.activeElement,r=e.getBoundingClientRect(),s=getComputedStyle(e),m=window.__focusProbe;if(!m.ids.has(e))m.ids.set(e,++m.next);return{key:m.ids.get(e),tag:e.tagName,id:e.id||'',href:e.getAttribute('href'),rect:[r.left,r.top,r.right,r.bottom],last:e===document.querySelector('footer a:last-of-type'),skip:e.classList.contains('skip'),copy:e.hasAttribute('data-copy'),visible:r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth,focus:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0}}""")
     for i in range(180):
      page.keyboard.press('Tab')
      if route=='repolens/' and page.evaluate("document.activeElement!==document.body"):
       stable=page.evaluate("()=>!CSS.supports('content-visibility','auto')||[...document.querySelectorAll('main>.section')].every(e=>getComputedStyle(e).contentVisibility==='visible')")
       if not stable:errors.append({'browser':name,'route':route,'mode':'keyboard','reason':'keyboard focus did not stabilize sections'})
      x=focus_state()
      if x['tag']=='BODY':break
      # Native focus scrolling can settle asynchronously across browser engines.
      # Do not scroll programmatically or forgive persistent invisibility.
      if not x['visible'] and x['focus']:
       initial=x
       try:
        page.wait_for_function("()=>{let e=document.activeElement,r=e.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth}",timeout=500)
       except PlaywrightTimeoutError:
        pass
       x=focus_state()
       if x['key']==initial['key'] and x['visible']:
        settled.append({'initial':initial,'final':x,'max_wait_ms':500})
       elif x['key']!=initial['key']:
        # Never accept a different control as the original focus stop.
        x=initial
      if any(y['key']==x['key'] for y in seen):break
      seen.append(x)
      if len(seen)==2:
       page.keyboard.press('Shift+Tab');reverse=focus_state()
       reverse_ok=reverse['key']==seen[0]['key'] and reverse['visible'] and reverse['focus']
       page.keyboard.press('Tab');reverse_ok=reverse_ok and focus_state()['key']==x['key']
      # End on the known last document tab stop, not the browser's differing chrome/wrap behavior.
      if x['last']:finished=True;break
     reduced=page.evaluate("""()=>matchMedia('(prefers-reduced-motion: reduce)').matches && [...document.querySelectorAll('body *')].every(e=>{let s=getComputedStyle(e);return s.animationName==='none'&&s.transitionDuration.split(',').every(v=>parseFloat(v)===0)})""")
     required={'theme'}
     if route=='':required.update(['section-motion','atlas-step'])
     if route=='repolens/':required.update(['toy-input','toy-operator','toy-contract','repo-tour-toggle','repo-tour-reset'])
     if route=='opsblaze/':required.update(['toy-missing','filter','ops-scrub'])
     if route=='evidence/':required.update(['search','search-clear'])
     reduced=reduced and page.evaluate("()=>document.getAnimations().every(a=>a.playState!=='running')")
     visited={x['id'] for x in seen}
     copy_ok=route not in ('repolens/','opsblaze/') or any(x['copy'] for x in seen)
     ok=finished and bool(seen) and seen[0]['skip'] and required<=visited and copy_ok and reverse_ok and reduced and all(x['visible'] and x['focus'] for x in seen)
     row=dict(browser=name,route=route,mode='keyboard',controls=len(seen),reached_footer=finished,required_controls_seen=required<=visited and copy_ok,reverse_ok=reverse_ok,reduced_motion=reduced,result='pass' if ok else 'fail',native_scroll_settled=settled,failures=[x for x in seen if not(x['visible'] and x['focus'])])
     rows.append(row)
     if not ok:errors.append(row)
 server.shutdown()
print(json.dumps({'cases':rows,'errors':errors,'scope':'Text spacing and CSS root font-size 200% approximation, reduced-motion preference, keyboard focus geometry; not browser zoom, manual screen reader or full WCAG conformance'},indent=2))
if errors:raise SystemExit(1)
