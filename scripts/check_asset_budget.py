"""Count actual uncompressed eager HTML, linked styles/scripts and favicon; not transfer or field performance."""
import json
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
ROUTES=['index.html','repolens/index.html','opsblaze/index.html','writing/index.html','evidence/index.html','profile/index.html','privacy/index.html','accessibility/index.html','404.html']
# V3 adds bounded route-specific visuals and controls, not external runtime.
# Retain the original 56 KiB cap on other routes and cap enhanced routes at 64 KiB.
LIMIT=64*1024
LIMITS={r:(LIMIT if r in ROUTES[:3] else 56*1024) for r in ROUTES}
EXPECTED={r:{'app.js','style.css','mark.svg'} for r in ROUTES}
EXPECTED['index.html'].add('home.css')
EXPECTED['repolens/index.html'].update({'repolens.css','repolens.js'})
EXPECTED['opsblaze/index.html'].update({'opsblaze.css','opsblaze.js'})
class Resources(HTMLParser):
 def __init__(self):super().__init__();self.actual=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  url=a.get('src') if tag=='script' else a.get('href') if tag=='link' and a.get('rel') in ('stylesheet','icon') else None
  if url:
   if not url.startswith('/Portfolio/') or '/' in url[len('/Portfolio/'):]: raise ValueError(f'Unexpected runtime resource {url}')
   self.actual.add(url[len('/Portfolio/'):])
def measure():
 out={}
 for route in ROUTES:
  path=DIST/route; parser=Resources();parser.feed(path.read_text())
  if parser.actual!=EXPECTED[route]:raise ValueError(f'Unexpected resource set for {route}: {parser.actual}')
  out[route]=path.stat().st_size+sum((DIST/f).stat().st_size for f in parser.actual)
 return out
if __name__=="__main__":
 sizes=measure()
 print(json.dumps({'scope':'Actual uncompressed eager HTML + route-specific linked local JS/CSS + favicon; excludes social previews','limit_bytes_per_route':LIMIT,'route_limits':LIMITS,'bytes_by_route':sizes,'resources_by_route':{r:sorted(x) for r,x in EXPECTED.items()}},indent=2))
 if any(v>LIMITS[r] for r,v in sizes.items()):raise SystemExit('Static asset budget exceeded')
