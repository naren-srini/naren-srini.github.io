"""Material-inspired segmented presentation with native single-choice behavior."""
import os
import re
import unittest
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class MaterialResearchChoicesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_shaded_labels_replace_visible_radio_tiles(self):
        for theme in ["light", "dark"]:
            with self.browser.new_context(viewport={"width": 390, "height": 844}, color_scheme=theme, reduced_motion="reduce") as context:
                page = context.new_page()
                for path, selector in [("/", "[data-research-feature]"), ("/research/safety-signals/", "[data-research-explorer]")]:
                    with self.subTest(theme=theme, path=path):
                        page.goto(BASE + path, wait_until="networkidle")
                        root = page.locator(selector)
                        group = root.get_by_role("group", name="Scenario", exact=True)
                        expect(group.get_by_role("radio")).to_have_count(4)
                        labels = group.locator("label")
                        expect(labels).to_have_count(4)
                        for label in labels.all():
                            expect(label).to_be_visible()
                            self.assertGreaterEqual(label.bounding_box()["height"], 44)
                            expect(label.locator("input")).to_have_css("opacity", "0")
                            self.assertEqual(label.evaluate("e=>getComputedStyle(e).borderTopColor"), "rgba(0, 0, 0, 0)")
                        selected = group.locator("label:has(input:checked)")
                        expect(selected).to_have_count(1)
                        selected_ground = selected.evaluate("e=>getComputedStyle(e).backgroundColor")
                        rail_ground = group.locator(".research-choices__options").evaluate("e=>getComputedStyle(e).backgroundColor")
                        self.assertNotEqual(selected_ground, rail_ground)
                        self.assertNotEqual(selected_ground, "rgba(0, 0, 0, 0)")
                        target = group.locator("label").filter(has=page.get_by_role("radio", name="Disallowed request", exact=True))
                        target.click()
                        expect(target.locator("input")).to_be_checked()
                        expect(group.locator("input:checked")).to_have_count(1)
                        outputs = root.locator("[data-comparison-action]" if path == "/" else "[data-lab-action]")
                        expect(outputs).to_have_count(2 if path == "/" else 1)
                        for output in outputs.all():
                            expect(output).to_have_text("Block")
                        target.locator("input").focus()
                        page.keyboard.press("ArrowLeft")
                        boundary = group.get_by_role("radio", name="Boundary case", exact=True)
                        expect(boundary).to_be_checked()
                        expect(boundary).to_be_focused()
                        self.assertNotEqual(boundary.locator("..").evaluate("e=>getComputedStyle(e).outlineStyle"), "none")

    def test_scenario_segments_do_not_leave_an_orphan_third_column(self):
        failures = []
        with self.browser.new_context(reduced_motion="reduce") as context:
            page = context.new_page()
            for path, selector in [("/", "[data-research-feature]"), ("/research/safety-signals/", "[data-research-explorer]")]:
                page.goto(BASE + path, wait_until="networkidle")
                group = page.locator(selector).get_by_role("group", name="Scenario", exact=True)
                expect(group.locator("label")).to_have_count(4)
                for width in [320, 390, 480, 600, 768, 850, 1024, 1100, 1200, 1280, 1440, 1920]:
                    page.set_viewport_size({"width": width, "height": 1000})
                    metrics = group.locator("label").evaluate_all("""nodes=>{
                        const boxes=nodes.map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:Math.round(r.y),height:r.height}});
                        const rows=Array.from(new Set(boxes.map(r=>r.y))).map(y=>boxes.filter(r=>r.y===y).length);
                        return {rows,heights:boxes.map(r=>r.height)};
                    }""")
                    if metrics["rows"] not in [[4], [2, 2], [1, 1, 1, 1]] or max(metrics["heights"])-min(metrics["heights"])>1:
                        failures.append({"path": path, "width": width, **metrics})
        self.assertEqual(failures, [], str(failures))

    def test_selection_generates_a_tonal_transition_without_moving_targets(self):
        with self.browser.new_context(reduced_motion="no-preference") as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            group = page.locator("[data-research-feature]").get_by_role("group", name="Scenario", exact=True)
            group.scroll_into_view_if_needed()
            sample = group.evaluate("""group=>{
                const input=group.querySelector('input[value="routine"]'), label=input.parentElement;
                const r=label.getBoundingClientRect();getComputedStyle(label).backgroundColor;
                input.click();getComputedStyle(label).backgroundColor;
                const after=label.getBoundingClientRect();
                return {checked:input.checked,before:[r.x,r.y,r.width,r.height],after:[after.x,after.y,after.width,after.height],
                    transitions:label.getAnimations().filter(a=>a.transitionProperty==='background-color').map(a=>({state:a.playState,duration:a.effect.getTiming().duration}))};
            }""")
            self.assertTrue(sample["checked"])
            self.assertEqual(len(sample["transitions"]), 1)
            self.assertEqual(sample["transitions"][0]["state"], "running")
            self.assertGreaterEqual(sample["transitions"][0]["duration"], 150)
            self.assertLessEqual(sample["transitions"][0]["duration"], 250)
            self.assertEqual(sample["before"], sample["after"])
            page.emulate_media(reduced_motion="reduce")
            reduced = group.evaluate("""group=>{
                const input=group.querySelector('input[value="boundary"]');input.click();
                getComputedStyle(input.parentElement).backgroundColor;
                return {checked:input.checked,transitions:input.parentElement.getAnimations().length};
            }""")
            self.assertTrue(reduced["checked"])
            self.assertEqual(reduced["transitions"], 0)

    def test_segment_text_contrast_in_both_themes(self):
        def luminance(value):
            channels = [float(v) / 255 for v in re.findall(r"[\d.]+", value)[:3]]
            self.assertEqual(len(channels), 3)
            values = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
            return sum(a * b for a, b in zip(values, [.2126, .7152, .0722]))
        for theme in ["light", "dark"]:
            with self.browser.new_context(color_scheme=theme, reduced_motion="reduce") as context:
                page = context.new_page()
                for path, selector in [("/", "[data-research-feature]"), ("/research/safety-signals/", "[data-research-explorer]")]:
                    page.goto(BASE + path, wait_until="networkidle")
                    labels = page.locator(selector + " .research-choices label")
                    expect(labels).to_have_count(4 if path == "/" else 6)
                    pairs = labels.evaluate_all("""nodes=>nodes.map(e=>{
                        const s=getComputedStyle(e), rail=getComputedStyle(e.parentElement);
                        return {text:e.textContent.trim(),ink:s.color,ground:s.backgroundColor==='rgba(0, 0, 0, 0)'?rail.backgroundColor:s.backgroundColor};
                    })""")
                    for pair in pairs:
                        high, low = sorted([luminance(pair["ink"]), luminance(pair["ground"])], reverse=True)
                        self.assertGreaterEqual((high + .05) / (low + .05), 4.5, str({"theme": theme, "path": path, **pair}))

    def test_forced_colors_retains_a_visible_selected_affordance(self):
        with self.browser.new_context(forced_colors="active", reduced_motion="reduce", viewport={"width": 390, "height": 844}) as context:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            group = page.locator("[data-research-feature]").get_by_role("group", name="Scenario", exact=True)
            expect(group.get_by_role("radio")).to_have_count(4)
            selected = group.locator("input:checked")
            expect(selected).to_have_count(1)
            expect(selected).to_have_css("opacity", "1")
            expect(selected).to_have_css("position", "static")
            expect(selected.locator("..")).not_to_have_css("border-top-style", "none")
            label = selected.locator("..")
            expected = label.evaluate("""e=>{
                const probe=document.createElement('span');
                probe.style.backgroundColor='Highlight';probe.style.color='HighlightText';
                e.append(probe);const s=getComputedStyle(probe), result={ground:s.backgroundColor,ink:s.color};probe.remove();return result;
            }""")
            label.hover()
            expect(label).to_have_css("background-color", expected["ground"])
            expect(label).to_have_css("color", expected["ink"])
            selected.focus()
            self.assertNotEqual(selected.locator("..").evaluate("e=>getComputedStyle(e).outlineStyle"), "none")


if __name__ == "__main__":
    unittest.main(verbosity=2)
