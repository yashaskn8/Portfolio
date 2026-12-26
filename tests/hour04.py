"""Paired browser regression for curated technical-topic search coverage."""
import json,os,threading,tempfile
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(os.environ['HOUR04_BASELINE']).resolve()
ROWS=[]
ops='/Portfolio/opsblaze/#benchmarks'
repo='/Portfolio/repolens/'
queries={
 'RCA':([], [ops]),
 'root cause':([], [ops]),
 'root-cause':([], [ops]),
 'root cause analysis':([], [ops]),
 'ROOT   CAUSE':([], [ops]),
 'fault localization':([], [repo]),
 'benchmark dashboard':([], [ops]),
 'benchmark':(['/Portfolio/opsblaze/'], ['/Portfolio/opsblaze/',ops]),
 'localization':([repo,'/Portfolio/writing/#note-1'],[repo,'/Portfolio/writing/#note-1']),
 'not-a-real-term':([],[]),
 'open source':(['/Portfolio/profile/#open-source'],['/Portfolio/profile/#open-source']),
 'recount':(['/Portfolio/opsblaze/#reproducibility'],['/Portfolio/opsblaze/#reproducibility'])
}
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
 servers=[]
 for folder,dist in [(a,BASE),(b,ROOT/'dist')]:
  Path(folder,'Portfolio').symlink_to(dist,target_is_directory=True)
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=folder))
  threading.Thread(target=server.serve_forever,daemon=True).start()
  servers.append(server)
 with sync_playwright() as pw:
  for engine in os.environ.get('BROWSERS','chromium,firefox,webkit').split(','):
   opts={'executable_path':os.environ[engine.upper()+'_EXECUTABLE']}
   if engine=='chromium': opts['args']=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']
   with getattr(pw,engine).launch(**opts) as browser:
    for width in [390,1440]:
     page=browser.new_page(viewport={'width':width,'height':844 if width==390 else 900},reduced_motion='reduce')
     errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     for index,server in enumerate(servers):
      url=f'http://127.0.0.1:{server.server_port}/Portfolio/'
      page.goto(url+'evidence/')
      expect(page.locator('#search-status')).to_have_text('19 results')
      for query,expected in queries.items():
       page.locator('#search').fill(query)
       expect(page.locator('#search-results li:visible')).to_have_count(len(expected[index]))
       result=page.locator('#search-results li:visible a').evaluate_all('(xs)=>xs.map(x=>x.getAttribute("href"))')
       assert result==expected[index],(query,result,expected[index])
       ROWS.append({'engine':engine,'width':width,'candidate':bool(index),'query':query,'links':result,'pass':True})
      page.locator('#search-clear').focus();page.keyboard.press('Enter')
      expect(page.locator('#search')).to_be_focused()
      expect(page.locator('#search-status')).to_have_text('19 results')
      if index:
       for query,dest,section in [('RCA','opsblaze/#benchmarks','#benchmarks'),('fault localization','repolens/','h1')]:
        page.goto(url+'evidence/');page.locator('#search').fill(query)
        page.locator('#search-results li:visible a').click()
        expect(page).to_have_url(url+dest);expect(page.locator(section)).to_be_visible()
        ROWS.append({'engine':engine,'width':width,'candidate':True,'query':query,'navigation':dest,'pass':True})
     assert not errors,errors
     page.close()
 for s in servers:s.shutdown();s.server_close()
print(json.dumps({'results':ROWS,'count':len(ROWS),'errors':[]},indent=2))
