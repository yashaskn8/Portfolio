"""Supplemental real native visibility: actual Chromium tab, other engines' native windows.
The original failed harness is retained. No visibility/focus property overrides.
"""
import json, os, subprocess, tempfile, time, traceback, uuid
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from native_visibility import ROOT, Handler, INIT, PROBE, activate, changed, check, snap
from functools import partial
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
import threading
OUT=Path(os.environ.get('NATIVE_REAL_OUT','qualification/native-visibility-real.json'))
OUT.parent.mkdir(parents=True,exist_ok=True)
SCOPE={'chromium':'native_background_tab','firefox':'native_minimized_window','webkit':'native_minimized_window'}
# Default retains previous all-three scope. Standalone Firefox/WebKit qualification
# uses separately required native test step because their Playwright transports
# force visible activity state. The Chromium-only option does not waive either.
NAMES=('chromium',) if os.environ.get('NATIVE_VISIBILITY_CHROMIUM_ONLY')=='1' else tuple(SCOPE)
# Extend the original scheduling observer by recording actual active cancellation,
# preserve native methods/return values. Never alter document visibility.
TRACK_CANCEL = '''(()=>{const raf=window.cancelAnimationFrame,timer=window.clearInterval;
 window.__nativeProbe.cancellations=[];
 function note(kind,id){const active=window.__nativeProbe.counts()[kind].active.includes(id);if(active)window.__nativeProbe.cancellations.push({kind,id,t:performance.now(),hidden:document.hidden,was_active:active});}
 window.cancelAnimationFrame=function(id){note('raf',id);return raf.call(window,id)};
 window.clearInterval=function(id){note('timer',id);return timer.call(window,id)};
})()'''
INIT_REAL=INIT+';'+TRACK_CANCEL

def command(*args):
    return subprocess.run(args,text=True,capture_output=True,check=True,timeout=8).stdout.strip()
def wait(predicate,label,seconds=8):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        try:
            result=predicate()
            if result:return result
        except (subprocess.CalledProcessError,FileNotFoundError,IndexError):pass
        time.sleep(.08)
    raise AssertionError(label)
def os_window(token,name):
    ids=wait(lambda: command('xdotool','search','--onlyvisible','--name',token).splitlines(),'native window not found')
    check(len(ids)==1,'ambiguous native window '+str(ids));wid=ids[0]
    pid=command('xdotool','getwindowpid',wid);exe=str(Path('/proc',pid,'exe').resolve(strict=True))
    exp={'chromium':('chrome',),'firefox':('firefox',),'webkit':('minibrowser','webkit')}[name]
    check(any(x in exe.lower() for x in exp),'wrong native executable '+exe)
    command('xdotool','windowactivate','--sync',wid)
    wait(lambda:command('xdotool','getactivewindow')==wid,'native activation failed')
    return {'window_id':wid,'window_pid':pid,'window_executable':exe,'title':command('xdotool','getwindowname',wid)}

@contextmanager
def native_page(p,name):
    if name=='chromium':
        with tempfile.TemporaryDirectory(prefix='visibility-chrome-') as profile:
            executable=p.chromium.executable_path
            check(Path(executable).is_file(),'pinned full Chromium absent')
            argv=[executable,'--user-data-dir='+profile,'--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--no-first-run','--no-default-browser-check','--disable-background-networking','--no-sandbox','--window-size=1440,900','about:blank']
            proc=subprocess.Popen(argv,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            browser=None
            try:
                portfile=Path(profile,'DevToolsActivePort')
                port=wait(lambda:portfile.read_text().splitlines()[0] if proc.poll() is None else False,'native Chromium CDP port not created',20)
                check(port.isdigit(),'invalid CDP port')
                browser=p.chromium.connect_over_cdp('http://127.0.0.1:'+port,no_defaults=True)
                check(len(browser.contexts)==1,'expected existing default browser context')
                ctx=browser.contexts[0];check(len(ctx.pages)==1,'expected one genuine initial tab')
                ctx.add_init_script(INIT_REAL)
                yield browser,ctx,ctx.pages[0],{'launch':'full registry Chromium subprocess; CDP existing context no_defaults','registry_executable':executable}
            finally:
                if browser:
                    try:browser.close()
                    except Exception:pass
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
    else:
        with getattr(p,name).launch(headless=False) as browser:
            ctx=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='no-preference')
            try:
                ctx.add_init_script(INIT_REAL)
                yield browser,ctx,ctx.new_page(),{'launch':'headed Playwright registry browser; native OS minimization only','registry_executable':getattr(p,name).executable_path}
            finally:ctx.close()

