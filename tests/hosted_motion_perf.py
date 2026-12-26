"""Portable hosted W6 exact generated-site normal-motion sampling. Browser-exclusive. rAF sampling
itself schedules a callback; intervals are observations, not presented frames.
No capture/screenshot during timing. Native browser/CDP metrics are lab-only."""
import argparse,json,time,threading,tempfile,statistics,math,hashlib,base64,collections,os,platform,traceback,subprocess,importlib.metadata
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
P=argparse.ArgumentParser();P.add_argument('--out',type=Path);P.add_argument('--executable',type=Path,default=os.environ.get('CHROMIUM_EXECUTABLE'));a=P.parse_args()
root=Path(__file__).resolve().parents[1];out=(a.out or root/'qualification/normal-motion').resolve();out.mkdir(parents=True,exist_ok=True)
dist=root/'dist';rows=[];lifecycle=[];traces=[];errors=[];failures=[];metadata={'platform':platform.platform(),'playwright_version':importlib.metadata.version('playwright'),'source_commit':os.environ.get('GITHUB_SHA'),'duration_ms':15000,'viewport_widths':[1440,390],'selection':'Playwright pinned default Chromium headless shell' if a.executable is None else 'Explicit Chromium executable override'}
try:metadata['git_head']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
except Exception:metadata['git_head']=None
duration=15000

def proc():
 try:return list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
 except (OSError,ValueError):return None
def host(b,e):
 if b is None or e is None:return {'before':b,'after':e,'steal_fraction':None,'status':'not measured'}
 ticks=[y-x for x,y in zip(b,e)];total=sum(ticks)
 return {'before':b,'after':e,'total_delta':total,'steal_delta':ticks[7],'steal_fraction':ticks[7]/total if total else None}
def save():
 (out/'results.json').write_text(json.dumps({'scope':'Generated-site hosted lab, native rAF callback intervals (not physical display FPS), native longtask observer and Chromium renderer counters. The observer itself schedules rAF in both conditions; geometry DOM sampling ~250ms. Memory checks snapshots, not a leak proof. No screenshots during timings. Explicitly not field data or native hidden-tab evidence.','metadata':metadata,'source_sha256':{str(p.relative_to(dist)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dist.rglob('*')) if p.is_file()},'rows':rows,'lifecycle':lifecycle,'trace_captures':traces,'page_errors':errors,'assertion_failures':failures},indent=2))
