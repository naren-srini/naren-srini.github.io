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
            result = target.evaluate("""element => {
              // Force the actual closed style before the user-activation seam.
              getComputedStyle(element, '::details-content').blockSize;
              const before=element.getBoundingClientRect().height;
              element.querySelector('summary').click();
              const opened=element.open;
              getComputedStyle(element, '::details-content').blockSize;
              const animations=element.getAnimations({subtree:true});
              for(const animation of animations){
                animation.pause();
                animation.currentTime=Number(animation.effect.getComputedTiming().duration)*0.5;
              }
              const middle=element.getBoundingClientRect().height;
              for(const animation of animations)animation.finish();
              const after=element.getBoundingClientRect().height;
              return {before,middle,after,opened,generated:animations.length};
            }""")
            self.assertTrue(result["opened"], "Native open/accessible state must update immediately")
            self.assertGreater(result["generated"], 0, "Role disclosure currently jumps instantly; it needs a real interruptible transition")
            self.assertGreater(result["middle"], result["before"] + 1, result)
            self.assertLess(result["middle"], result["after"] - 1, result)
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