NEUTRAL='''()=>{window.__nativeProbe.events=[];window.__nativeProbe.snapshot=()=>({hidden:document.hidden,state:document.visibilityState,t:performance.now()});document.addEventListener('visibilitychange',e=>window.__nativeProbe.events.push({...window.__nativeProbe.snapshot(),trusted:e.isTrusted,type:e.type}));}'''

def native_cycle(name,ctx,page,receipt,token):
    wid=receipt['window_id'];expected_url=page.url
    check(command('xdotool','getactivewindow')==wid,'native page not foreground before transition')
    if name=='chromium':
        check(len(ctx.pages)==1,'expected single original tab')
        cdp=ctx.new_cdp_session(page);native_window=cdp.send('Browser.getWindowForTarget')['windowId']
        u=urlsplit(expected_url);neutral_url=f'{u.scheme}://{u.netloc}/native-probe.html'
        # Real native keyboard chrome creates/selects a new tab. Playwright only waits
        # for the native page event and does not use context.new_page/bring_to_front.
        with ctx.expect_page(timeout=10000) as created:
            command('xdotool','key','--clearmodifiers','ctrl+t')
            time.sleep(.15)
            command('xdotool','key','--clearmodifiers','ctrl+l')
            command('xdotool','type','--clearmodifiers','--delay','1',neutral_url)
            command('xdotool','key','--clearmodifiers','Return')
        other=created.value
        other.wait_for_url(neutral_url,timeout=10000)
        check(len(ctx.pages)==2 and other!=page,'native tab count wrong')
        other_cdp=ctx.new_cdp_session(other);other_window=other_cdp.send('Browser.getWindowForTarget')['windowId']
        check(native_window==other_window,'CDP native tabs not in same browser window')
        wait(lambda:command('xdotool','getactivewindow')==wid and token not in command('xdotool','getwindowname',wid),'new tab not selected in native browser chrome')
        receipt['hidden_action']={'key':'Ctrl+T, Ctrl+L, local neutral URL','window':wid,'title':command('xdotool','getwindowname',wid),'new_tab_url':other.url,'tab_count':len(ctx.pages),'original_cdp_window':native_window,'other_cdp_window':other_window}
        time.sleep(3.2)
        command('xdotool','key','--clearmodifiers','ctrl+shift+Tab')
    else:
        command('xdotool','windowminimize',wid)
        state=wait(lambda:(s if 'Iconic' in (s:=command('xprop','-id',wid,'WM_STATE')) else False),'OS WM_STATE never became Iconic')
        receipt['hidden_action']={'action':'windowminimize','window':wid,'wm_state':state}
        time.sleep(3.2)
        command('xdotool','windowmap','--sync',wid);command('xdotool','windowactivate','--sync',wid)
    wait(lambda:command('xdotool','getactivewindow')==wid and token in command('xdotool','getwindowname',wid),'original native page not selected after restoration')
    receipt['restore_action']={'active_window':command('xdotool','getactivewindow'),'title':command('xdotool','getwindowname',wid),'url':page.url,'wm_state':command('xprop','-id',wid,'WM_STATE')}
    check(page.url==expected_url,'restored page URL changed')

def event_pair(page,receipt):
    page.wait_for_function("window.__nativeProbe.events.some(x=>x.hidden)&&window.__nativeProbe.events.some(x=>!x.hidden)",timeout=5000)
    events=page.evaluate('window.__nativeProbe.events');receipt['events']=events
    t0=receipt['before']['t']
    h=next((x for x in events if x['hidden'] and x['state']=='hidden' and x['t']>=t0),None)
    v=next((x for x in events if h and x['t']>h['t'] and not x['hidden'] and x['state']=='visible'),None)
    check(h is not None and v is not None and h['trusted'] and v['trusted'],'no trusted native hidden→visible sequence')
    check(v['t']-h['t']>=2000,'native hidden interval too short');return h,v

