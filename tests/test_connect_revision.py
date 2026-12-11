"""Connect route, profile affordances, and experience source contracts."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def source(path):
    return (ROOT / path).read_text()

class ConnectRevisionTests(unittest.TestCase):
    def test_experience_note_removes_only_redundant_link(self):
        page = source("src/pages/experience.astro")
        note = page.split('<p class="experience-note">', 1)[1].split('</p>', 1)[0]
        self.assertNotIn("Professional experience", note)
        self.assertNotIn("<a", note)
        self.assertIn("Some roles overlap in time", note)
        self.assertIn("not independent benchmarks", note)
        self.assertEqual(len(json.loads(source("src/data/experience.json"))), 13)

    def test_connect_is_canonical_and_legacy_is_unindexed(self):
        self.assertIn('{ label: "Connect", href: "/connect/" }', source("src/data/navigation.ts"))
        page = source("src/pages/connect.astro")
        self.assertIn('title="Connect — Naren Srini"', page)
        self.assertIn('>Connect</h1>', page)
        legacy = source("src/pages/contact.astro")
        for fragment in ['noindex', 'data-pagefind-ignore', 'rel="canonical"', 'http-equiv="refresh"', 'href="/connect/"']:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, legacy)
        self.assertIn("contact", source("astro.config.ts").split('filter: page =>', 1)[1].split('inlineTocDeprecation()',1)[0])

    def test_profile_links_and_noninteractive_placeholders(self):
        page = source("src/pages/connect.astro")
        for url in ["https://www.linkedin.com/in/snarayanan-dev/", "https://github.com/naren-srini"]:
            self.assertIn(url, page)
        for name in ["LinkedIn", "GitHub"]:
            self.assertIn(name, page)
        for name in ["Google Scholar", "Stack Overflow"]:
            self.assertNotIn(name, page)
        component = source("src/components/ProfileChannel.astro")
        self.assertIn('href ? (', component)
        self.assertIn('Profile link coming soon', component)
        self.assertNotIn('href="#"', page)
        self.assertNotIn('>Connect <svg', page)

    def test_home_actions_keep_bio_and_group_secondary_links(self):
        page = source("src/pages/index.astro")
        self.assertIn('class="secondary-actions"', page)
        self.assertIn('href="/connect/"', page)
        self.assertIn('class="button primary" href="/work/"', page)
        self.assertNotIn('class="product-bio"', page)
        self.assertIn('<ApprovedBio', source('src/components/PersonalStory.astro'))
        for paragraph in json.loads(source("tests/fixtures/homepage-bio.json"))["paragraphs"]:
            self.assertIn(paragraph[:35], ' '.join(source('src/data/biography.ts').split()))

if __name__ == "__main__":
    unittest.main(verbosity=2)
