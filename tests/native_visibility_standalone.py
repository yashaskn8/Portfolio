"""Native Firefox and GTK WebKit tab qualification, without automation protocols.
Test-only loopback observer scripts; production dist and app assets unchanged.
"""
import hashlib, json, os, signal, subprocess, tempfile, threading, time, traceback, uuid, shutil
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit
from http.server import ThreadingHTTPServer
from importlib.metadata import version
from playwright.sync_api import sync_playwright
from native_visibility import ROOT, Handler, PROBE, check
from native_visibility_real import INIT_REAL, NEUTRAL, command, wait, os_window
OUT=Path(os.environ.get('NATIVE_STANDALONE_OUT','qualification/native-visibility-standalone.json'))
OUT.parent.mkdir(parents=True,exist_ok=True)
DIST=ROOT/'dist'
ROUTES={'atlas':'/Portfolio/','repo':'/Portfolio/repolens/','ops':'/Portfolio/opsblaze/'}
FILES={'atlas':'index.html','repo':'repolens/index.html','ops':'opsblaze/index.html'}

def sha(data):return hashlib.sha256(data).hexdigest()
def json_bytes(obj):return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()
def dist_manifest():return {str(x.relative_to(DIST)):sha(x.read_bytes()) for x in sorted(DIST.rglob('*')) if x.is_file()}

