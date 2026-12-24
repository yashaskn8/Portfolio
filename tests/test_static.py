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
  self.assertEqual(e.count('data-search='),14)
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
 def test_build_reproducible(self):
  import hashlib
  first={str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file()}
  subprocess.run([sys.executable,str(ROOT/'build.py')],check=True)
  second={str(f.relative_to(DIST)):hashlib.sha256(f.read_bytes()).hexdigest() for f in DIST.rglob('*') if f.is_file()}
  self.assertEqual(first,second)
if __name__=='__main__':unittest.main(verbosity=2)
