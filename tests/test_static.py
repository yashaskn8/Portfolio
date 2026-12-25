import unittest, subprocess, sys, json, re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.links=[];self.errors=[];self.titles=0;self.h1=0;self.labels=[];self.elements=[];self.meta=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.elements.append((tag,a))
  self.titles+=tag=='title';self.h1+=tag=='h1'
  if 'id' in a:
   if a['id'] in self.ids:self.errors.append('duplicate id '+a['id'])
   self.ids.add(a['id'])
  if tag=='label' and 'for' in a:self.labels.append(a['for'])
  if tag=='meta':self.meta.append(a)
  for k in ('href','src'):
   if k in a:self.links.append((tag,a[k]))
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
  self.assertIn('EARLY-CAREER ENGINEER',home);self.assertIn('150/150',home);self.assertIn('9/43',home)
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
  rep=(DIST/'repolens/index.html').read_text();self.assertIn('Reproduce the public teaching example',rep)
  self.assertIn('not execution or validation of RepoLens itself',rep)
  ops=(DIST/'opsblaze/index.html').read_text();self.assertIn('5/27 to 7/27',ops);self.assertIn('2/16',ops)
  self.assertIn('FRESH_EVALUATION_MANIFEST.json',ops)
  c=json.loads((DIST/'evidence.json').read_text())['opsblaze']['published_system_comparison'];self.assertEqual(c['bank']['candidate_top1']+c['telecom']['candidate_top1'],9);self.assertEqual(c['bank']['incumbent_top1']+c['telecom']['incumbent_top1'],7);self.assertEqual(c['bank']['denominator']+c['telecom']['denominator'],43)
  self.assertNotIn('UNPUBLISHED',(DIST/'writing/index.html').read_text())
 def test_hour2_competency_evidence(self):
  profile=(DIST/'profile/index.html').read_text()
  self.assertEqual(profile.count('class="competency-row"'),6)
  self.assertIn('Not demonstrated',profile);self.assertIn('not proof of individual authorship',profile)
  self.assertIn('not model-generated structured output',profile)
  self.assertIn('/Portfolio/profile/#competencies',(DIST/'index.html').read_text())
  self.assertIn('/Portfolio/profile/#competencies',(DIST/'evidence/index.html').read_text())
  rows=json.loads((DIST/'evidence.json').read_text())['competencies']
  self.assertEqual(len(rows),6);self.assertEqual(rows[-1]['verification'],'Not demonstrated');self.assertEqual(rows[-1]['sources'],[])
  self.assertTrue(all(row['sources'] for row in rows[:-1]))
  self.assertIn('published top-1: 9/43',(DIST/'index.html').read_text())
 def test_demo_methodology_scope(self):
  page=(DIST/'repolens/index.html').read_text()
  self.assertIn('16 configurations: four pairs × two operators × two contract states',page)
  self.assertIn('does not execute the displayed Python snippet or the RepoLens engine',page)
  self.assertIn('The reference means are 2.5, 3, -2.5 and 0 respectively.',page)
  self.assertIn('id="toy-operator-code"',page)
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
  self.assertLess(repo.index('The browser models four fixed'),repo.index('id="toy-operator-code"'))
 def test_hour5_interaction_fallback(self):
  e=(DIST/'evidence/index.html').read_text()
  self.assertEqual(e.count('data-search='),18)
  self.assertIn('id="search-clear"',e);self.assertIn('all topic links are available',e)
  o=(DIST/'opsblaze/index.html').read_text();r=(DIST/'repolens/index.html').read_text()
  self.assertIn('Copy shown observations',o);self.assertIn('Copy Python snippet',r)
  self.assertIn('All seven measurements are shown',o);self.assertIn('a fixed example is shown',r)
  for page in (o,r):
   self.assertIn('class="copy-status" role="status" aria-atomic="true"',page)
 def test_hour6_static_asset_budget(self):
  import runpy
  budget=runpy.run_path(str(ROOT/'scripts/check_asset_budget.py'))
  sizes=budget['measure']();self.assertEqual(len(sizes),9)
  self.assertTrue(all(0<n<=budget['LIMIT'] for n in sizes.values()))
 def test_hour7_claim_provenance(self):
  manifest=json.loads((DIST/'evidence.json').read_text())
  rows=manifest['claim_register'];self.assertEqual([r['id'] for r in rows],['public-ui','reported-ranking','controlled-ci','architecture','individual-attribution'])
  page=(DIST/'evidence/index.html').read_text();self.assertIn('id="claim-register"',page)
  for row in rows:
   self.assertTrue(all(row.get(k) for k in ('claim','kind','scope','limit','sources')))
   self.assertIn('id="claim-'+row['id']+'"',page)
   for src in row['sources']:self.assertIn(src['url'],page)
  demo=manifest['repolens']['public_illustration'];self.assertEqual(demo['ui_configurations'],16)
  self.assertEqual(demo['prior_qualified_website_commit'],'b362617047f12c14035ad146110e369dbdc26b76')
  self.assertTrue(demo['source'].endswith('/public/app.js'));self.assertTrue(demo['test_specification'].endswith('/tests/browser.py'))
  self.assertTrue(demo['prior_qualification_run'].endswith('/51680318679'))
  self.assertIn('Not independently established',rows[-1]['kind'])
  self.assertIn('/Portfolio/evidence/#claim-register',(DIST/'repolens/index.html').read_text())
  self.assertNotIn('/Portfolio/blob/main/scripts/recount_published_ranks.py',(DIST/'opsblaze/index.html').read_text())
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
  expected={'index.html','repolens/index.html','opsblaze/index.html','writing/index.html','evidence/index.html','profile/index.html','privacy/index.html','accessibility/index.html','404.html','app.js','mark.svg','social-opsblaze.png','social-repolens.png','social.png','social.svg','style.css','robots.txt','sitemap.xml','evidence.json','.nojekyll'}
  self.assertEqual({f.relative_to(DIST).as_posix() for f in DIST.rglob('*') if f.is_file()},expected)
  self.assertEqual((DIST/'.nojekyll').read_bytes(),b'')
 def test_hour8_unexpected_artifacts_rejected(self):
  import tempfile,shutil
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); shutil.copyfile(ROOT/'build.py',root/'build.py');shutil.copytree(ROOT/'public',root/'public')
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
  self.assertIn('href="/Portfolio/repolens/#demo">Try public example',home)
  self.assertLess(profile.index('id="review-path"'),profile.index('id="competencies"'))
  self.assertIn('Connect on LinkedIn',profile);self.assertIn('View GitHub',profile)
  e=self.pages[DIST/'evidence/index.html']
  result_links={a.get('href') for tag,a in e.elements if tag=='a'}
  for path in ('/Portfolio/evidence/#claim-register','/Portfolio/evidence/#source-map','/Portfolio/privacy/','/Portfolio/accessibility/'):
   self.assertIn(path,result_links)
  self.assertIn('published candidate ranked the labeled component first in 9/43 cases (34 misses)',(DIST/'opsblaze/index.html').read_text())
 def test_hour10_agentic_gap_and_transfer(self):
  profile=(DIST/'profile/index.html').read_text()
  self.assertLess(profile.index('id="agentic-gaps"'),profile.index('id="transferable-patterns"'))
  self.assertLess(profile.index('Not demonstrated'),profile.index('Structured interfaces'))
  self.assertIn('Evidence still needed (learning goals, not completed work)',profile)
  self.assertIn('neither framework is claimed as an implemented dependency',profile)
  self.assertIn('/Portfolio/repolens/#proposal-vs-proof',profile)
  self.assertIn('/Portfolio/opsblaze/#workflow-controls',profile)
  e=(DIST/'evidence/index.html').read_text()
  self.assertIn('runtime agent skills learning goals memory model integration planning context trajectory coordination',e)
  self.assertEqual(e.count('data-search='),18)
  self.assertIn('conceptual, not implemented',(DIST/'repolens/index.html').read_text())
  self.assertIn('historical test specifications using stub activities',(DIST/'opsblaze/index.html').read_text())
  m=json.loads((DIST/'evidence.json').read_text())['competencies']
  self.assertEqual(len(m),6);self.assertEqual(m[-1]['verification'],'Not demonstrated');self.assertEqual(m[-1]['sources'],[])
 def test_build_reproducible(self):
  import hashlib
  first={str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file()}
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True)
  second={str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file()}
  self.assertEqual(first,second)
if __name__=='__main__':unittest.main(verbosity=2)