def one(p,name,base,kind,receipt):
    with native_page(p,name) as (browser,ctx,page,launch):
        receipt.update({'browser':name,'version':browser.version,'scope':SCOPE[name],'kind':kind,**launch})
        try:
            suffix={'capability':'native-probe.html','atlas':'','repo':'repolens/#demo','ops':'opsblaze/#demo'}[kind]
            page.goto(base+suffix)
            token='NativeVisibility-'+uuid.uuid4().hex
            page.evaluate('(token)=>document.title=token',token)
            receipt.update(os_window(token,name));command('xdotool','mousemove','--window',receipt['window_id'],'5','5');receipt['actual_viewport']=page.evaluate('()=>({width:innerWidth,height:innerHeight,dpr:devicePixelRatio})')
            if name=='chromium':check(Path(receipt['window_executable']).resolve()==Path(launch['registry_executable']).resolve(),'native executable differs from pinned executable')
            if kind=='capability':
                page.evaluate(NEUTRAL);receipt['before']=snap(page)
                check(receipt['before']['state']=='visible' and not receipt['before']['hidden'],'neutral page not genuinely visible')
                native_cycle(name,ctx,page,receipt,token);h,v=event_pair(page,receipt)
            else:
                page.evaluate(PROBE,kind);activate(page,kind);first=snap(page);changed(page,first['geometry']);before=snap(page);receipt['before']=before
                typ='raf' if kind=='atlas' else 'timer';active=before['counts'][typ]['active']
                check(before['state']=='visible' and not before['hidden'] and len(active)>0,'visible active scene not established')
                if kind!='atlas':check(before['run']=='on','playback not active')
                native_cycle(name,ctx,page,receipt,token);h,v=event_pair(page,receipt)
                hc,vc=h['counts'][typ],v['counts'][typ]
                check(not hc['active'] and hc['canceled']>before['counts'][typ]['canceled'],'application did not cancel active scheduling on native hide')
                cancels=page.evaluate('window.__nativeProbe.cancellations');receipt['actual_cancellations']=cancels
                genuine=[x for x in cancels if x['kind']==typ and x['hidden'] and x['was_active'] and before['t']<=x['t']<=h['t']]
                check(bool(genuine),'no active scheduling cancellation tied to actual hidden state')
                if typ=='timer':check(any(x['id'] in active for x in genuine),'previously active timer not canceled by hide')
                check(before['counts'][typ]['hiddenFires']==hc['hiddenFires']==vc['hiddenFires'],'callback fired while truly hidden')
                check(h['geometry']==v['geometry'],'actual graphical state advanced while truly hidden')
                if kind=='atlas':changed(page,v['geometry'])
                else:
                    check(h['run']=='off' and v['run']=='off','finite playback did not stop or auto-resumed')
                    time.sleep(.35);check(snap(page)['geometry']==v['geometry'],'finite playback drifted without user action')
                    page.locator('#repo-tour-toggle' if kind=='repo' else '#ops-play').click();changed(page,v['geometry'])
            receipt.update({'hidden':h,'foreground':v,'after':snap(page),'status':'PASS'})
        except Exception:
            try:receipt['observed']={'events':page.evaluate('window.__nativeProbe.events'),'cancellations':page.evaluate('window.__nativeProbe.cancellations'),'snapshot':snap(page)}
            except Exception:receipt['readback_error']=traceback.format_exc()
            raise

def main():
    result={'headed':True,'display':os.environ.get('DISPLAY'),'browsers':list(NAMES),'capabilities':[],'rows':[],'errors':[]}
    try:
        check(bool(result['display']),'native DISPLAY missing')
        result['window_manager']=command('xprop','-root','_NET_SUPPORTING_WM_CHECK');check('window id #' in result['window_manager'],'no real EWMH window manager observed')
        with tempfile.TemporaryDirectory() as temp:
            Path(temp,'Portfolio').symlink_to(ROOT/'dist',target_is_directory=True)
            Path(temp,'native-probe.html').write_text('<!doctype html><title>Native visibility probe</title><p>Neutral local page.</p>')
            server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=temp));threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/Portfolio/'
            try:
                with sync_playwright() as p:
                    for name in NAMES:
                        cap={};result['capabilities'].append(cap)
                        try:one(p,name,base.replace('/Portfolio/','/'),'capability',cap)
                        except Exception:
                            cap.update({'status':'UNOBSERVED_NATIVE_CAPABILITY','traceback':traceback.format_exc()});result['errors'].append({'browser':name,'kind':'capability','status':cap['status']});continue
                        for kind in ('atlas','repo','ops'):
                            row={};result['rows'].append(row)
                            try:one(p,name,base,kind,row)
                            except Exception:
                                row.update({'status':'FAIL_OR_UNOBSERVED_NATIVE_VISIBILITY','traceback':traceback.format_exc()});result['errors'].append({'browser':name,'kind':kind,'status':row['status']})
            finally:server.shutdown();server.server_close()
    except Exception:result['errors'].append({'status':'ERROR','traceback':traceback.format_exc()})
    finally:
        result['pass']=not result['errors'] and len(result['rows'])==len(NAMES)*3 and len(result['capabilities'])==len(NAMES) and all(x['status']=='PASS' for x in result['rows']+result['capabilities'])
        OUT.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
