"""Optional authoring tool: render original social SVG illustrations with the existing QA browser."""
from pathlib import Path
from html import escape
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]/"public"
def svg(title,line,accent):
 return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
 <rect width="1200" height="630" fill="#0b1221"/>
 <rect x="66" y="66" width="1068" height="498" rx="20" fill="#111e30" stroke="#62788f"/>
 <text x="112" y="135" font-family="monospace" font-weight="600" letter-spacing="3" font-size="23" fill="{accent}">YASHAS K N / COMPUTATIONAL ENGINEERING</text>
 <text x="108" y="260" font-family="system-ui,sans-serif" font-weight="750" font-size="74" fill="#f3f6fb">{escape(title)}</text>
 <text x="112" y="332" font-family="system-ui,sans-serif" font-size="30" fill="#b6c3d6">{escape(line)}</text>
 <g fill="none" stroke="{accent}" stroke-width="3"><path d="M162 447H360Q385 447 385 422H560M162 501H360Q385 501 385 526H560M560 422V526M560 474H1010"/><circle cx="162" cy="447" r="7" fill="{accent}"/><circle cx="162" cy="501" r="7" fill="{accent}"/><circle cx="1010" cy="474" r="7" fill="{accent}"/></g>
 <text x="112" y="407" font-family="monospace" font-size="18" fill="#b6c3d6">CONCEPTUAL ENGINEERING MAP</text></svg>'''
items=[('social','Engineering systems','Program reasoning · Operational intelligence','#61d7ee'),('social-repolens','RepoLens','Functional reasoning · Verification · Localization','#61d7ee'),('social-opsblaze','OpsBlaze','Operational signals · Durable workflows · Evidence','#ffbe88')]
if __name__=='__main__':
 with sync_playwright() as p:
  kw={'executable_path':os.environ['CHROMIUM_EXECUTABLE'],'args':['--no-sandbox']} if os.environ.get('CHROMIUM_EXECUTABLE') else {}
  b=p.chromium.launch(**kw);page=b.new_page(viewport={'width':1200,'height':630},device_scale_factor=1)
  for name,title,line,accent in items:
   art=svg(title,line,accent)
   if name=='social':(ROOT/'social.svg').write_text(art)
   page.set_content('<html><body style="margin:0">'+art+'</body></html>')
   page.screenshot(path=str(ROOT/(name+'.png')))
  b.close()
