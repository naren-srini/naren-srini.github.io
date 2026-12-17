import hashlib,json,re,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_site import audit
FACTS=json.loads((ROOT/'tests/fixtures/approved-facts.json').read_text())
BIO=[
'Operating at the intersection of advanced research and enterprise strategy, I turn complex business challenges into scalable AI systems.',
'Inside Manulife’s Applied AI Research team, I translate sophisticated AI capabilities into high-impact production realities. I co-author peer-reviewed research with PhD teams, design robust technical architectures, and personally lead zero-to-one deployments for enterprise partners.',
'By applying rigorous product thinking at every stage, I engineer for trust, effectively navigate non-deterministic environments, and drive measurable value far beyond the initial launch.']
EDUCATION='Electrical, electronics and computer engineering form the foundation of my systems perspective.'
class Facts(unittest.TestCase):
    def test_public_profile_is_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT/'src/data/profile.json').read_bytes()).hexdigest(),FACTS['profile_sha256'])
        self.assertEqual(FACTS['profile']['role'],'Senior AI Research Engineer')
    def test_career_records_are_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT/'src/data/experience.json').read_bytes()).hexdigest(),FACTS['experience_sha256'])
    def test_publications_projects_and_recommendations_are_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT/'src/data/portfolio-archive.json').read_bytes()).hexdigest(),FACTS['portfolio-archive_sha256'])
        self.assertRegex(FACTS['portfolio-archive']['publications'][0]['status'],r'(?i)submission|submitted')
    def test_profile_guard_rejects_a_real_factual_mutation(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=root/'src/data/profile.json';path.parent.mkdir(parents=True)
            altered=json.loads((ROOT/'src/data/profile.json').read_text());altered['name']='Deliberately unauthorized factual mutation';path.write_text(json.dumps(altered))
            with patch.object(sys.modules[__name__],'ROOT',root):
                with self.assertRaises(AssertionError):self.test_public_profile_is_unchanged()
        self.test_public_profile_is_unchanged()
    def test_named_products_and_delivery_practice_are_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT/'src/data/product-practice.ts').read_bytes()).hexdigest(),FACTS['product_practice_sha256'])
    def test_approved_biography_and_education_are_preserved(self):
        source=(ROOT/'src/lib/editorial.ts').read_text()
        matched=re.search(r'export const biography = (\[.*?\]) as const;',source,re.S)
        self.assertIsNotNone(matched)
        self.assertEqual(json.loads(matched.group(1).replace(',\n]', '\n]')),BIO)
        self.assertIn(EDUCATION,' '.join((ROOT/'src/pages/about.astro').read_text().split()))
class LinkValidator(unittest.TestCase):
    def fixture(self,body,extra=None):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name)
        (root/'index.html').write_text('<html><head><title>Test</title><meta name="description" content="Test"><link rel="canonical" href="https://naren-srini.github.io/"></head><body><main><h1>Test</h1>'+body+'</main></body></html>')
        for name,text in (extra or {}).items():
            path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
        return root
    def test_valid_local_fragment_and_asset_pass(self):
        self.assertEqual(audit(self.fixture('<p id="yes">Text</p><a href="#yes">Jump</a><img src="/ok.svg">',{'ok.svg':'<svg/>'})),[])
    def test_empty_title_is_rejected(self):
        root=self.fixture('<p>Text</p>');file=root/'index.html';file.write_text(file.read_text().replace('<title>Test</title>','<title> </title>'));self.assertTrue(audit(root))
    def test_missing_fragment_is_rejected(self):self.assertTrue(audit(self.fixture('<a href="#absent">Jump</a>')))
    def test_missing_asset_is_rejected(self):self.assertTrue(audit(self.fixture('<script src="/missing.js"></script>')))
    def test_duplicate_id_is_rejected(self):self.assertTrue(audit(self.fixture('<p id="x">A</p><p id="x">B</p>')))
    def test_unsafe_url_is_rejected(self):self.assertTrue(audit(self.fixture('<a href="javascript:alert(1)">No</a>')))
    def test_missing_route_is_rejected(self):self.assertTrue(audit(self.fixture('<a href="/absent/">No</a>')))
    def test_encoded_fragment_resolves(self):self.assertEqual(audit(self.fixture('<p id="a b">Yes</p><a href="#a%20b">Jump</a>')),[])
    def test_redirect_fragment_resolves_to_destination(self):
        self.assertTrue(audit(self.fixture('<a href="/old/#yes">Jump</a>',{'old/index.html':'<meta http-equiv="refresh" content="0;url=/"><a href="/">Continue</a>'})))
        # Add the destination ID; the same link must be rejected without it.
        root=self.fixture('<p id="yes">Yes</p><a href="/old/#yes">Jump</a>',{'old/index.html':'<meta http-equiv="refresh" content="0;url=/">'})
        self.assertEqual(audit(root),[])
        (root/'index.html').write_text((root/'index.html').read_text().replace('id="yes"','id="no"'))
        self.assertTrue(audit(root))
    def test_built_site_has_no_broken_targets(self):
        self.assertTrue((ROOT/'dist/index.html').is_file())
        self.assertEqual(audit(ROOT/'dist'),[])