OBS=r'''
(()=>{
const kind=KIND,token=TOKEN,tag=TITLE,endpoint='/__native_receipt/'+token;
const probe=window.__nativeProbe;let seq=0,phase='loading',poll=null;
const viewport=()=>({width:innerWidth,height:innerHeight,dpr:devicePixelRatio});
function emit(name,data={}){
  const obj={token,seq:++seq,phase:name,href:location.href,viewport:viewport(),...data};
  const payload=JSON.stringify(obj);
  if(!navigator.sendBeacon(endpoint,payload))throw Error('native receipt beacon not queued: '+name);
}
function fail(e){phase='failed';if(poll!==null)clearTimeout(poll);poll=null;emit('error',{error:String(e),events:probe.events||[]});}
const snapshot=()=>probe.snapshot();
const visual=x=>Array.isArray(x)?x.filter(row=>row[4]!=='hidden'):Array.isArray(x.map)?x.map:'beacon'in x?[x.beacon,x.marks]:x;
const moved=(a,b)=>JSON.stringify(visual(a))!==JSON.stringify(visual(b));
function watchChange(base,callback){
  const deadline=performance.now()+4500;
  const step=()=>{
    poll=null;if(document.hidden){fail('document hidden before visible motion sample');return;}
    try{const s=snapshot();if(moved(s.geometry,base)){callback(s);return;}
      if(performance.now()>=deadline){fail('actual graphical state did not advance');return;}
      poll=setTimeout(step,40);
    }catch(e){fail(e);}
  };step();
}
function focusControl(el,label){
  if(!el||el.disabled||el.getAttribute('aria-disabled')==='true')throw Error(label+' unavailable');
  el.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});el.focus({preventScroll:true});
  if(document.activeElement!==el)throw Error(label+' focus not established');
  const r=el.getBoundingClientRect();emit(label,{target:el.id,activeElement:document.activeElement.id,rect:{left:r.left,top:r.top,width:r.width,height:r.height},documentFocus:document.hasFocus()});
}
let play=null,reset=null;
function ready(before){
  const typ=kind==='atlas'?'raf':'timer';if(before.hidden||before.state!=='visible'||!before.counts[typ].active.length)throw Error('visible active scene not established');
  if(kind!=='atlas'&&before.run!=='on')throw Error('playback not active');
  phase='before';emit('before',{snapshot:before});
}
function captureClick(e){
  if(!e.isTrusted){fail('untrusted activation input');return;}
  if(phase==='play-focus'){
    emit('play-click',{trusted:e.isTrusted,target:play.id});phase='starting';
    const initial=snapshot();watchChange(initial.geometry,ready);
  }else if(phase==='resume-focus'){
    emit('resume-click',{trusted:e.isTrusted,target:play.id});phase='resuming';
    const initial=snapshot();watchChange(initial.geometry,s=>{phase='done';emit('after',{snapshot:s});});
  }
}
function visibility(e){
  if(poll!==null){clearTimeout(poll);poll=null;}
  try{
    const event=probe.events.at(-1);if(!event||event.trusted!==e.isTrusted||event.type!=='visibilitychange')throw Error('native event observer mismatch');
    if(phase==='before'&&event.hidden&&event.state==='hidden'){
      phase='hidden';emit('hidden',{snapshot:event,events:probe.events,cancellations:probe.cancellations});
    }else if(phase==='hidden'&&!event.hidden&&event.state==='visible'){
      phase='foreground';emit('foreground',{snapshot:event,events:probe.events,cancellations:probe.cancellations});
      if(kind==='capability'){phase='done';emit('after',{snapshot:snapshot()});return;}
      if(kind==='atlas')watchChange(event.geometry,s=>{phase='done';emit('after',{snapshot:s});});
      else poll=setTimeout(()=>{
        poll=null;if(document.hidden){fail('unexpected second hide');return;}
        try{emit('foreground-static',{snapshot:snapshot()});phase='resume-focus';focusControl(play,'resume-focus');}catch(err){fail(err);}
      },350);
    }else if(phase!=='done'&&phase!=='failed')throw Error('unexpected visibility transition in phase '+phase);
  }catch(err){fail(err);}
}
document.addEventListener('pointermove',e=>{
  if(!e.isTrusted||document.hidden)return;
  if(kind==='capability'&&probe.snapshot){emit('readback',{trusted:true,events:probe.events,snapshot:snapshot(),clientX:e.clientX,clientY:e.clientY,hasFocus:document.hasFocus()});}
  if(phase==='resume-focus'&&play){const r=play.getBoundingClientRect();emit('resume-pointer',{trusted:true,hit:play.contains(e.target),clientX:e.clientX,clientY:e.clientY,target:play.id,rect:{left:r.left,top:r.top,width:r.width,height:r.height},snapshot:snapshot()});}
},{passive:true});
function setup(){
  if(document.hidden||document.visibilityState!=='visible')throw Error('fixture not visibly foreground at arming');
  if(kind==='capability'){(NEUTRAL_CODE)();document.addEventListener('visibilitychange',visibility);phase='before';emit('before',{snapshot:snapshot()});return;}
  (PROBE_CODE)(kind);document.addEventListener('visibilitychange',visibility);
  if(kind==='atlas'){
    phase='starting';document.querySelector('.premium-atlas').scrollIntoView({block:'center',behavior:'instant'});
    const initial=snapshot();watchChange(initial.geometry,ready);return;
  }
  play=document.getElementById(kind==='repo'?'repo-tour-toggle':'ops-play');reset=document.getElementById(kind==='repo'?'repo-tour-reset':'ops-reset');
  if(!play||!reset)throw Error('application controls missing');
  play.addEventListener('click',captureClick);
  reset.addEventListener('click',e=>{
    if(phase!=='reset-focus')return;if(!e.isTrusted){fail('untrusted reset');return;}
    emit('reset-click',{trusted:e.isTrusted,target:reset.id});phase='play-focus';focusControl(play,'play-focus');
  });
  phase='reset-focus';focusControl(reset,'reset-focus');
}
window.addEventListener('load',()=>{
  try{document.title=tag;emit('loaded',{userAgent:navigator.userAgent,hidden:document.hidden,state:document.visibilityState,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches});phase='arming';
    const until=performance.now()+20000;
    const arm=async()=>{poll=null;try{
      if(document.hidden)throw Error('fixture hidden while arming');
      const data=await fetch('/__native_arm/'+token,{cache:'no-store'}).then(r=>r.json());
      if(data.armed){setup();return;}
      if(performance.now()>=until)throw Error('fixture arm timed out');poll=setTimeout(arm,100);
    }catch(e){fail(e);}};arm();
  }catch(e){fail(e);}
},{once:true});
})();
'''

