"""Measure uncompressed static eager page bytes; not transferred or field performance."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
ROUTES=['index.html','repolens/index.html','opsblaze/index.html','writing/index.html','evidence/index.html','profile/index.html','privacy/index.html','accessibility/index.html','404.html']
# Generous room for content evolution; no dependency downloads or hidden runtime.
LIMIT=56*1024
def measure():
    shared=sum((DIST/f).stat().st_size for f in ('app.js','style.css','mark.svg'))
    return {route: (DIST/route).stat().st_size+shared for route in ROUTES}
if __name__=="__main__":
    sizes=measure()
    print(json.dumps({'scope':'Uncompressed HTML + local JS/CSS + favicon, excludes social-preview images not loaded by these pages','limit_bytes_per_route':LIMIT,'bytes_by_route':sizes},indent=2))
    if any(v>LIMIT for v in sizes.values()):raise SystemExit('Static asset budget exceeded')