class H(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def end_headers(self):self.send_header('Cache-Control','no-store');super().end_headers()
SAMPLE="""async ({duration,mode})=>{
 const svg=document.querySelector('.atlas-figure-'+mode+' '+(innerWidth<=1000?'.atlas-mobile':'.atlas-desktop'));
 if(!svg)throw new Error('Visible SVG missing');
 const box=svg.getBoundingClientRect(),screenVisible=box.bottom>0&&box.top<innerHeight;
 const supported=PerformanceObserver.supportedEntryTypes||[];
 const longtasks=[],times=[],geom=[],obs=supported.includes('longtask')?new PerformanceObserver(l=>{for(const e of l.getEntries())if(e.startTime>=start)longtasks.push({startTime:e.startTime,duration:e.duration,name:e.name})}):null;
 let start=performance.now(),last=-Infinity,first=null,hidden=[],raf=0,lastTime=null;
 const shape=()=>[...svg.querySelectorAll('.atlas-gate-top,.atlas-gate-bottom,.atlas-result,.atlas-packet')].map(e=>[e.getAttribute('transform'),e.style.visibility]);
 const vis=()=>hidden.push({t:performance.now(),state:document.visibilityState});
 document.addEventListener('visibilitychange',vis);if(obs)obs.observe({type:'longtask'});
 const initial=shape();
 let watchdog=false;
 const run=()=>new Promise(resolve=>{let timer;const finish=t=>{clearTimeout(timer);resolve(t);};const frame=t=>{if(first===null)first=t;if(lastTime!==null)times.push(t-lastTime);lastTime=t;if(t-last>=250){geom.push({t,shape:shape()});last=t;}if(t-first>=duration)finish(t);else raf=requestAnimationFrame(frame);};timer=setTimeout(()=>{watchdog=true;cancelAnimationFrame(raf);finish(performance.now());},45000);raf=requestAnimationFrame(frame);});
 const end=await run();await new Promise(r=>setTimeout(r,50));if(obs){for(const e of obs.takeRecords())if(e.startTime>=start&&e.startTime<=end)longtasks.push({startTime:e.startTime,duration:e.duration,name:e.name});obs.disconnect();}
 cancelAnimationFrame(raf);document.removeEventListener('visibilitychange',vis);
 return {start,first,end,span_ms:first===null?null:end-first,watchdog,intervals_ms:times,geometry:geom,initial,ending:shape(),visibility:document.visibilityState,visibility_changes:hidden,screen_visible:screenVisible,svg_box:{x:box.x,y:box.y,w:box.width,h:box.height},preference:matchMedia('(prefers-reduced-motion: reduce)').matches,paused:document.documentElement.dataset.motionPaused,observer_supported:supported,longtasks:longtasks.filter(e=>e.startTime<=end),device_pixel_ratio:devicePixelRatio};
}"""
def cdp_metrics(cdp):
 return {x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
def digest_shape(pg,mode):
 return pg.evaluate("""mode=>[...document.querySelector('.atlas-figure-'+mode+' '+(innerWidth<=1000?'.atlas-mobile':'.atlas-desktop')).querySelectorAll('.atlas-gate-top,.atlas-gate-bottom,.atlas-result,.atlas-packet')].map(e=>[e.getAttribute('transform'),e.style.visibility])""",mode)
def scene(pg,mode):
 pg.locator('label[for=atlas-'+mode+']').click()
 pg.locator('.atlas-figure-'+mode+' svg:visible').scroll_into_view_if_needed()
 pg.mouse.move(1,1);pg.wait_for_timeout(350)
def pause(pg,on,mode):
 b=pg.locator('#section-motion')
 if pg.locator('html').get_attribute('data-motion-paused')!=str(on).lower():b.click()
 assert pg.locator('html').get_attribute('data-motion-paused')==str(on).lower()
 pg.locator('.atlas-figure-'+mode+' svg:visible').scroll_into_view_if_needed();pg.mouse.move(1,1);pg.wait_for_timeout(350)
def capture_trace(pg,cdp,width):
 # Intentionally separate from the rAF paired cohort: timeline tracing adds overhead.
 categories='devtools.timeline,blink.user_timing,disabled-by-default-devtools.timeline.frame'
 result={'width':width,'mode':'runtime','condition':'active','scope':'Separate bounded trace with capture overhead; not timing cohort. No screenshots.','categories':categories}
 complete=[];stream=None;running=False
 def on_complete(event):complete.append(event)
 cdp.on('Tracing.tracingComplete',on_complete)
 try:
  pause(pg,False,'runtime');scene(pg,'runtime')
  before=digest_shape(pg,'runtime');h0=proc()
  cdp.send('Tracing.start',{'categories':categories,'transferMode':'ReturnAsStream','streamFormat':'json'});running=True
  t0=time.monotonic();pg.wait_for_timeout(6000);end=time.monotonic()
  cdp.send('Tracing.end');running=False
  for _ in range(100):
   if complete:break
   pg.wait_for_timeout(100)
  if not complete:raise RuntimeError('No native tracingComplete event after 10s')
  stream=complete[0].get('stream')
  if not stream:raise RuntimeError('Tracing completion returned no stream')
  path=out/f'trace-{width}.json'
  with path.open('wb') as f:
   while True:
    chunk=cdp.send('IO.read',{'handle':stream,'size':262144})
    data=chunk.get('data','');f.write(base64.b64decode(data) if chunk.get('base64Encoded') else data.encode())
    if chunk.get('eof'):break
  cdp.send('IO.close',{'handle':stream});stream=None
  after=digest_shape(pg,'runtime');h1=proc()
  trace=json.loads(path.read_text());events=trace.get('traceEvents',[]);names=collections.Counter(e.get('name') for e in events)
  result.update({'status':'captured','trace_file':path.name,'trace_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'trace_bytes':path.stat().st_size,'capture_elapsed_s':end-t0,'host_cpu':host(h0,h1),'geometry_before':before,'geometry_after':after,'event_count':len(events),'event_counts':dict(names),'native_data_loss':complete[0].get('dataLossOccurred')})
  if not events or result['native_data_loss']:result['status']='EMPTY_OR_LOSSY TRACE: evidence gap'
 except Exception as e:
  result.update({'status':'UNSUPPORTED_OR_FAILED: evidence gap','error':str(e)})
 finally:
  if running:
   try:cdp.send('Tracing.end')
   except Exception:pass
  if stream:
   try:cdp.send('IO.close',{'handle':stream})
   except Exception:pass
  cdp.remove_listener('Tracing.tracingComplete',on_complete)
 traces.append(result);save();print('trace',width,result.get('status'),result.get('event_count'),flush=True)
def failure(scope,e,**detail):
 failures.append({'scope':scope,'error':str(e),'traceback':traceback.format_exc(),**detail});save()
 print('FAIL',scope,str(e),flush=True)
def row_summary(times):
 if not times:return {'count':0,'median_ms':None,'p95_ms':None,'max_ms':None,'over_50ms':0}
 return {'count':len(times),'median_ms':statistics.median(times),'p95_ms':times[max(0,math.ceil(len(times)*.95)-1)],'max_ms':max(times),'over_50ms':sum(x>50 for x in times)}
assert dist.is_dir(),'Build genuine dist before qualification'
save()
try:
 with tempfile.TemporaryDirectory() as tmp:
  Path(tmp,'Portfolio').symlink_to(dist,target_is_directory=True)
  srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=tmp));threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}/Portfolio/'
  try:
   with sync_playwright() as pw:
    launch={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    if a.executable:launch['executable_path']=str(Path(a.executable).resolve())
    with pw.chromium.launch(**launch) as b:
     metadata['browser_version']=b.version
     bc=b.new_browser_cdp_session()
     metadata['native_browser_version']=bc.send('Browser.getVersion')
     try:metadata['actual_process_executable']=bc.send('Browser.getBrowserCommandLine')['arguments'][0]
     except Exception as e:metadata['actual_process_executable_status']='not observed: '+str(e)
     save()
     for width in [1440,390]:
      ctx=None
      try:
       ctx=b.new_context(viewport={'width':width,'height':900 if width>1000 else 844},reduced_motion='no-preference');pg=ctx.new_page();pg.set_default_timeout(15000);pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(url,wait_until='load')
       cdp=ctx.new_cdp_session(pg);cdp.send('Performance.enable')
       for mode,order in [('program',[False,True]),('runtime',[True,False])]:
        for paused in order:
         row={'browser':b.version,'width':width,'mode':mode,'condition':'paused' if paused else 'active'}
         try:
          scene(pg,mode);pause(pg,paused,mode)
          before=cdp_metrics(cdp);h0=proc();t0=time.monotonic()
          r=pg.evaluate(SAMPLE,{'duration':duration,'mode':mode})
          elapsed=time.monotonic()-t0;h1=proc();after=cdp_metrics(cdp)
          times=sorted(r['intervals_ms']);states={json.dumps(g['shape']) for g in r['geometry']};delta={k:after[k]-before[k] for k in before.keys()&after.keys()}
          row.update({'sample':r,'wall_elapsed_s':elapsed,'host_cpu':host(h0,h1),'frame_interval_summary':row_summary(times),'distinct_geometry_states':len(states),'cdp_before':before,'cdp_after':after,'cdp_delta':delta})
          assert r['span_ms'] is not None and r['span_ms']>=duration and not r['watchdog'] and r['screen_visible'] and not r['preference'] and not r['visibility_changes'] and r['visibility']=='visible'
          assert r['paused']==str(paused).lower(), 'Actual motion control inconsistent with measurement condition'
          assert (len(states)==1 and r['initial']==r['ending']) if paused else len(states)>2
          assert 'longtask' in r['observer_supported'],'Native longtask observer unavailable'
          row['measurement_assertions']='PASS; not smoothness or FPS acceptance'
         except Exception as e:
          row['measurement_assertions']='FAIL_OR_INCOMPLETE';failure('timing row',e,width=width,mode=mode,condition=row['condition'])
         finally:
          rows.append(row);save();print(width,mode,paused,row.get('frame_interval_summary'),row['measurement_assertions'],flush=True)
       capture_trace(pg,cdp,width)
       if traces[-1]['status']!='captured':failures.append({'scope':'trace','width':width,'error':traces[-1]['status']});save()
       # Actual offscreen/away/back; not native hidden tab or leak proof.
       for i in range(3):
        row={'browser':b.version,'width':width,'cycle':i+1}
        try:
         pause(pg,False,'runtime');scene(pg,'runtime')
         pg.locator('footer').scroll_into_view_if_needed();pg.wait_for_timeout(350)
         off0=digest_shape(pg,'runtime');pg.wait_for_timeout(600);off1=digest_shape(pg,'runtime')
         row.update({'offscreen_geometry':[off0,off1],'offscreen_equal':off0==off1})
         assert off0==off1,('offscreen changed',i)
         before=cdp_metrics(cdp);pg.goto(url+'profile/',wait_until='load');alt=cdp_metrics(cdp);absent=pg.locator('.premium-atlas').count()==0
         row.update({'atlas_absent_profile':absent,'cdp_pre':before,'cdp_away':alt})
         assert absent
         pg.go_back(wait_until='load');scene(pg,'runtime')
         next0=digest_shape(pg,'runtime');pg.wait_for_timeout(650);next1=digest_shape(pg,'runtime');end=cdp_metrics(cdp)
         row.update({'restored_geometry':[next0,next1],'restored_changes':next0!=next1,'navigation_type':pg.evaluate('performance.getEntriesByType("navigation")[0]?.type'),'cdp_return':end})
         assert next0!=next1
         row['status']='PASS'
        except Exception as e:
         row['status']='FAIL_OR_INCOMPLETE';failure('lifecycle',e,width=width,cycle=i+1)
         # Restore the known entry URL for the next independent, predeclared cycle.
         try:pg.goto(url,wait_until='load')
         except Exception as restore:failure('lifecycle restoration',restore,width=width,cycle=i+1)
        finally:lifecycle.append(row);save()
      except Exception as e:failure('viewport setup',e,width=width)
      finally:
       if ctx:ctx.close()
  finally:srv.shutdown();srv.server_close()
except Exception as e:failure('browser/runner',e)
finally:
 for row in rows:
  if row.get('host_cpu',{}).get('steal_fraction') is None:failures.append({'scope':'host CPU missing','width':row.get('width'),'mode':row.get('mode'),'condition':row.get('condition')})
 for trace in traces:
  counts=trace.get('event_counts',{})
  if trace.get('host_cpu',{}).get('steal_fraction') is None or not any(counts.get(k,0)>0 for k in ('Layout','UpdateLayoutTree','Paint','DrawFrame','BeginFrame')) or trace.get('native_data_loss') is True:
   failures.append({'scope':'incomplete native rendering trace','width':trace.get('width'),'status':trace.get('status')})
 metadata['measurement_complete']=(len(rows)==8 and len(lifecycle)==6 and len(traces)==2 and not failures and not errors)
 metadata['acceptance_scope']='Measurement and actual functional assertions only; no speed or quality score, no physical display/field metric, no native hidden-tab pass.'
 save()
print('MEASUREMENT COMPLETE' if metadata['measurement_complete'] else 'MEASUREMENT INCOMPLETE',len(rows),'timing rows',len(lifecycle),'navigation cycles',len(traces),'traces',flush=True)
raise SystemExit(0 if metadata['measurement_complete'] else 1)