def make_fixture(kind):
    token=uuid.uuid4().hex;title='NativeVisibility-'+token;peer='NativePeer-'+token
    route=ROUTES.get(kind,'/__native_probe/'+token)
    original=(DIST/FILES[kind]).read_bytes() if kind in FILES else b'<!doctype html><html><head><meta charset="utf-8"><title>Neutral visibility probe</title></head><body><p>Neutral local page.</p></body></html>'
    init=INIT_REAL.encode()
    observer=OBS.replace('KIND',json.dumps(kind)).replace('TOKEN',json.dumps(token)).replace('TITLE',json.dumps(title)).replace('NEUTRAL_CODE',NEUTRAL).replace('PROBE_CODE',PROBE).encode()
    head=b'<head>';body=b'</body>';check(original.count(head)==1 and original.count(body)==1,'exact HTML fixture injection points not unique')
    served=original.replace(head,head+f'<script src="/__native_init/{token}.js"></script>'.encode(),1).replace(body,f'<script src="/__native_observe/{token}.js" defer></script>'.encode()+body,1)
    peer_html=f'''<!doctype html><html><head><meta charset="utf-8"><title>{peer}</title></head><body><p>Second native tab, local only.</p><script>window.addEventListener('load',()=>navigator.sendBeacon('/__native_receipt/{token}',JSON.stringify({{token:'{token}',phase:'peer-loaded',href:location.href,state:document.visibilityState,hidden:document.hidden,title:document.title}})),{{once:true}})</script></body></html>'''.encode()
    return {'kind':kind,'token':token,'title':title,'peer':peer,'route':route,'original_sha256':sha(original),'served_html_sha256':sha(served),'init_sha256':sha(init),'observer_sha256':sha(observer),'peer_sha256':sha(peer_html),'served':served,'init':init,'observer':observer,'peer_html':peer_html,'armed':threading.Event(),'receipts':[],'served_requests':[],'lock':threading.Lock()}

class FixtureHandler(Handler):
    def reply(self,data,typ):
        self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        f=self.server.fixture;u=urlsplit(self.path);tok=f['token'];path=u.path
        if path==f['route'] and u.query=='native='+tok:
            self.reply(f['served'],'text/html; charset=utf-8')
            with f['lock']:f['served_requests'].append({'path':self.path,'response_sha256':sha(f['served']),'bytes':len(f['served']),'received_monotonic':time.monotonic()})
            return
        if path=='/__native_init/'+tok+'.js':return self.reply(f['init'],'application/javascript; charset=utf-8')
        if path=='/__native_observe/'+tok+'.js':return self.reply(f['observer'],'application/javascript; charset=utf-8')
        if path=='/__native_arm/'+tok:return self.reply(json_bytes({'armed':f['armed'].is_set()}),'application/json')
        if path=='/__native_peer/'+tok:return self.reply(f['peer_html'],'text/html; charset=utf-8')
        return super().do_GET()
    def do_POST(self):
        f=self.server.fixture
        if self.path!='/__native_receipt/'+f['token']:self.send_error(404);return
        try:
            length=int(self.headers.get('Content-Length','0'));check(0<length<=1_000_000,'unexpected receipt length')
            payload=json.loads(self.rfile.read(length));check(payload['token']==f['token'],'wrong fixture token')
            payload['server_received_monotonic']=time.monotonic()
            with f['lock']:f['receipts'].append(payload)
        except Exception:self.send_error(400);return
        self.send_response(204);self.end_headers()

def await_phase(f,name,seconds=12):
    def read():
        with f['lock']:rows=list(f['receipts'])
        err=next((r for r in rows if r['phase']=='error'),None)
        if err:raise AssertionError('fixture error '+str(err))
        return next((r for r in rows if r['phase']==name),None)
    return wait(read,'receipt missing: '+name,seconds)

def visual(g):
    if isinstance(g,list):return [row for row in g if row[4]!='hidden']
    if isinstance(g.get('map'),list):return g['map']
    if 'beacon' in g:return [g['beacon'],g['marks']]
    return g

def await_phase_after(f,name,seq,seconds=5):
    def read():
        with f['lock']:rows=list(f['receipts'])
        err=next((r for r in rows if r['phase']=='error'),None)
        if err:raise AssertionError('fixture error '+str(err))
        return next((r for r in rows if r['phase']==name and (r.get('seq') or 0)>seq),None)
    return wait(read,'new receipt missing: '+name,seconds)

