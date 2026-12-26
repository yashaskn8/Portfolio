"""Supplemental headed real-tab qualification. Fails closed; no hidden-state override."""
import json, os, platform, threading, tempfile, time, traceback
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('NATIVE_VISIBILITY_OUT','qualification/native-visibility.json'))
OUT.parent.mkdir(parents=True,exist_ok=True)
FLAGS=['--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding']
INIT='''(()=>{const r=requestAnimationFrame,c=cancelAnimationFrame,i=setInterval,k=clearInterval,S={raf:{active:new Set(),canceled:0,hiddenFires:0},timer:{active:new Set(),canceled:0,hiddenFires:0}};window.__nativeProbe={counts:()=>Object.fromEntries(Object.entries(S).map(([name,o])=>[name,{active:[...o.active],canceled:o.canceled,hiddenFires:o.hiddenFires}]))};window.requestAnimationFrame=function(fn){let id=r.call(window,t=>{S.raf.active.delete(id);if(document.hidden)S.raf.hiddenFires++;fn.call(window,t)});S.raf.active.add(id);return id};window.cancelAnimationFrame=function(id){if(S.raf.active.delete(id))S.raf.canceled++;return c.call(window,id)};window.setInterval=function(fn,ms,...args){if(typeof fn!=='function')return i.call(window,fn,ms,...args);const id=i.call(window,(...a)=>{if(document.hidden)S.timer.hiddenFires++;fn.apply(window,a)},ms,...args);S.timer.active.add(id);return id};window.clearInterval=function(id){if(S.timer.active.delete(id))S.timer.canceled++;return k.call(window,id)}})()'''
PROBE='''kind=>{const geom=()=>{if(kind==='atlas'){const el=[...document.querySelectorAll('.premium-atlas figure svg')].find(x=>x.getBoundingClientRect().width>0&&x.getBoundingClientRect().height>0);if(!el)throw Error('no visible atlas SVG');return [...el.querySelectorAll('.atlas-route,.atlas-packet,.atlas-gate-top,.atlas-gate-bottom,.atlas-result')].map(x=>[x.getAttribute('d'),x.getAttribute('transform'),x.getAttribute('cx'),x.getAttribute('cy'),x.style.visibility])}if(kind==='repo'){const el=document.querySelector('#repo-studio');return {stage:el.dataset.stage,map:[...el.querySelectorAll('.repo-map path,.repo-map rect,.repo-map circle')].map(x=>{const s=getComputedStyle(x);return [x.getAttribute('d'),x.getAttribute('transform'),x.getAttribute('cx'),x.getAttribute('cy'),s.strokeDashoffset,s.strokeWidth,s.opacity]})}}const el=document.querySelector('#ops-player');return {pos:el.dataset.pos,beacon:el.querySelector('.ops-beacon').getAttribute('style'),marks:[...el.querySelectorAll('.ops-event-marks [data-recorded]')].length}};const run=()=>kind==='atlas'?document.querySelector('.premium-atlas').dataset.living||null:document.querySelector(kind==='repo'?'#repo-studio':'#ops-player').dataset.play;const snapshot=()=>({state:document.visibilityState,hidden:document.hidden,t:performance.now(),geometry:geom(),run:run(),counts:window.__nativeProbe.counts()});window.__nativeProbe.snapshot=snapshot;window.__nativeProbe.events=[];document.addEventListener('visibilitychange',event=>window.__nativeProbe.events.push({...snapshot(),trusted:event.isTrusted,type:event.type}))}'''
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def end_headers(self): self.send_header('Cache-Control','no-store');super().end_headers()
def snap(page): return page.evaluate('window.__nativeProbe.snapshot()')
def check(condition,message):
    if not condition: raise AssertionError(message)
def activate(page,kind):
    if kind=='atlas': page.locator('.premium-atlas').scroll_into_view_if_needed()
    else:
        page.locator('#repo-tour-reset' if kind=='repo' else '#ops-reset').click()
        page.locator('#repo-tour-toggle' if kind=='repo' else '#ops-play').click()
