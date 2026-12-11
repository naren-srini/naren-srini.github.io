"""Source contracts for evidence ownership; no preview/build dependency."""
from pathlib import Path
import hashlib
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def source(path):
    return (ROOT / path).read_text()


class EvidenceArchitectureTests(unittest.TestCase):
    def test_work_is_product_index_with_secondary_evidence_and_onward_links(self):
        page = source("src/pages/work/index.astro")
        self.assertIn('<ProductPreviews idPrefix="work" />', page)
        self.assertIn('id="engineering-themes"', page)
        self.assertIn("Engineering lenses", page)
        self.assertIn('href="/projects/"', page)
        self.assertIn('href="/connect/"', page)
        self.assertNotIn("{item.description}", page)
        self.assertNotRegex(page.lower(), r"case stud(?:y|ies)")
        self.assertIn("data-motion-reveal", page)

    def test_engineering_lenses_route_to_distinct_evidence_without_duplicate_metrics(self):
        expected = {
            "agentic-systems": ("/experience/#manulife-ai-engineer", "/work/products/advisor-underwriting/"),
            "evaluation-observability": ("/experience/#manulife-senior-ai-research-engineer", "/research/safety-signals/#evidence"),
            "research-to-production": ("/experience/#manulife-senior-ai-research-engineer", "/work/products/advisor-underwriting/", "/experience/#avo-data-scientist"),
        }
        for slug, links in expected.items():
            with self.subTest(slug=slug):
                text = source(f"src/content/work/{slug}.md")
                self.assertIn("## Evidence", text)
                for link in links:
                    self.assertIn(link, text)
                self.assertNotRegex(text, r"\d+%|\$\d|0\.4150|0\.8920|24/7|7517003354263179264")
                self.assertNotIn("Manulife Advisor AI Assistant", text)
                self.assertNotRegex(text.lower(), r"case stud(?:y|ies)")

    def test_research_index_features_current_work_and_preserves_complete_records(self):
        page = source("src/pages/research.astro")
        self.assertIn("featuredPublication.title", page)
        self.assertIn("featuredPublication.status", page)
        self.assertIn("featuredPublication.url", page)
        self.assertIn("archive.publications.map", page)
        for field in ("id", "title", "status", "venue", "date", "summary", "paragraphs", "authors", "url", "source"):
            self.assertIn("item." + field, page)
        self.assertIn("InlineMath text={p}", page)
        self.assertIn('href="/research/safety-signals/"', page)
        self.assertIn("Earlier publications", page)
        self.assertNotIn("The reported macro-F1 values", page)

    def test_research_detail_merges_explanations_preserving_evidence_and_anchors(self):
        page = source("src/pages/research/safety-signals.astro")
        self.assertNotIn('class="rcase-brief"', page)
        self.assertNotIn("What this case does—and doesn’t—show.", page)
        for anchor in ("approach", "evidence", "explore", "abstract"):
            self.assertIn(f'id="{anchor}"', page)
            self.assertIn(f'href="#{anchor}"', page)
        for value in ("0.4150", "0.8920", "0.6498", "0.8923"):
            self.assertEqual(page.count(f"<td>{value}</td>"), 1)
        for text in ("297", "178", "five-fold", "paired testing", "boundary-case population", "publication.status", "publication.venue", "publication.date", "publication.authors.map", "team's work", "publication.paragraphs.map", "publication.url", "publication.source", "not an accepted paper"):
            self.assertIn(text, page)
        self.assertIn('<ResearchExplorer id="policy-explorer" />', page)
        self.assertIn("synthetic teaching model", page)
        self.assertIn("not the paper’s model", page)
        self.assertIn("production", page)
        self.assertIn("does not reproduce", page)

    def test_original_product_role_and_publication_sources_are_unchanged(self):
        hashes = {
            "src/data/portfolio-archive.json": "8c0bd3d0ff0989deb84c4048ba78519ff03505b590a7e5be8c9952a55344f761",
            "src/data/experience.json": "dff7da2640cc07ad7ad476afadd2c9dc587c74738ff0b56632f876daf7b1442d",
            "src/data/product-practice.ts": "5029af2843d093cb3c8ad0629725b2f959bfd6ff96e86c0a1ce45d624bd68aa0",
        }
        for path, expected in hashes.items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected)

    def test_connect_uses_only_provided_channels_and_exact_urls(self):
        page = source("src/pages/connect.astro")
        self.assertEqual(re.findall(r'<ProfileChannel platform="([^"]+)"', page), ["LinkedIn", "GitHub"])
        self.assertIn('href="https://www.linkedin.com/in/snarayanan-dev/"', page)
        self.assertIn('href="https://github.com/naren-srini"', page)
        self.assertNotIn("mailto:", page)
        self.assertNotIn("<form", page)

    def test_product_details_link_role_record_without_copying_role_context(self):
        page = source("src/components/ProductDetails.astro")
        self.assertNotIn("broaderRoleContext", page)
        self.assertNotIn("Broader role context", page)
        self.assertIn('href="/experience/"', page)
        for field in ("businessContext", "contribution", "delivery", "sourceBoundary"):
            self.assertIn("product.details." + field, page)
        self.assertIn("product.details.sources.map", page)
        self.assertIn("product.name", page)
        self.assertIn('variant === "page"', page)
        self.assertIn('variant?: "page" | "dialog"', page)


if __name__ == "__main__":
    unittest.main()
