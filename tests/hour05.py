"""Native paired visual/geometry check for the editorial overview presentation."""
import json,os,threading,tempfile
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]; BASE=Path(os.environ['HOUR05_BASELINE'])
OUT=Path(os.environ['HOUR05_OUT']);OUT.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def measure(page):
 return page.evaluate("""()=>{let s=document.querySelector('#overview'),h=s.querySelector('h2'),a=s.querySelector('a.button'),dl=s.querySelector('dl'),b=dl.getBoundingClientRect();return {heading:h.textContent,text:dl.innerText,cta:a.textContent,distance:a.getBoundingClientRect().bottom-h.getBoundingClientRect().top,section:s.getBoundingClientRect().height,width:b.width,overflow:document.documentElement.scrollWidth-innerWidth,cards:[...dl.children].map(c=>{let r=c.getBoundingClientRect(),x=getComputedStyle(c);return {left:r.left,width:r.width,height:r.height,padding:x.paddingInlineStart,border:x.borderLeftWidth,background:x.backgroundColor,inside:r.left>=b.left-1&&r.right<=b.right+1}})}}""")
rows=[]
with tempfile.TemporaryDirectory() as tmp:
 servers=[];urls=[]
 for role,dist in [('baseline',BASE),('candidate',ROOT/'dist')]:
  p=Path(tmp)/role;p.mkdir();(p/'Portfolio').symlink_to(dist,target_is_directory=True);s=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=p));threading.Thread(target=s.serve_forever,daemon=True).start();servers.append(s);urls.append(f'http://127.0.0.1:{s.server_port}/Portfolio/opsblaze/#overview')
 with sync_playwright() as pw:
  for engine in os.environ.get('BROWSERS','chromium,firefox,webkit').split(','):
   kw={'executable_path':os.environ[engine.upper()+'_EXECUTABLE']}
   if engine=='chromium':kw['args']=['--no-sandbox','--disable-dev-shm-usage']
   with getattr(pw,engine).launch(**kw) as browser:
    for scheme in ('light','dark'):
     for width in (320,390,768,1440,1920):
      pair=[]
      for role,u in zip(('baseline','candidate'),urls):
       page=browser.new_page(viewport={'width':width,'height':900 if width>=768 else 844},color_scheme=scheme,reduced_motion='reduce')
       page.goto(u);expect(page.locator('#overview')).to_be_visible();v=measure(page);assert v['overflow']<=1 and all(c['inside'] for c in v['cards']);pair.append(v)
       if engine=='chromium' and width in (390,1440):page.locator('#overview').screenshot(path=str(OUT/f'{role}-{scheme}-{width}.png'),animations='disabled')
       if role=='candidate':
        for c in v['cards']:assert c['padding']=='0px' and c['border']=='0px' and c['background']=='rgba(0, 0, 0, 0)'
        page.add_style_tag(content='html{font-size:200%!important}');z=measure(page);assert z['overflow']<=1 and all(c['inside'] for c in z['cards']);rows.append({'engine':engine,'scheme':scheme,'width':width,'root_css_200':True,'candidate':z})
        page.locator('#overview a.button').click();expect(page).to_have_url(u.replace('#overview','#architecture'))
       page.close()
      a,b=pair;assert a['text']==b['text'] and a['heading']==b['heading'] and a['cta']==b['cta']
      assert b['distance']<=a['distance']+2,(engine,scheme,width,a['distance'],b['distance'])
      rows.append({'engine':engine,'scheme':scheme,'width':width,'baseline':a,'candidate':b,'delta':a['distance']-b['distance']})
 for s in servers:s.shutdown();s.server_close()
(OUT/'results.json').write_text(json.dumps(rows,indent=2))
print('paired and CSS-root rows',len(rows))
