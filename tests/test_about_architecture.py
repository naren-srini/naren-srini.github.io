"""Source contracts for the About-owned biography and working approach.

Built-route, fragment and no-JavaScript verification belongs to integration.
"""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def source(path):
    file = ROOT / path
    return file.read_text() if file.exists() else ""


class AboutArchitectureTests(unittest.TestCase):
    def test_opening_uses_exact_approved_bio_from_production_data(self):
        expected = json.loads(source("tests/fixtures/homepage-bio.json"))["paragraphs"]
        data = source("src/data/biography.ts")
        paragraphs = re.findall(r'^  (".*"),?$', data, re.MULTILINE)
        self.assertEqual([json.loads(p) for p in paragraphs], expected)
        component = source("src/components/ApprovedBio.astro")
        self.assertIn('import { biography } from "../data/biography"', component)
        self.assertRegex(component, r'biography\.map\(paragraph => <p>\{paragraph\}</p>\)')
        self.assertNotIn("tests/", data + component)
        story = source("src/components/PersonalStory.astro")
        opening = story.split('<header class="story-opening">', 1)[1].split("</header>", 1)[0]
        self.assertIn("<ApprovedBio />", opening)
        self.assertLess(opening.index("<ApprovedBio />"), opening.index('<nav'))
        self.assertIn('<PersonalStory showClosingLink={false} />', source("src/pages/about.astro"))


    def test_one_native_disclosure_owns_the_complete_delivery_journey(self):
        story = source("src/components/PersonalStory.astro")
        self.assertIn('import DeliveryJourney from "./DeliveryJourney.astro"', story)
        self.assertEqual(story.count("<DeliveryJourney />"), 1)
        self.assertRegex(story, r'(?s)<details[^>]*id="handover"[^>]*>\s*<summary[^>]*id="story-handover-title"[^>]*>[^<]+</summary\s*>\s*<DeliveryJourney />\s*</details>')
        self.assertNotIn('<h2 id="story-handover-title">', story)
        practice = story.split('id="practice"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(practice.count("<p>"), 1)
        self.assertLess(len(re.findall(r"\b[\w’'-]+\b", practice)), 110)
        journey = source("src/components/DeliveryJourney.astro")
        self.assertIn('id="how-i-work"', journey)
        self.assertIn("lifecycle.map", journey)
        self.assertIn("{step.description}", journey)
        self.assertIn("{step.output}", journey)
        self.assertNotIn('id="how-i-work"', story)


    def test_story_routes_product_and_career_depth_to_their_owners(self):
        story = source("src/components/PersonalStory.astro")
        self.assertNotIn("products.map", story)
        self.assertNotIn('import { products }', story)
        products = story.split('id="products"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/work/"', products)
        self.assertLess(len(re.findall(r"\b[\w’'-]+\b", products)), 75)
        path = story.split('id="path"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/experience/"', path)
        self.assertIn('href="/projects/"', path)
        self.assertLess(len(re.findall(r"\b[\w’'-]+\b", path)), 140)
        self.assertNotIn("story-chapters", story)
        self.assertIn('href={`${profileBase}#profile`}', story)
        self.assertIn('href={`${profileBase}#education`}', story)
        local_index = story.split('aria-label="On this page"', 1)[1].split("</nav>", 1)[0]
        for target in re.findall(r'href="#([^\"]+)"', local_index):
            self.assertIn(f'id="{target}"', story + source("src/pages/about.astro"))
        about = source("src/pages/about.astro")
        self.assertLess(about.index('id="education"'), about.index('<details class="profile-record">'))
        self.assertLess(about.index('id="skills"'), about.index('<details class="profile-record">'))

    def test_complete_profile_records_and_unique_fragments_remain(self):
        about = source("src/pages/about.astro")
        story = source("src/components/PersonalStory.astro")
        for contract in ["profile.about.map", "profile.focus.map", "profile.background.map",
                         "profile.education.map", "{item.institution}", "{item.dates}",
                         "{item.degree}", "{item.grade}", "{item.description}",
                         'item.activities.join(" · ")', "profile.topSkills.map",
                         "experience.flatMap(role => role.skills)", "technologies.map",
                         'profile.causes.join(" · ")', "profile.languages.map",
                         "{item.name}", "{item.proficiency}"]:
            self.assertIn(contract, about)
        self.assertIn('<details class="profile-record">', about)
        self.assertIn("<summary>Full professional profile</summary>", about)
        ids = re.findall(r'\bid="([^\"]+)"', story + about + source("src/components/DeliveryJourney.astro"))
        self.assertEqual(len(ids), len(set(ids)))
        for fragment in ["practice", "path", "products", "handover", "how-i-work", "profile", "story", "education", "skills", "languages"]:
            self.assertIn(fragment, ids)
        alias = source("src/pages/story.astro")
        self.assertIn('canonicalPath="/about/"', alias)
        self.assertIn('<PersonalStory profileBase="/about/" />', alias)


if __name__ == "__main__":
    unittest.main()
