"""Behavioral motion contracts for the built portfolio, not CSS declarations alone."""
import os
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")


class MotionSystemV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_role_disclosure_interpolates_real_geometry_without_delaying_open_state(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.goto(BASE + "/experience/", wait_until="networkidle")
            target = page.locator(".entry-details:not([open])").first
            self.assertEqual(target.count(), 1)
            target.scroll_into_view_if_needed()
            result = target.evaluate("""async element => {
              const before=element.getBoundingClientRect().height;
              element.querySelector('summary').click();
              const opened=element.open, frames=[], start=performance.now();
              // Chromium's native details pseudo can animate without exposing
              // its transition through Element.getAnimations(). Measure the
              // rendered geometry in the visible document instead.
              await new Promise(resolve=>{function sample(now){
                frames.push(element.getBoundingClientRect().height);
                if(now-start<360)requestAnimationFrame(sample);else resolve();
              }requestAnimationFrame(sample)});
              const after=element.getBoundingClientRect().height;
              return {before,after,opened,frames,
                intermediate:frames.filter(height=>height>before+1&&height<after-1).length};
            }""")
            self.assertTrue(result["opened"], "Native open/accessible state must update immediately")
            self.assertGreater(result["after"], result["before"] + 1, result)
            self.assertGreater(result["intermediate"], 0, "Role disclosure jumps instantly rather than interpolating visible geometry: " + str(result))
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