def changed(page,before,timeout=4500):
    page.wait_for_function('(before)=>{const cur=window.__nativeProbe.snapshot().geometry;const visual=x=>Array.isArray(x)?x:Array.isArray(x.map)?x.map:"beacon"in x?[x.beacon,x.marks]:x;return JSON.stringify(visual(cur))!==JSON.stringify(visual(before))}',arg=before,timeout=timeout)
def one(browser,base,kind):
    ctx=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    page=None;other=None;before=None
    try:
        ctx.add_init_script(INIT)
        page=ctx.new_page();other=ctx.new_page();other.goto('about:blank');page.bring_to_front()
        page.goto(base+{'atlas':'','repo':'repolens/#demo','ops':'opsblaze/#demo'}[kind]);page.evaluate(PROBE,kind)
        activate(page,kind);first=snap(page);changed(page,first['geometry']);before=snap(page)
        typ='raf' if kind=='atlas' else 'timer';active=before['counts'][typ]['active']
        check(before['state']=='visible' and not before['hidden'] and len(active)>0,'visible active scene not established')
        if kind!='atlas':check(before['run']=='on','playback not active')
        other.bring_to_front();time.sleep(3.0);page.bring_to_front()
        page.wait_for_function("window.__nativeProbe.events.some(x=>x.hidden)&&window.__nativeProbe.events.some(x=>!x.hidden)",timeout=5000)
        events=page.evaluate('window.__nativeProbe.events');h=next((x for x in events if x['hidden'] and x['state']=='hidden'),None)
        v=next((x for x in events if h and x['t']>h['t'] and not x['hidden'] and x['state']=='visible'),None)
        check(h is not None and v is not None and h['trusted'] and v['trusted'],'no trusted native hidden→visible sequence')
        check(v['t']-h['t']>=2000,'native hidden interval too short')
        hc,vc=h['counts'][typ],v['counts'][typ]
        check(not hc['active'] and hc['canceled']>before['counts'][typ]['canceled'],'application did not cancel active scheduling on native hide')
        check(hc['hiddenFires']==vc['hiddenFires'],'callback fired while truly hidden')
        check(h['geometry']==v['geometry'],'actual graphical state advanced while truly hidden')
        if kind=='atlas':changed(page,v['geometry'])
        else:
            check(h['run']=='off' and v['run']=='off','finite playback did not stop or auto-resumed')
            time.sleep(.35);check(snap(page)['geometry']==v['geometry'],'finite playback drifted without user action')
            page.locator('#repo-tour-toggle' if kind=='repo' else '#ops-play').click();changed(page,v['geometry'])
        return {'kind':kind,'before':before,'hidden':h,'foreground':v,'after':snap(page),'events':events,'status':'PASS'}
    except Exception as e:
        try:
            page.bring_to_front();details={'before':before,'events':page.evaluate('window.__nativeProbe.events'),'snapshot':snap(page)}
        except Exception:details={'before':before,'readback_error':traceback.format_exc()}
        raise AssertionError(str(e)+'; observed='+json.dumps(details)) from e
    finally:ctx.close()
def main():
    result={'platform':platform.platform(),'headed':True,'chromium_visibility_only_removed_flags':FLAGS,'rows':[],'errors':[]};errors=[]
    try:
        with tempfile.TemporaryDirectory() as temp:
            Path(temp,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
            server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=temp));threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/Portfolio/'
            try:
                with sync_playwright() as p:
                    for name in ('chromium','firefox','webkit'):
                        try:
                            kw={'headless':False}
                            if name=='chromium':kw['ignore_default_args']=FLAGS
                            with getattr(p,name).launch(**kw) as browser:
                                for kind in ('atlas','repo','ops'):
                                    try:result['rows'].append({'browser':name,'version':browser.version,**one(browser,base,kind)})
                                    except Exception:errors.append({'browser':name,'kind':kind,'status':'FAIL_OR_UNOBSERVED_NATIVE_VISIBILITY','traceback':traceback.format_exc()})
                        except Exception:errors.append({'browser':name,'status':'LAUNCH_FAILED','traceback':traceback.format_exc()})
            finally:server.shutdown();server.server_close()
    except Exception:errors.append({'status':'ERROR','traceback':traceback.format_exc()})
    finally:
        result['errors']=errors;result['pass']=not errors and len(result['rows'])==9;OUT.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