def native_pointer(f,receipt,focus,phase):
    wid=receipt['window_id'];check(command('xdotool','getactivewindow')==wid and f['title'] in command('xdotool','getwindowname',wid),'original native tab not active')
    geo=dict(x.split('=',1) for x in command('xdotool','getwindowgeometry','--shell',wid).splitlines() if '=' in x)
    vp=focus['viewport'];dpr=vp['dpr']
    if phase=='resume-pointer':
        rect=focus['rect'];cx=rect['left']+rect['width']/2;cy=rect['top']+rect['height']/2
    else:cx=vp['width']/2+13;cy=vp['height']/2+17
    x=round(cx*dpr+(int(geo['WIDTH'])-vp['width']*dpr)/2);y=round(cy*dpr+int(geo['HEIGHT'])-vp['height']*dpr)
    with f['lock']:seq=max((r.get('seq') or 0 for r in f['receipts']),default=0)
    command('xdotool','mousemove','--window',wid,str(x),str(y))
    row=await_phase_after(f,phase,seq)
    if phase=='resume-pointer' and not row.get('hit'):
        seq=row['seq'];x+=round((cx-row['clientX'])*dpr);y+=round((cy-row['clientY'])*dpr)
        command('xdotool','mousemove','--window',wid,str(x),str(y));row=await_phase_after(f,phase,seq)
    check(row['trusted'] is True and row['snapshot']['state']=='visible' and not row['snapshot']['hidden'],'native pointer receipt not trusted/visible')
    check(command('xdotool','getactivewindow')==wid and f['title'] in command('xdotool','getwindowname',wid),'native original tab lost activation')
    receipt.setdefault('native_pointer_receipts',[]).append(row)
    if phase=='resume-pointer':
        check(row.get('hit') is True and row.get('target')==focus['target'] and row['snapshot']['run']=='off','native pointer target not proven; no click')
        command('xdotool','click','--clearmodifiers','1')
    return row

def trusted_click(f,name,target):
    row=await_phase(f,name);check(row['trusted'] is True and row['target']==target,'native trusted click not established '+name)
    return row

def key(*keys):return command('xdotool','key','--clearmodifiers',*keys)

def native_tab_cycle(f,base,receipt):
    wid=receipt['window_id'];check(command('xdotool','getactivewindow')==wid,'initial native window not focused')
    check(f['title'] in command('xdotool','getwindowname',wid),'initial native tab title not selected')
    key('ctrl+t');time.sleep(.15);key('ctrl+l');peer_url=base+'/__native_peer/'+f['token'];command('xdotool','type','--clearmodifiers','--delay','1',peer_url);key('Return')
    peer=await_phase(f,'peer-loaded');check(peer['href']==peer_url and peer['state']=='visible' and peer['hidden'] is False and peer['title']==f['peer'],'peer not visibly established')
    wait(lambda:command('xdotool','getactivewindow')==wid and f['peer'] in command('xdotool','getwindowname',wid),'second native tab not selected in original window')
    receipt['hidden_action']={'key':'Ctrl+T, Ctrl+L, local peer URL','window':wid,'title':command('xdotool','getwindowname',wid),'url':peer_url,'wm_state':command('xprop','-id',wid,'WM_STATE')}
    time.sleep(3.2);key('ctrl+w')
    wait(lambda:command('xdotool','getactivewindow')==wid and f['title'] in command('xdotool','getwindowname',wid),'original native tab not selected after closing second tab')
    receipt['restore_action']={'key':'Ctrl+W (selected peer only)','window':wid,'title':command('xdotool','getwindowname',wid),'wm_state':command('xprop','-id',wid,'WM_STATE')}

