import unittest, subprocess, sys, json, re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.links=[];self.errors=[];self.titles=0;self.h1=0;self.labels=[];self.elements=[];self.meta=[];self.in_head=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.elements.append((tag,a))
  if tag=='head':self.in_head=True
  self.titles+=tag=='title' and self.in_head;self.h1+=tag=='h1'
  if 'id' in a:
   if a['id'] in self.ids:self.errors.append('duplicate id '+a['id'])
   self.ids.add(a['id'])
  if tag=='label' and 'for' in a:self.labels.append(a['for'])
  if tag=='meta':self.meta.append(a)
  for k in ('href','src'):
   if k in a:self.links.append((tag,a[k]))
 def handle_endtag(self,tag):
  if tag=='head':self.in_head=False
class Qualification(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True)
  cls.pages={}
  for f in DIST.rglob('*.html'):
   p=Parser();p.feed(f.read_text());cls.pages[f]=p
 def test_nine_routes(self):self.assertEqual(len(self.pages),9)
 def test_one_heading_and_title(self):
  for f,p in self.pages.items():
   with self.subTest(f=f):self.assertEqual((p.titles,p.h1),(1,1));self.assertFalse(p.errors)
 def test_links_and_anchors(self):
  count=0
  for f,p in self.pages.items():
   for tag,raw in p.links:
    u=urlsplit(raw)
    if u.scheme or u.netloc:continue
    if u.path.startswith('/Portfolio/'):
     target=DIST/unquote(u.path.removeprefix('/Portfolio/'))
     if u.path.endswith('/'):target=target/'index.html'
    elif not u.path:target=f
    else:self.fail('Bad base '+raw)
    with self.subTest(f=f,raw=raw):
     self.assertTrue(target.is_file())
     if u.fragment and target in self.pages:self.assertIn(unquote(u.fragment),self.pages[target].ids)
    count+=1
  print('Internal link/asset references checked:',count)
 def test_labels_and_landmarks(self):
  for f,p in self.pages.items():
   with self.subTest(f=f):
    self.assertTrue(set(p.labels)<=p.ids)
    self.assertTrue(any(tag=='html' and a.get('lang')=='en' for tag,a in p.elements))
    self.assertTrue(any(tag=='main' and a.get('id')=='main' for tag,a in p.elements))
    self.assertTrue(any(tag=='nav' and a.get('aria-label') for tag,a in p.elements))
 def test_no_remote_runtime(self):
  for f,p in self.pages.items():
   for tag,raw in p.links:
    if tag in {'script','img','iframe','link'} and urlsplit(raw).netloc:
     self.assertTrue(tag=='link' and raw.startswith('https://yashaskn8.github.io/Portfolio/'))
 def test_claims_are_bounded(self):
  p=(DIST/'repolens/index.html').read_text()
  self.assertIn('Restricted source',p);self.assertIn('not a live engine',p)
  self.assertNotRegex(p,r'\b\d+/164\b')
  p=(DIST/'opsblaze/index.html').read_text()
  self.assertIn('not RCA accuracy',p);self.assertIn('not production efficacy',p)
  self.assertNotIn('production-proven system',p)
 def test_evidence_denominators(self):
  data=json.loads((DIST/'evidence.json').read_text())
  rows=data['opsblaze']['measurements']
  self.assertEqual([(r['numerator'],r['denominator']) for r in rows],[(9,43),(7,43),(22,43),(33,43),(0,9),(0,1),(150,150)])
  self.assertTrue(all(0<=r['numerator']<=r['denominator'] and r['source'].startswith('https://github.com/yashaskn8/OpsBlaze/') for r in rows))
 def test_privacy_no_private_identity(self):
  for f in DIST.rglob('*'):
   if f.is_file():
    t=f.read_text(errors='replace')
    self.assertNotRegex(t,r'(?i)(-----BEGIN .*PRIVATE KEY-----|gh[pousr]_[a-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|[\w.+-]+@(?:gmail|outlook|yahoo)\.com)')
    self.assertNotRegex(t,r'RepoLens/(?:blob|tree|commit)/[0-9a-f]{40}')
 def test_seo(self):
  for f,p in self.pages.items():
   self.assertTrue(any(a.get('name')=='description' for a in p.meta))
   self.assertTrue(any(a.get('property')=='og:title' for a in p.meta))
  self.assertTrue((DIST/'sitemap.xml').is_file())
 def test_wave2_professional_sections(self):
  home=(DIST/'index.html').read_text()
  self.assertIn('AI &amp; <em>systems engineering.',home);self.assertIn('Featured engineering projects',home);self.assertIn('Client/API contract walkthrough',home);self.assertIn('durable, approval-gated recovery simulations',home);self.assertIn('150/150',(DIST/'opsblaze/index.html').read_text());self.assertIn('9/43',(DIST/'opsblaze/index.html').read_text())
  for project in ('repolens','opsblaze'):
   t=(DIST/project/'index.html').read_text();self.assertIn('Case study sections',t);self.assertIn('30-second summary',t)
  self.assertIn('100/101', (DIST/'opsblaze/index.html').read_text())
 def test_wave2_evidence_map(self):
  t=(DIST/'evidence/index.html').read_text()
  self.assertIn('Public architecture source map',t)
  self.assertIn('/Portfolio/opsblaze/#component-5',t)
 def test_hour1_recruiter_evidence_path(self):
  home=(DIST/'index.html').read_text();profile=(DIST/'profile/index.html').read_text()
  for path in ('/Portfolio/repolens/#demo','/Portfolio/opsblaze/#engineering-decisions','/Portfolio/opsblaze/#benchmarks'):
   self.assertIn(path,home)
  self.assertIn('id="review-path"',profile);self.assertIn('/Portfolio/opsblaze/#benchmark-insights',profile)
  rep=(DIST/'repolens/index.html').read_text();self.assertIn('Reproduce the public contract walkthrough',rep)
  self.assertIn('The restricted engine evaluation is separate from the public walkthrough.',rep)
  ops=(DIST/'opsblaze/index.html').read_text();self.assertIn('5/27 to 7/27',ops);self.assertIn('2/16',ops)
  self.assertIn('FRESH_EVALUATION_MANIFEST.json',ops)
  c=json.loads((DIST/'evidence.json').read_text())['opsblaze']['published_system_comparison'];self.assertEqual(c['bank']['candidate_top1']+c['telecom']['candidate_top1'],9);self.assertEqual(c['bank']['incumbent_top1']+c['telecom']['incumbent_top1'],7);self.assertEqual(c['bank']['denominator']+c['telecom']['denominator'],43)
  self.assertNotIn('UNPUBLISHED',(DIST/'writing/index.html').read_text())
 def test_hour2_competency_evidence(self):
  profile=(DIST/'profile/index.html').read_text()
  self.assertEqual(profile.count('class="competency-row"'),6)
  self.assertIn('Not demonstrated',profile);self.assertIn('they do not assign individual implementation credit.',profile)
  self.assertIn('Validated incident requests and a versioned status view',profile)
  self.assertIn('/Portfolio/profile/#review-path',(DIST/'index.html').read_text())
  self.assertIn('/Portfolio/profile/#competencies',(DIST/'evidence/index.html').read_text())
  rows=json.loads((DIST/'evidence.json').read_text())['competencies']
  self.assertEqual(len(rows),6);self.assertEqual(rows[-1]['verification'],'Not demonstrated');self.assertEqual(rows[-1]['sources'],[])
  self.assertTrue(all(row['sources'] for row in rows[:-1]))
  self.assertIn('Candidate top-1: <strong>9/43</strong>',(DIST/'opsblaze/index.html').read_text())
 def test_demo_methodology_scope(self):
  page=(DIST/'repolens/index.html').read_text()
  self.assertIn('Four authored request payloads, two revisions and two contract states yield 16 finite UI configurations.',page)
  self.assertIn('no HTTP request or RepoLens engine runs.',page)
  self.assertIn('id="toy-payload-code"',page);self.assertIn('<tr><th scope="row">quantity</th><td>Match</td><td>Mismatch</td></tr>',page);self.assertIn('<tr><th scope="row">units</th><td>Mismatch</td><td>Match</td></tr>',page);self.assertIn('<tr><th scope="row">quantity, units</th><td>Match</td><td>Match</td></tr>',page);self.assertIn('<tr><th scope="row">note</th><td>Mismatch</td><td>Mismatch</td></tr>',page)
  self.assertIn('id="toy-operator-code"',page)
  wrappers=[attrs for tag,attrs in self.pages[DIST/'repolens/index.html'].elements if tag=='div' and 'demo-controls' in attrs.get('class','').split()]
  self.assertEqual(len(wrappers),1);self.assertIn('hidden',wrappers[0]);self.assertIn('js-only',wrappers[0]['class'].split())
 def test_v4_recorded_demo_evidence(self):
  manifest=json.loads((DIST/'evidence.json').read_text())
  recorded=manifest['opsblaze']['recorded_walkthrough']
  self.assertEqual(recorded['scenario_rows'],['P05','P06','P07','P13'])
  self.assertTrue(recorded['source'].endswith('/TITAN_LIVE_PROMETHEUS_QUALIFICATION.json'))
  self.assertIn('P13 is separate',recorded['scope'])
  ops=(DIST/'opsblaze/index.html').read_text()
  self.assertIn('Recorded controlled laboratory results',ops);self.assertIn('P13  no ranked root | abstained',ops)
  self.assertIn('P13 is a separate case, not a modified P06 observation.',ops)
  repo=(DIST/'repolens/index.html').read_text()
  self.assertNotIn('original arithmetic example',repo);self.assertNotIn('Fixed public arithmetic illustration',repo)
  self.assertIn('Only required-key presence is checked.',repo);self.assertIn('<span>02 / Inspect</span><strong>API</strong>',repo);self.assertIn('<span>03 / Compare</span><strong>Rule</strong>',repo);self.assertIn('Client request builder (illustrative)',repo)
 def test_hour3_benchmark_receipt_and_scope(self):
  p=(DIST/'opsblaze/index.html').read_text()
  self.assertIn('34/43 first-rank misses',p)
  self.assertIn('incumbent per-case ranks are not in this artifact',p)
  self.assertIn('not proof of a code regression',p)
  self.assertIn('Native qualification run',p);self.assertIn('Published case ranks',p)
  row=p.split('<tr data-kind="integration">')[1].split('</tr>')[0]
  self.assertNotIn('class="bar"',row)
  e=json.loads((DIST/'evidence.json').read_text())['opsblaze']['published_row_receipt']
  self.assertEqual((e['candidate_unique_rows'],e['candidate_top1_misses'],e['candidate_outside_top5']),(43,34,10))
  self.assertFalse(e['incumbent_per_case_rows_available'])
  import runpy
  checker=runpy.run_path(str(ROOT/'scripts/recount_published_ranks.py'))
  self.assertEqual(e['manifest_sha256'],checker['MANIFEST']);self.assertEqual(e['report_sha256'],checker['REPORT'])
  with self.assertRaises(ValueError):checker['recount'](b'{}',b'{}')
 def test_hour4_native_measurement_tables(self):
  ops=(DIST/'opsblaze/index.html').read_text().split('<table class="benchmark-table">')[1].split('</table>')[0]
  self.assertEqual(ops.count('scope="col"'),2);self.assertEqual(ops.count('scope="row"'),7)
  self.assertEqual(ops.count('class="measurement-source"'),7);self.assertEqual(ops.count('class="bar"'),4)
  self.assertEqual(ops.count('class="measurement-scope"'),7)
  repo=(DIST/'repolens/index.html').read_text()
  self.assertIn('href="#demo">Try the worked example',repo)
  self.assertLess(repo.index('A cart request builder still sends quantity'),repo.index('id="toy-operator-code"'))
 def test_hour5_interaction_fallback(self):
  e=(DIST/'evidence/index.html').read_text()
  self.assertEqual(e.count('data-search='),19)
  self.assertIn('id="search-clear"',e);self.assertIn('all topic links are available',e)
  o=(DIST/'opsblaze/index.html').read_text();r=(DIST/'repolens/index.html').read_text()
  self.assertIn('Copy shown observations',o);self.assertIn('Copy selected contract example',r)
  self.assertIn('All seven measurements are shown',o);self.assertIn('a fixed example is shown',r)
  for page in (o,r):
   self.assertIn('class="copy-status" role="status" aria-atomic="true"',page)
 def test_hour6_static_asset_budget(self):
  import runpy
  budget=runpy.run_path(str(ROOT/'scripts/check_asset_budget.py'))
  sizes=budget['measure']();self.assertEqual(len(sizes),9)
  self.assertTrue(all(0<n<=budget['LIMITS'][r] for r,n in sizes.items()))
 def test_hour7_claim_provenance(self):
  manifest=json.loads((DIST/'evidence.json').read_text())
  rows=manifest['claim_register'];self.assertEqual([r['id'] for r in rows],['public-ui','reported-ranking','controlled-ci','architecture','individual-attribution'])
  page=(DIST/'evidence/index.html').read_text();self.assertIn('id="claim-register"',page)
  for row in rows:
   self.assertTrue(all(row.get(k) for k in ('claim','kind','scope','limit','sources')))
   self.assertIn('id="claim-'+row['id']+'"',page)
   for src in row['sources']:self.assertIn(src['url'],page)
  current=manifest['repolens']['public_illustration'];self.assertEqual(current['ui_configurations'],16);self.assertIn('required-key presence only',current['scope_of_count']);self.assertNotIn('prior_qualification_run',current);demo=manifest['repolens']['historical_arithmetic_illustration'];self.assertEqual(demo['ui_configurations'],16)
  self.assertEqual(demo['prior_qualified_website_commit'],'b362617047f12c14035ad146110e369dbdc26b76')
  self.assertTrue(demo['source'].endswith('/public/app.js'));self.assertTrue(demo['test_specification'].endswith('/tests/browser.py'))
  self.assertTrue(demo['prior_qualification_run'].endswith('/51680318679'))
  self.assertIn('Not independently established',rows[-1]['kind'])
  self.assertIn('/Portfolio/evidence/#claim-register',(DIST/'repolens/index.html').read_text())
  self.assertNotIn('/Portfolio/blob/main/scripts/recount_published_ranks.py',(DIST/'opsblaze/index.html').read_text())
 def test_review_page_contents_and_evidence_labels(self):
  for route,navid,sections,returns in [('evidence','evidence-contents',('provenance','claim-register','topic-search','source-map'),2),('profile','profile-contents',('contact','review-path','open-source','engineering-record','competencies','availability'),1)]:
   html=(DIST/route/'index.html').read_text();page=self.pages[DIST/route/'index.html']
   nav=[a for tag,a in page.elements if tag=='nav' and a.get('id')==navid];self.assertEqual(len(nav),1);self.assertEqual(nav[0].get('tabindex'),'-1')
   content=html.split(f'id="{navid}"',1)[1].split('</nav>',1)[0]
   for target in sections:self.assertIn(f'href="#{target}"',content)
   self.assertEqual(len([1 for tag,href in page.links if tag=='a' and href=='#'+navid]),returns)
  e=(DIST/'evidence/index.html').read_text();self.assertEqual(e.count('class="claim-scope"'),5);self.assertEqual(e.count('class="claim-limit"'),5)
  self.assertIn('Evidence scope',e);self.assertIn('Verification boundary',e)
  profile=(DIST/'profile/index.html').read_text();self.assertEqual(profile.count('class="competency-description"'),6)
  self.assertIn('class="review-path-grid"',profile)
 def test_architecture_fragment_targets_native_summary(self):
  for route,total in [('repolens',4),('opsblaze',5)]:
   page=self.pages[DIST/route/'index.html']
   for i in range(1,total+1):
    self.assertEqual([a for tag,a in page.elements if a.get('id')==f'component-{i}'],[{'id':f'component-{i}'}])
    self.assertTrue(any(tag=='summary' and a.get('id')==f'component-{i}' for tag,a in page.elements))
    self.assertTrue(any(tag=='details' and a.get('id')==f'component-panel-{i}' for tag,a in page.elements))
 def test_hour7_distinct_commit_roles(self):
  m=json.loads((DIST/'evidence.json').read_text());op=m['opsblaze'];rows=op['measurements']
  incumbent=next(r for r in rows if r['metric']=='Incumbent top-1')
  self.assertIsNone(incumbent['commit']);self.assertEqual(incumbent['commit_role'],'incumbent_identity_not_established')
  self.assertIsNone(op['incumbent_engine_identity'])
  self.assertTrue(all(r['report_source_commit']==op['source_snapshot'] for r in rows if r['unit']=='ranking'))
  self.assertTrue(all(r['commit']==op['evaluated_candidate_commit'] for r in rows if r['commit_role']=='candidate_engine'))
  self.assertEqual(next(r['commit'] for r in rows if r['unit']=='integration'),op['ci_head_commit'])
  self.assertEqual(len(op['native_jobs']),5);self.assertEqual(sum(j['denominator'] for j in op['native_jobs']),150)
  ops=(DIST/'opsblaze/index.html').read_text()
  for job in op['native_jobs']:self.assertIn(job['source'],ops)
  self.assertIn(op['published_row_receipt']['recount_source'],ops)
  self.assertIn('python recount_published_ranks.py TITAN_OMEGA_IX_FRESH_EVALUATION_RESULTS.json TITAN_OMEGA_IX_FRESH_EVALUATION_MANIFEST.json',ops)
  self.assertIn('Not independently established',m['profile']['individual_authorship'])
  self.assertIn('/blob/b700887defdd293356d315c458bb83ba23e61573/README.md',m['profile']['public_identity_source'])
  page=(DIST/'evidence/index.html').read_text()
  self.assertLess(page.index('id="claim-register"'),page.index('id="topic-search"'))
  self.assertIn('View machine-readable evidence (JSON)',page)
 def test_hour8_exact_output_inventory(self):
  expected={'index.html','repolens/index.html','opsblaze/index.html','writing/index.html','evidence/index.html','profile/index.html','privacy/index.html','accessibility/index.html','404.html','hero-motion.js','app.js','mark.svg','social-opsblaze.png','social-repolens.png','social.png','social.svg','style.css','policy.css','editorial.css','home-base.css','repolens-base.css','project-base.css','home.css','writing.css','repolens.css','repolens.js','opsblaze.css','opsblaze.js','hero-sculpture-480.webp','hero-sculpture-960.webp','hero-sculpture-1280.webp','robots.txt','sitemap.xml','evidence.json','.nojekyll'}
  self.assertEqual({f.relative_to(DIST).as_posix() for f in DIST.rglob('*') if f.is_file()},expected)
  self.assertEqual((DIST/'.nojekyll').read_bytes(),b'')
 def test_hour8_unexpected_artifacts_rejected(self):
  import tempfile,shutil
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); shutil.copyfile(ROOT/'build.py',root/'build.py');shutil.copytree(ROOT/'public',root/'public');(root/'scripts').mkdir();shutil.copyfile(ROOT/'scripts/generate_policy_css.py',root/'scripts/generate_policy_css.py');shutil.copyfile(ROOT/'scripts/reading-motion.js',root/'scripts/reading-motion.js')
   args=[sys.executable,str(root/'build.py')]
   self.assertEqual(subprocess.run(args,capture_output=True).returncode,0)
   for relative in ('public/unreviewed.txt','dist/stale.txt','dist/repolens/stale.txt'):
    with self.subTest(relative=relative):
     path=root/relative; path.write_text('harmless test fixture')
     result=subprocess.run(args,capture_output=True,text=True)
     self.assertNotEqual(result.returncode,0);self.assertIn('Unexpected artifact entry',result.stderr)
     path.unlink()
   link=root/'dist/repolens/linked.txt';link.symlink_to(root/'public/style.css')
   result=subprocess.run(args,capture_output=True,text=True)
   self.assertNotEqual(result.returncode,0);self.assertIn('Unexpected artifact entry',result.stderr);link.unlink()
   (root/'dist/.nojekyll').write_text('stale marker')
   self.assertEqual(subprocess.run(args,capture_output=True).returncode,0)
   self.assertEqual((root/'dist/.nojekyll').read_bytes(),b'')
   (root/'public/style.css').unlink()
   result=subprocess.run(args,capture_output=True,text=True)
   self.assertNotEqual(result.returncode,0);self.assertIn('Missing expected artifact',result.stderr)
 def test_hour8_privacy_and_methodology_copy(self):
  self.assertIn('not data redaction',(DIST/'repolens/index.html').read_text())
  self.assertIn('not the original full-task benchmark score',(DIST/'opsblaze/index.html').read_text())
  self.assertIn('Download raw file control',(DIST/'opsblaze/index.html').read_text())
  privacy=(DIST/'privacy/index.html').read_text()
  self.assertIn('logs and stores visitor IP addresses',privacy)
  self.assertIn('does not submit their inputs',privacy)
 def test_hour9_recruiter_review_and_discovery(self):
  home=(DIST/'index.html').read_text();profile=(DIST/'profile/index.html').read_text()
  rail=home.split('<aside class="hero-brief premium-work-index"',1)[1].split('</aside>',1)[0];self.assertIn('href="/Portfolio/repolens/#demo"',rail);self.assertIn('href="/Portfolio/opsblaze/#demo"',rail);self.assertIn('Trace API contract',rail);self.assertIn('Replay an incident',rail)
  self.assertLess(profile.index('id="review-path"'),profile.index('id="competencies"'))
  self.assertIn('Connect on LinkedIn',profile);self.assertIn('Explore my GitHub',profile)
  e=self.pages[DIST/'evidence/index.html']
  result_links={a.get('href') for tag,a in e.elements if tag=='a'}
  for path in ('/Portfolio/evidence/#claim-register','/Portfolio/evidence/#source-map','/Portfolio/privacy/','/Portfolio/accessibility/'):
   self.assertIn(path,result_links)
  self.assertIn('published candidate ranked the labeled component first in 9/43 cases (34 misses)',(DIST/'opsblaze/index.html').read_text())
 def test_hour10_agentic_gap_and_transfer(self):
  profile=(DIST/'profile/index.html').read_text()
  self.assertLess(profile.index('id="transferable-patterns"'),profile.index('id="agentic-gaps"'))
  self.assertLess(profile.index('Structured interfaces'),profile.index('Not demonstrated'))
  self.assertIn('Evidence still needed (learning goals, not completed work)',profile)
  self.assertIn('neither framework is claimed as an implemented dependency',profile)
  self.assertIn('/Portfolio/repolens/#proposal-vs-proof',profile)
  self.assertIn('/Portfolio/opsblaze/#workflow-controls',profile)
  e=(DIST/'evidence/index.html').read_text()
  self.assertIn('runtime agent skills learning goals memory model integration planning context trajectory coordination',e)
  self.assertEqual(e.count('data-search='),19)
  self.assertIn('conceptual, not implemented',(DIST/'repolens/index.html').read_text())
  self.assertIn('historical test specifications using stub activities',(DIST/'opsblaze/index.html').read_text())
  m=json.loads((DIST/'evidence.json').read_text())['competencies']
  self.assertEqual(len(m),6);self.assertEqual(m[-1]['verification'],'Not demonstrated');self.assertEqual(m[-1]['sources'],[])
 def test_hour11_recount_semantics(self):
  import runpy, copy
  check=runpy.run_path(str(ROOT/'scripts/recount_published_ranks.py'))
  # Synthetic, independently specified arithmetic; not published cases.
  rows=[dict(case_id='a',system='One',date='d1',fault='f1',rank=1,candidate_count=6,in_candidates=True),
        dict(case_id='b',system='One',date='d2',fault='f2',rank=4,candidate_count=6,in_candidates=True),
        dict(case_id='c',system='Two',date='d3',fault='f1',rank=2,candidate_count=6,in_candidates=True),
        dict(case_id='d',system='Two',date='d3',fault='f2',rank=6,candidate_count=6,in_candidates=True)]
  m=dict(total_preregistered_cases=4,preregistered_partitions=[dict(system='One',dates=['d1','d2'],expected_cases=2),dict(system='Two',dates=['d3'],expected_cases=2)])
  one=dict(cases=2,top1_hits=1,top1=.5,top3=.5,mrr=.625)
  two=dict(cases=2,top1_hits=0,top1=0.,top3=.5,mrr=.3333)
  f1=dict(cases=2,top1_hits=1,top1=.5,top3=1.,mrr=.75)
  f2=dict(cases=2,top1_hits=0,top1=0.,top3=0.,mrr=.2083)
  report=dict(per_case_candidate_details=rows,provenance={'One/d1':{'cases_extracted':1},'One/d2':{'cases_extracted':1},'Two/d3':{'cases_extracted':2}},results_by_algorithm={check['CANDIDATE']:dict(cases=4,top1_hits=1,top3_hits=2,top1=.25,top3=.5,top5=.75,mrr=.4792,by_system={'One':one,'Two':two},by_fault={'f1':f1,'f2':f2})})
  result=check['summarize'](report,m)
  self.assertEqual((result['candidate_unique_rows'],result['top1'],result['top3'],result['top5'],result['first_rank_misses'],result['outside_top5']),(4,1,2,3,3,1))
  self.assertAlmostEqual(result['mean_reciprocal_rank'],23/48)
  self.assertEqual(result['partitions'],{'One/d1':1,'One/d2':1,'Two/d3':2})
  self.assertEqual(result['by_system']['Two']['top5'],1);self.assertEqual(result['by_fault']['f2']['top1'],0)
  def reject(label, change):
   r,mm=copy.deepcopy(report),copy.deepcopy(m);change(r,mm)
   with self.subTest(control=label),self.assertRaises(ValueError):check['summarize'](r,mm)
  for rank in (0,-1,True,1.5,'1',7):
   reject('bad rank '+repr(rank),lambda r,mm: r['per_case_candidate_details'][0].update(rank=rank))
  reject('duplicate',lambda r,mm:r['per_case_candidate_details'][1].update(case_id='a'))
  reject('missing row',lambda r,mm:r['per_case_candidate_details'].pop())
  reject('missing candidate',lambda r,mm:r['per_case_candidate_details'][0].update(in_candidates=False))
  reject('wrong date',lambda r,mm:r['per_case_candidate_details'][0].update(date='other'))
  reject('wrong system count',lambda r,mm:mm['preregistered_partitions'][0].update(expected_cases=3))
  reject('wrong extraction count',lambda r,mm:r['provenance']['One/d1'].update(cases_extracted=2))
  reject('incorrect group count',lambda r,mm:r['results_by_algorithm'][check['CANDIDATE']]['by_system']['One'].update(top1_hits=2))
  reject('incorrect aggregate rate',lambda r,mm:r['results_by_algorithm'][check['CANDIDATE']].update(top5=.5))
  reject('unexpected partition',lambda r,mm:r['provenance'].update(extra={'cases_extracted':0}))
 def test_hour11_pinned_digest_controls(self):
  import hashlib,runpy,unittest.mock
  check=runpy.run_path(str(ROOT/'scripts/recount_published_ranks.py'))
  manifest=b'{}';report=b'{"manifest_sha256":"wrong"}'
  with unittest.mock.patch.dict(check['recount'].__globals__,{'REPORT':hashlib.sha256(report).hexdigest(),'MANIFEST':hashlib.sha256(manifest).hexdigest()}):
   for rr,mm in ((report+b' ',manifest),(report,manifest+b' ')):
    with self.assertRaisesRegex(ValueError,'pinned artifact'):check['recount'](rr,mm)
   with self.assertRaisesRegex(ValueError,'Manifest receipt mismatch'):check['recount'](report,manifest)
 def test_hour11_public_methodology_scope(self):
  html=(DIST/'opsblaze/index.html').read_text()
  incumbent=html.split('Incumbent top-1</span>',1)[1].split('</tr>',1)[0]
  self.assertIn('Published aggregate',incumbent);self.assertNotIn('Published case ranks',incumbent)
  self.assertIn('supplied incident/injection time',html);self.assertIn('not independent incident detection, onset discovery or time-to-diagnosis',html)
  self.assertIn('do not establish original dataset completeness',html)
  import hashlib
  receipt=json.loads((DIST/'evidence.json').read_text())['opsblaze']['published_row_receipt']
  self.assertIn('/blob/a38ff19d79e7851984c0505900c34e638d835c39/',receipt['recount_source'])
  self.assertEqual(receipt['extended_check']['checker_sha256'],hashlib.sha256((ROOT/'scripts/recount_published_ranks.py').read_bytes()).hexdigest())
  c=receipt['extended_check'];self.assertEqual(sum(c['partitions'].values()),43)
  self.assertEqual([c['candidate_by_system'][x]['top1'] for x in ['Bank','Telecom']],[7,2])
  self.assertEqual(sum(x['cases'] for x in c['candidate_network_fault_groups'].values()),10)
  self.assertEqual(sum(x['top1'] for x in c['candidate_network_fault_groups'].values()),0)
  self.assertIn('pinned website qualification instructions',(DIST/'repolens/index.html').read_text())
 def test_hour12_section_index_complete(self):
  for route in ('repolens','opsblaze'):
   html=(DIST/route/'index.html').read_text()
   nav=html.split('<nav class="case-index"',1)[1].split('</nav>',1)[0]
   links=re.findall(r'href="#([^"]+)"',nav)
   sections=[a['id'] for tag,a in self.pages[DIST/route/'index.html'].elements if tag=='section' and 'section' in a.get('class','').split() and 'id' in a]
   self.assertEqual(links,sections,route)
 def test_hour12_recount_command_and_inputs(self):
  html=(DIST/'opsblaze/index.html').read_text()
  steps=html.split('<h3 id="recount-published-rows">',1)[1].split('<pre id="recount-command">',1)[0].split('<ol class="review-steps">',1)[1]
  self.assertEqual(steps.count('<li>'),3)
  for name in ('TITAN_OMEGA_IX_FRESH_EVALUATION_RESULTS.json','TITAN_OMEGA_IX_FRESH_EVALUATION_MANIFEST.json','recount_published_ranks.py'):self.assertIn(name,steps)
  self.assertIn('a38ff19d79e7851984c0505900c34e638d835c39',steps)
  self.assertIn('<pre id="recount-command"><code>python recount_published_ranks.py TITAN_OMEGA_IX_FRESH_EVALUATION_RESULTS.json TITAN_OMEGA_IX_FRESH_EVALUATION_MANIFEST.json</code></pre>',html)
 def test_note_contextual_evidence(self):
  html=(DIST/'writing/index.html').read_text()
  expected=[('repolens/#demo','repolens/#evaluation'),('opsblaze/#engineering-decisions','opsblaze/#architecture'),('opsblaze/#benchmarks','opsblaze/#benchmark-insights'),('opsblaze/#workflow-controls','opsblaze/#engineering-decisions')]
  for i,paths in enumerate(expected,1):
   article=html.split(f'<article class="note" id="note-{i}">',1)[1].split('</article>',1)[0]
   self.assertEqual(article.count('Related illustrations and evidence:'),1)
   p=Parser();p.feed(article)
   self.assertEqual([href for tag,href in p.links if tag=='a'],['/Portfolio/'+u for u in paths])
 def test_case_index_return_link(self):
  for route in ('repolens','opsblaze'):
   p=self.pages[DIST/route/'index.html']
   nav=[a for tag,a in p.elements if tag=='nav' and a.get('id')=='case-sections']
   self.assertEqual(len(nav),1);self.assertEqual(nav[0].get('tabindex'),'-1')
   html=(DIST/route/'index.html').read_text().split('id="limitations"',1)[1].split('</section>',1)[0]
   self.assertIn('href="#case-sections">Back to case study sections ↑</a>',html)
   self.assertEqual(len([1 for tag,href in p.links if tag=='a' and href=='#case-sections']),4 if route=='opsblaze' else 3)
   text=(DIST/route/'index.html').read_text()
   for section_id in ('demo','evaluation' if route=='repolens' else 'benchmark-insights'):
    target=text.split(f'id="{section_id}"',1)[1].split('<section class="section"',1)[0]
    self.assertIn('href="#case-sections">Case study contents ↑</a>',target)
  repo=(DIST/'repolens/index.html').read_text();ops=(DIST/'opsblaze/index.html').read_text()
  self.assertIn('class="repo-method"',repo);self.assertIn('class="repo-eval-rail"',repo)
  self.assertIn('repo-eval-number">16</p>',repo)
  self.assertIn('Educational interaction, not engine accuracy.',repo)
  self.assertIn('class="flow-note decision-map"',ops)
  for state in ('VERIFIED','NEEDS_REVIEW','CANCELLED'):self.assertIn(f'<strong>{state}</strong>',ops)
 def test_v3_native_visual_experiences(self):
  home=(DIST/'index.html').read_text();repo=(DIST/'repolens/index.html').read_text();ops=(DIST/'opsblaze/index.html').read_text()
  self.assertIn('CONCEPTUAL SYSTEM MAP',home);self.assertIn('ILLUSTRATION · NOT LIVE',home)
  self.assertEqual(sum(1 for tag,attrs in self.pages[DIST/'index.html'].elements if tag=='input' and attrs.get('name')=='atlas-mode'),2)
  self.assertEqual(sum(1 for tag,attrs in self.pages[DIST/'repolens/index.html'].elements if tag=='input' and attrs.get('name')=='repo-stage'),4);self.assertIn('id="repo-studio"',repo)
  self.assertEqual(ops.count('data-ops-stage='),4)
  for k in ('ops-play','ops-prev','ops-next','ops-reset'):self.assertIn(f'id="{k}"',ops)
  for route in ('writing','profile','evidence'):
   html=(DIST/route/'index.html').read_text()
   self.assertNotIn('/Portfolio/opsblaze.js',html);self.assertNotIn('/Portfolio/repolens.js',html);self.assertNotIn('/Portfolio/home.css',html)
 def test_policy_styles_are_scoped_and_smaller(self):
  groups={'policy.css':('privacy/index.html','accessibility/index.html','404.html'),'editorial.css':('profile/index.html','evidence/index.html','writing/index.html'),'home-base.css':('index.html',),'repolens-base.css':('repolens/index.html',),'project-base.css':('opsblaze/index.html',)}
  for css,routes in groups.items():
   self.assertLess((DIST/css).stat().st_size,(DIST/'style.css').stat().st_size)
   for route in routes:
    html=(DIST/route).read_text();self.assertIn(f'href="/Portfolio/{css}"',html);self.assertNotIn('href="/Portfolio/style.css"',html)
  home=(DIST/'index.html').read_text();self.assertIn('href="/Portfolio/home-base.css"',home)
  for css in groups:
   if css!='home-base.css':self.assertNotIn('/Portfolio/'+css,home)
 def test_css_pruning_preserves_uncertain_and_browser_specific_rules(self):
  import runpy
  module=runpy.run_path(str(ROOT/'scripts/generate_policy_css.py'));inv=module['Inventory']()
  inv.feed('<div class="hero fooé dynamic" id="alphaβ"></div>');inv.close()
  inv.classes.add('is-ready')
  authored='/* retain */.missing{color:red}.missing,.hero{color:blue}.fooé{color:red}#alphaβ{color:blue}:is(.missing,.hero){color:red}.hero:not(.missing){margin:0}.hero:has(.dynamic){padding:0}[data-x="a,b"] .missing{color:blue}.missing\\:special{color:red}.is-ready{display:block}.hero::-webkit-details-marker{display:none}@media(max-width:500px){.missing{color:red}.hero{color:blue}}@supports(display:grid){.missing{display:grid}.hero{display:grid}}@keyframes unparsed{from{opacity:0}to{opacity:1}}'
  result,count=module['prune_css'](authored,inv)
  self.assertEqual(count,3);self.assertNotIn('.missing{color:red}',result)
  for fragment in ('.missing,.hero{color:blue}','.fooé{color:red}','#alphaβ{color:blue}',':is(.missing,.hero){color:red}','.hero:not(.missing){margin:0}','.hero:has(.dynamic){padding:0}','[data-x="a,b"] .missing{color:blue}','.missing\\:special{color:red}','.is-ready{display:block}','.hero::-webkit-details-marker{display:none}','@media(max-width:500px){.hero{color:blue}}','@supports(display:grid){.hero{display:grid}}','@keyframes unparsed{from{opacity:0}to{opacity:1}}'):
   self.assertIn(fragment,result)
  with self.assertRaises(ValueError):module['prune_css']('.missing{color:red',inv)
 def test_css_unknown_runtime_markup_mutation_fails_closed(self):
  import runpy,tempfile
  module=runpy.run_path(str(ROOT/'scripts/generate_policy_css.py'))
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);public=root/'public';public.mkdir();dist=root/'dist';dist.mkdir()
   for name in module['RUNTIME_FILES']:(public/name).write_text('')
   (public/'repolens.js').write_text("node.classList.add('is-ready');")
   self.assertTrue(module['runtime_inventory_is_known'](public))
   (public/'app.js').write_text("node.classList.add('future-class');")
   self.assertFalse(module['runtime_inventory_is_known'](public))
   authored='.not-in-markup{color:red}.present{color:blue}'
   (public/'style.css').write_text(authored)
   for routes in module['GROUPS'].values():
    for route in routes:
     (dist/route).parent.mkdir(exist_ok=True,parents=True);(dist/route).write_text('<div class="present"></div>')
   report=module['generate'](root,dist)
   self.assertTrue(all(row['removed_rules']==0 for row in report.values()))
   for css in report:self.assertTrue((dist/css).read_text().endswith(authored))
 def test_home_early_theme_only(self):
  home=(DIST/'index.html').read_text();app=(ROOT/'public'/'app.js').read_text()
  prefix,separator,_=app.partition('const filter=')
  self.assertTrue(separator);self.assertIn('</header><script>(function(){'+prefix+'})();</script><main',home)
  self.assertNotIn('src="/Portfolio/app.js"',home)
  for route in ('repolens','opsblaze','evidence','profile','writing','privacy','accessibility'):
   html=(DIST/route/'index.html').read_text();self.assertEqual('src="/Portfolio/app.js"' in html,route=='opsblaze');self.assertIn('</header><script>(function(){'+prefix+'})();</script><main',html)
  markers=('const filter=','const search=','let copyEpoch=','const toy=','const missing=','for(const b of document.querySelectorAll','// Native reading orientation.')
  offsets=[app.index(m) for m in markers];self.assertEqual(offsets,sorted(offsets))
  chunks=[app[a:b] for a,b in zip(offsets,offsets[1:]+[len(app)])]
  prefix_features='"use strict";\nconst reveal=el=>{if(el)el.hidden=false};\n'
  expected={k:prefix_features+''.join(chunks[i] for i in ids) for k,ids in {'opsblaze':(0,2,4,5,6),'repolens':(2,3,5,6),'evidence':(1,)}.items()}
  feature=(DIST/'app.js').read_text();self.assertEqual(feature,expected['opsblaze']);self.assertNotIn("document.getElementById('theme')",feature);self.assertNotIn("const toy=",feature);self.assertNotIn("const search=",feature)
  for route,target in [('repolens','id="demo"'),('evidence','id="topic-search"')]:
   html=(DIST/route/'index.html').read_text();self.assertGreater(html.index('<script>(function(){'+expected[route]+'})();</script>'),html.index(target))
  self.assertNotIn('const missing=',expected['repolens']);self.assertNotIn('const toy=',expected['evidence']);self.assertNotIn('let copyEpoch=',expected['evidence'])
  self.assertIn('<script>(function(){'+(ROOT/'public/repolens.js').read_text()+'})();</script>',(DIST/'repolens/index.html').read_text())
 def test_v6_hero_motion_source_and_scope(self):
  home=(DIST/'index.html').read_text();src=(ROOT/'public/hero-motion.js').read_text()
  self.assertIn('<script>(function(){'+src+'})();</script>',home)
  self.assertIn('id="section-motion" aria-controls="projects laboratory" hidden',home);self.assertNotIn('id="hero-motion"',home)
  self.assertNotIn('id="hero-live"',home);self.assertIn('class="case-motion"',home)
  self.assertIn('let pause=false',src);self.assertIn('requestAnimationFrame(draw)',src);self.assertIn('prefers-reduced-motion',src);self.assertIn('portfolio-motion-change',src)
  self.assertNotIn('src="/Portfolio/hero-motion.js"',home)
  for route in ('repolens','opsblaze','writing','profile','evidence','privacy','accessibility'):
   self.assertNotIn('id="hero-motion"',(DIST/route/'index.html').read_text())
  import hashlib
  expected={'480': '06e93c62d5bb795fe4247dc946984c360d8e2ee7419b12839df20eb8cf2a6cfd', '960': '26c04340e96528194e5a517b0af034305632c92517a6dfa72ea8774c484b7429', '1280': '84704fd41d9fc8478c7e1a79d9610f629dca120121874a7d15290b794759ac73'}
  for size in expected:
   a=(ROOT/'public'/('hero-sculpture-'+size+'.webp')).read_bytes();b=(DIST/('hero-sculpture-'+size+'.webp')).read_bytes()
   self.assertEqual(hashlib.sha256(a).hexdigest(),expected[size]);self.assertEqual(hashlib.sha256(b).hexdigest(),expected[size])
 def test_v6_state_linked_technical_motion(self):
  repo=(DIST/'repolens/index.html').read_text();ops=(DIST/'opsblaze/index.html').read_text()
  self.assertIn('class="repo-trace" aria-hidden="true"',repo)
  for key in ('trace-request','trace-contract','trace-verdict'):self.assertIn('id="'+key+'"',repo)
  self.assertIn('id="ops-replay-summary" role="group"',ops);self.assertIn('id="ops-scrub" type="range" min="0" max="3"',ops)
  app=(ROOT/'public/app.js').read_text();self.assertIn('duration:240',app);self.assertIn('aria-current',app);self.assertIn('rootMargin',app)
 def test_premium_hero_art_and_composition(self):
  html=(DIST/'index.html').read_text()
  self.assertIn('Conceptual illustration',html)
  self.assertNotIn('AI-generated',html)
  self.assertIn('class="home-hero premium-hero"',html)
  images=[a for tag,a in self.pages[DIST/'index.html'].elements if tag=='img']
  self.assertEqual(len(images),1)
  self.assertEqual(images[0]['srcset'],'/Portfolio/hero-sculpture-480.webp 480w, /Portfolio/hero-sculpture-960.webp 960w, /Portfolio/hero-sculpture-1280.webp 1280w')
  for size in (480,960,1280):self.assertLessEqual((DIST/f'hero-sculpture-{size}.webp').stat().st_size,48*1024)
  self.assertIn('class="repo-workbench"',(DIST/'repolens/index.html').read_text())
  self.assertIn('class="ops-workbench"',(DIST/'opsblaze/index.html').read_text())
 def test_editorial_notes_figures(self):
  html=(DIST/'writing/index.html').read_text()
  self.assertEqual(html.count('class="note-figure"'),4)
  self.assertEqual(html.count('href="#notes-contents"'),4)
  self.assertIn('Authored cart contract example',html); self.assertIn('150/150',html);self.assertIn('9/43',html)
  self.assertIn('Published OpsBlaze evidence',html);self.assertIn('not peer reviewed',html)
  self.assertIn('/Portfolio/writing.css',html)
  for p in DIST.rglob('*.html'):
   if p!=DIST/'writing/index.html':self.assertNotIn('/Portfolio/writing.css',p.read_text())
 def test_nojs_native_disclosure_full_render(self):
  p=(DIST/'repolens/index.html').read_text()
  self.assertIn('<noscript><style>main>.section{content-visibility:visible!important}</style></noscript>',p)
  self.assertNotIn('<noscript><style>main>.section{content-visibility:visible!important}</style></noscript>',(DIST/'index.html').read_text())
 def test_natural_public_copy_and_evidence_rails(self):
  for route in DIST.rglob('*.html'):
   self.assertNotRegex(route.read_text(),r'(?i)\bAI[- ](?:generated|assisted)\b|generated by AI')
  self.assertIn('AI tools supported project development', (DIST/'evidence/index.html').read_text())
  home=(DIST/'index.html').read_text()
  self.assertIn('16 public walkthrough configurations',home)
  self.assertIn('150 controlled integration checks',home)
  self.assertIn('separate 43-case report measures diagnosis ranking',home)
 def test_public_development_record(self):
  profile=(DIST/'profile/index.html').read_text();m=json.loads((DIST/'evidence.json').read_text())['profile']['engineering_record']
  self.assertEqual(len(m['opsblaze']),6)
  self.assertIn('id="engineering-record"',profile)
  for row in m['opsblaze']:
   self.assertRegex(row['commit'],r'^[0-9a-f]{40}$')
   self.assertIn(row['source'],profile);self.assertIn(row['ci_source'],profile)
   self.assertIn('no new independent execution',row['verification'])
  self.assertEqual(m['repolens']['visibility'],'Restricted')
  self.assertNotIn('commit',m['repolens'])
 def test_verified_upstream_record(self):
  profile=(DIST/'profile/index.html').read_text();home=(DIST/'index.html').read_text()
  items=json.loads((DIST/'evidence.json').read_text())['profile']['upstream_contributions']
  self.assertEqual(len(items),7);self.assertEqual(len({r['repository'] for r in items}),3)
  self.assertIn('/Portfolio/profile/#open-source',home)
  for row in items:
   self.assertIn(row['source'],profile)
   self.assertIn('Merged;',row['status'])
   self.assertEqual(row['author_account'],'yashaskn8')
 def test_upstream_review_and_test_receipts(self):
  profile=(DIST/'profile/index.html').read_text();parser=Parser();parser.feed(profile)
  items=json.loads((DIST/'evidence.json').read_text())['profile']['upstream_contributions']
  expected={
   739:('pasteurlabs/tesseract-core','5172458389','34536441262','9cd2683fa76a128206d5c51127bb05472d524dd2','Run test suite'),
   742:('pasteurlabs/tesseract-core','5172598959','34538193088','9e8390f601ad6ac1184e90a979a551cafaba683c','Run test suite'),
   2970:('The-PR-Agent/pr-agent','5078255263','33508880537','950ea896bbfa71696f0f19b7c199a1788c37d0ce','Build-and-test'),
   3004:('The-PR-Agent/pr-agent','5100542990','33728215375','f5f06c647d8e50c75e3e8641d0d360111df16268','Build-and-test'),
   3006:('The-PR-Agent/pr-agent','5100546505','33729202801','dc96ee6b1973e8acaf442feb0b06f21c51e7c4b2','Build-and-test'),
   3232:('The-PR-Agent/pr-agent','5151421079','34320234494','9d8030f03476ae84e9e6d1bff19bec51d7337114','Build-and-test'),
   3946:('open-edge-platform/anomalib','6036691177',None,'2c3af5def346c3c5adad457a650864b242c36a62',None)}
  self.assertEqual({r['pr'] for r in items},set(expected))
  all_links=[a for tag,a in parser.elements if tag=='a' and a.get('class') in {'upstream-pr','upstream-review','upstream-test'}]
  self.assertEqual(len(all_links),20)
  self.assertEqual(len({a['aria-label'] for a in all_links}),20)
  self.assertIn('7 merged PRs · 3 upstream projects · 7 recorded approvals.',profile)
  self.assertEqual(profile.count('Documentation only</span>'),1)
  for row in items:
   repo,review,run,head,workflow_name=expected[row['pr']]
   self.assertEqual(row['repository'],repo)
   self.assertEqual(row['pr_head'],head)
   self.assertRegex(row['merge_commit'],r'^[0-9a-f]{40}$')
   source='https://github.com/'+repo+'/pull/'+str(row['pr'])
   self.assertEqual(row['source'],source)
   self.assertEqual(row['review_source'],source+'#pullrequestreview-'+review)
   self.assertEqual(row['review_status'],'APPROVED')
   self.assertEqual(row['workflow_name'],workflow_name)
   self.assertEqual(row['test_files_changed'],bool(run))
   self.assertEqual(row['workflow_source'],'https://github.com/'+repo+'/actions/runs/'+run if run else None)
   self.assertEqual(row['workflow_conclusion'],'success' if run else None)
   for href in [row['source'],row['review_source']]+([row['workflow_source']] if run else []):
    self.assertEqual(sum(a['href']==href for a in all_links),1)
  self.assertEqual(sum(r['workflow_conclusion']=='success' for r in items),6)
 def test_editorial_discovery_and_competency_proof(self):
  writing=(DIST/'writing/index.html').read_text();profile=(DIST/'profile/index.html').read_text()
  for cue in ('Contract walkthrough','Transactional outbox','Scoped evaluation','Controlled workflow'):
   self.assertIn('<small>'+cue+'</small>',writing)
  self.assertEqual(writing.count('<div class="note-spread"><header class="note-heading">'),4)
  self.assertEqual(writing.count('<div class="note-evidence"><strong>Related illustrations and evidence:</strong><ul role="list">'),4)
  self.assertIn('<a href="#open-source">reviewed upstream contributions</a>',profile)
 def test_build_reproducible(self):
  import hashlib
  first={str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file()}
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True)
  second={str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file()}
  self.assertEqual(first,second)
if __name__=='__main__':unittest.main(verbosity=2)
