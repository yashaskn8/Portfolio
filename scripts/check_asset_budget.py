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
for route in ROUTES:
 if route!='opsblaze/index.html':EXPECTED[route].discard('app.js')
EXPECTED['writing/index.html'].add('writing.css')
for css,routes in {'policy.css':('privacy/index.html','accessibility/index.html','404.html'),'editorial.css':('profile/index.html','evidence/index.html','writing/index.html'),'home-base.css':('index.html',),'repolens-base.css':('repolens/index.html',),'project-base.css':('opsblaze/index.html',)}.items():
 for route in routes:EXPECTED[route].remove('style.css');EXPECTED[route].add(css)
EXPECTED['repolens/index.html'].add('repolens.css')
EXPECTED['opsblaze/index.html'].update({'opsblaze.css','opsblaze.js'})
MEDIA={'index.html':{'hero-sculpture-480.webp','hero-sculpture-960.webp','hero-sculpture-1280.webp'}}
IMAGE_LIMIT=48*1024
class Resources(HTMLParser):
 def __init__(self):super().__init__();self.actual=set();self.images=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='img':
   candidates=[a.get('src','')]+[x.strip().split()[0] for x in a.get('srcset','').split(',') if x.strip()]
   for name in candidates:
    if not name.startswith('/Portfolio/') or '/' in name[len('/Portfolio/'):]:raise ValueError(f'Unexpected image {name}')
    self.images.add(name[len('/Portfolio/'):])
  url=a.get('src') if tag=='script' else a.get('href') if tag=='link' and a.get('rel') in ('stylesheet','icon') else None
  if url:
   if not url.startswith('/Portfolio/') or '/' in url[len('/Portfolio/'):]: raise ValueError(f'Unexpected runtime resource {url}')
   self.actual.add(url[len('/Portfolio/'):])
def measure():
 out={}
 for route in ROUTES:
  path=DIST/route; parser=Resources();parser.feed(path.read_text())
  if parser.actual!=EXPECTED[route]:raise ValueError(f'Unexpected resource set for {route}: {parser.actual}')
  if parser.images!=MEDIA.get(route,set()):raise ValueError(f'Unexpected responsive image set for {route}: {parser.images}')
  if any((DIST/f).stat().st_size>IMAGE_LIMIT for f in parser.images):raise ValueError('Responsive image asset budget exceeded')
  out[route]=path.stat().st_size+sum((DIST/f).stat().st_size for f in parser.actual)
 return out
if __name__=="__main__":
 sizes=measure()
 print(json.dumps({'scope':'Actual uncompressed eager HTML + route-specific linked local JS/CSS + favicon; excludes social previews','limit_bytes_per_route':LIMIT,'route_limits':LIMITS,'bytes_by_route':sizes,'resources_by_route':{r:sorted(x) for r,x in EXPECTED.items()},'responsive_image_limit_bytes_per_candidate':IMAGE_LIMIT,'responsive_images':{r:{f:(DIST/f).stat().st_size for f in sorted(fs)} for r,fs in MEDIA.items()},'max_eager_upper_bound_with_selected_image':{r:n+max(((DIST/f).stat().st_size for f in MEDIA.get(r,set())),default=0) for r,n in sizes.items()}},indent=2))
 if any(v>LIMITS[r] for r,v in sizes.items()):raise SystemExit('Static asset budget exceeded')