def one(p,name,kind,receipt):
    f=make_fixture(kind);receipt.update({k:f[k] for k in ('kind','token','original_sha256','served_html_sha256','init_sha256','observer_sha256','peer_sha256')});receipt.update({'browser':name,'scope':'native_background_tab_standalone','launch':'pinned registry binary; no browser automation protocol','playwright_version':version('playwright')})
    with tempfile.TemporaryDirectory(prefix='native-tab-') as tmp:
        t=Path(tmp);(t/'Portfolio').symlink_to(DIST,target_is_directory=True);profile=t/'profile';profile.mkdir()
        env=os.environ.copy()
        for k in ('HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME','XDG_RUNTIME_DIR'):
            d=t/k;d.mkdir(mode=0o700);env[k]=str(d)
        if name=='firefox':
            prefs={'browser.startup.homepage_override.mstone':'ignore','browser.aboutwelcome.enabled':False,'browser.shell.checkDefaultBrowser':False,'browser.startup.page':0,'browser.newtabpage.enabled':False,'browser.tabs.warnOnClose':False,'datareporting.policy.dataSubmissionEnabled':False,'toolkit.telemetry.enabled':False,'app.update.enabled':False}
            (profile/'user.js').write_text('\n'.join('user_pref('+json.dumps(k)+','+json.dumps(val)+');' for k,val in prefs.items()))
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(FixtureHandler,directory=tmp));server.fixture=f;threading.Thread(target=server.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{server.server_port}';url=base+f['route']+'?native='+f['token']+('#demo' if kind in ('repo','ops') else '')
        if name=='firefox':
            executable=shutil.which('firefox');check(executable is not None,'runner stock Firefox not installed; no substitute')
            check('ms-playwright' not in str(Path(executable).resolve()),'stock Firefox resolves to Playwright registry')
            pkg=command('dpkg-query','-W','-f=${binary:Package}\t${Version}\t${Architecture}\t${Status}','firefox')
            check('install ok installed' in pkg,'runner Firefox apt package not installed')
            receipt['stock_firefox_version']=command(executable,'--version')
            receipt['stock_firefox_package']=pkg
            receipt['stock_launcher_sha256']=sha(Path(executable).resolve().read_bytes())
            receipt['canonical_pinned_firefox_registry_executable']=p.firefox.executable_path
            receipt['launch']='stock runner Firefox independent native lifecycle; pinned Playwright original tests unchanged'
        else:executable=getattr(p,name).executable_path
        check(Path(executable).is_file(),'native binary unavailable')
        argv=[executable,'-no-remote','-new-instance','-profile',str(profile),url] if name=='firefox' else [executable,'--user-data-dir='+str(profile),url]
        receipt.update({'launch_executable':executable,'argv':argv,'url':url})
        if name=='webkit':receipt['registry_executable']=executable
        proc=None;logpath=t/'browser.log'
        try:
            with logpath.open('wb') as log:
                proc=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
                loaded=await_phase(f,'loaded',25);check(loaded['href']==url and loaded['hidden'] is False and loaded['state']=='visible' and loaded['reduced'] is False,'initial native fixture not visibly loaded with motion enabled')
                receipt['user_agent']=loaded['userAgent'];receipt.update(os_window(f['title'],name));wid=receipt['window_id'];pid=receipt['window_pid'];exe=Path(receipt['window_executable']).resolve()
                if name=='firefox':
                    check('ms-playwright' not in str(exe) and 'firefox' in str(exe).lower(),'not stock Firefox native binary')
                    receipt['stock_firefox_executable_owner']=command('dpkg-query','-S',str(exe))
                    check(any(line.startswith(('firefox:','firefox:amd64:','firefox:arm64:')) for line in receipt['stock_firefox_executable_owner'].splitlines()),'stock Firefox executable package ownership unverified')
                    receipt['stock_firefox_executable_sha256']=sha(exe.read_bytes())
                else:check(Path(executable).resolve().parent in exe.parents and 'minibrowser-gtk' in str(exe),'wrong pinned GTK WebKit native binary')
                cmdline=Path('/proc',pid,'cmdline').read_bytes().decode(errors='replace').split('\0');receipt['native_process_argv']=cmdline
                check(not any(x.startswith(('-juggler-pipe','--juggler-pipe','--inspector-pipe','--inspector-port','--remote-debugging-port','--remote-debugging-pipe','--remote-debugging-address','--enable-automation','--automation','--headless','-headless')) for x in cmdline),'native browser emulation/automation flag detected')
                command('xdotool','windowsize','--sync',wid,'1440','900');command('xdotool','mousemove','--window',wid,'5','5');f['armed'].set()
                if kind in ('repo','ops'):
                    reset='repo-tour-reset' if kind=='repo' else 'ops-reset';play='repo-tour-toggle' if kind=='repo' else 'ops-play'
                    check(await_phase(f,'reset-focus')['activeElement']==reset,'reset focus mismatch');key('Return');trusted_click(f,'reset-click',reset)
                    check(await_phase(f,'play-focus')['activeElement']==play,'play focus mismatch');key('Return');trusted_click(f,'play-click',play)
                before_row=await_phase(f,'before');before=before_row['snapshot'];receipt['before']=before;receipt['actual_viewport']=before_row['viewport'];check(before['state']=='visible' and not before['hidden'],'actual visible sample missing')
                native_tab_cycle(f,base,receipt)
                if kind=='capability':
                    final_readback=native_pointer(f,receipt,before_row,'readback');receipt['native_final_readback']=final_readback
                hrow=await_phase(f,'hidden');vrow=await_phase(f,'foreground');h=hrow['snapshot'];v=vrow['snapshot'];receipt.update({'hidden':h,'foreground':v,'events':vrow['events'],'actual_cancellations':vrow['cancellations']})
                check(h['trusted'] is True and v['trusted'] is True and h['type']==v['type']=='visibilitychange','native event trust absent');check(h['hidden'] is True and h['state']=='hidden' and v['hidden'] is False and v['state']=='visible','actual hidden→visible transition absent');check(before['t']<=h['t'] and v['t']-h['t']>=2000,'native hidden duration too short')
                check(hrow['href']==vrow['href']==url,'original tab URL changed')
                if kind!='capability':
                    typ='raf' if kind=='atlas' else 'timer';active=before['counts'][typ]['active'];hc,vc=h['counts'][typ],v['counts'][typ]
                    check(active,'active scene scheduling absent');check(not hc['active'] and hc['canceled']>before['counts'][typ]['canceled'],'app did not cancel scheduling on actual hide')
                    genuine=[x for x in vrow['cancellations'] if x['kind']==typ and x['hidden'] and x['was_active'] and before['t']<=x['t']<=h['t']];check(bool(genuine),'no active scheduling cancellation tied to genuine hidden state')
                    if typ=='timer':check(any(x['id'] in active for x in genuine),'previously active timer not canceled by hide')
                    check(before['counts'][typ]['hiddenFires']==hc['hiddenFires']==vc['hiddenFires'],'callback fired while genuinely hidden');check(h['geometry']==v['geometry'],'actual graphical state advanced while truly hidden')
                    if kind in ('repo','ops'):
                        check(before['run']=='on' and h['run']=='off' and v['run']=='off','finite playback did not stop or auto-resumed');static=await_phase(f,'foreground-static')['snapshot'];check(static['geometry']==v['geometry'] and static['run']=='off','finite playback drifted without user action');resume_focus=await_phase(f,'resume-focus');check(resume_focus['activeElement']==play,'resume focus mismatch');native_pointer(f,receipt,resume_focus,'resume-pointer');trusted_click(f,'resume-click',play)
                after=await_phase(f,'after')['snapshot'];receipt['after']=after;check(after['state']=='visible' and not after['hidden'],'foreground resumption absent')
                if kind!='capability':check(visual(after['geometry'])!=visual(v['geometry']),'foreground actual geometry did not advance')
                with f['lock']:served_requests=list(f['served_requests'])
                check(served_requests and all(x['response_sha256']==f['served_html_sha256'] for x in served_requests),'exact injected response provenance missing')
                receipt['status']='PASS'
        finally:
            if proc is not None:
                try:os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError:pass
                try:proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    try:os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    proc.wait(timeout=5)
            server.shutdown();server.server_close()
            receipt['browser_log']=logpath.read_text(errors='replace')[-20000:] if logpath.exists() else ''
            with f['lock']:
                receipt['observations']=list(f['receipts']);receipt['served_requests']=list(f['served_requests'])

def main():
    result={'headed':True,'display':os.environ.get('DISPLAY'),'capabilities':[],'rows':[],'errors':[]};manifest=None
    try:
        check(version('playwright')=='1.62.0','pinned Playwright registry version mismatch');check(bool(result['display']),'native DISPLAY missing');result['window_manager']=command('xprop','-root','_NET_SUPPORTING_WM_CHECK');check('window id #' in result['window_manager'],'real window manager missing');manifest=dist_manifest();result['dist_sha256_manifest']=manifest;result['dist_manifest_sha256']=sha(json_bytes(manifest))
        with sync_playwright() as p:
            for name in ('firefox','webkit'):
                cap={};result['capabilities'].append(cap)
                try:one(p,name,'capability',cap)
                except Exception:
                    cap.update({'status':'UNOBSERVED_NATIVE_CAPABILITY','traceback':traceback.format_exc()});result['errors'].append({'browser':name,'kind':'capability','status':cap['status']});continue
                for kind in ('atlas','repo','ops'):
                    row={};result['rows'].append(row)
                    try:one(p,name,kind,row)
                    except Exception:
                        row.update({'status':'FAIL_OR_UNOBSERVED_NATIVE_VISIBILITY','traceback':traceback.format_exc()});result['errors'].append({'browser':name,'kind':kind,'status':row['status']})
    except Exception:result['errors'].append({'status':'ERROR','traceback':traceback.format_exc()})
    finally:
        result['dist_unchanged']=manifest is not None and dist_manifest()==manifest
        if not result['dist_unchanged']:result['errors'].append({'status':'DIST_CHANGED'})
        result['pass']=not result['errors'] and len(result['capabilities'])==2 and len(result['rows'])==6 and all(x['status']=='PASS' for x in result['capabilities']+result['rows']);OUT.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    return 0 if result['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
