"""Native product-dialog motion in real Chrome, not a smoothness verdict.

PORTFOLIO_URL selects the dev/preview server (default :4325).
Run with the installed frontend-playwright Python; no browser downloads needed.
"""
import os
import unittest
from contextlib import contextmanager

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")

# Sampling runs inside the rendering loop, rather than asserting authored CSS.
# Retain pseudo-element animations via subtree: true to observe the real scrim.
SAMPLE = """async ({id, action}) => {
  const dialog = document.getElementById(id);
  const frames = [];
  const start = performance.now();
  const read = () => {
    const style = getComputedStyle(dialog);
    const backdrop = getComputedStyle(dialog, '::backdrop');
    const rect = dialog.getBoundingClientRect();
    // These components compute to rgb()/rgba(); multiply by pseudo opacity
    // rather than mistaking a changed (possibly transparent) color for a fade.
    const colorAlpha = backdrop.backgroundColor.startsWith('rgba(')
      ? Number(backdrop.backgroundColor.slice(5, -1).split(',')[3]) : 1;
    const children = [...dialog.children].map(element => {
      const box = element.getBoundingClientRect();
      return {x: box.x - rect.x, y: box.y - rect.y,
        width: box.width, height: box.height};
    });
    return {time: performance.now() - start, open: dialog.open,
      modal: dialog.matches(':modal'), display: style.display,
      direction: style.flexDirection, opacity: Number(style.opacity),
      transform: style.transform, translate: style.translate,
      scale: style.scale, shadow: style.boxShadow,
      position: style.position, overlay: style.overlay,
      backdrop: backdrop.backgroundColor, backdropOpacity: Number(backdrop.opacity),
      backdropAlpha: colorAlpha * Number(backdrop.opacity),
      rect: {x:rect.x, y:rect.y, width:rect.width, height:rect.height}, children,
      animations: dialog.getAnimations({subtree:true}).map(animation => ({
        property: animation.transitionProperty || '',
        duration: animation.effect.getComputedTiming().duration,
        pseudo: animation.effect.pseudoElement || '',
        state: animation.playState,
        currentTime: animation.currentTime,
      }))};
  };
  const before = read();
  if (action === 'open') {
    document.querySelector(`[data-product-open="${id}"]`).click();
  } else {
    dialog.close();
  }
  frames.push(read());
  await new Promise(resolve => {
    function frame() {
      frames.push(read());
      if (performance.now() - start >= 340) resolve();
      else requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  });
  return {before, frames};
}"""


class DialogMotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    @contextmanager
    def scene(self, *, width=1440, scheme="light", motion="no-preference"):
        context = self.browser.new_context(
            viewport={"width": width, "height": 844 if width < 600 else 1000},
            color_scheme=scheme, reduced_motion=motion,
        )
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        try:
            response = page.goto(BASE + "/work/", wait_until="networkidle")
            self.assertEqual(response.status, 200)
            page.evaluate("document.fonts.ready")
            expect(page.locator("[data-product-previews]")).to_have_attribute("data-dialogs-ready", "true")
            expect(page.locator("html")).to_have_attribute("data-theme", scheme)
            trigger = page.get_by_role("link", name="Explore Manulife Advisor AI Underwriting Assistant", exact=True)
            trigger.scroll_into_view_if_needed()
            trigger.focus()
            dialog_id = trigger.get_attribute("data-product-open")
            yield page, trigger, page.locator("#" + dialog_id)
            self.assertEqual(errors, [])
        finally:
            context.close()

    def sample(self, page, dialog, action):
        return page.evaluate(SAMPLE, {"id": dialog.get_attribute("id"), "action": action})

    def assert_scrim_fade(self, result, action):
        frames = result["frames"]
        opaque = frames[-1] if action == "open" else result["before"]
        self.assertGreater(opaque["backdropAlpha"], 0, "Open dialog has no effective scrim")
        intermediate = any(0 < frame["backdropAlpha"] < opaque["backdropAlpha"] for frame in frames)
        # A generated ::backdrop paint transition is a valid fallback when a
        # loaded host skips a short fade's intermediate rAFs. Surface opacity
        # and backdrop display/overlay transitions do NOT establish scrim fade.
        live = any(
            animation["pseudo"] == "::backdrop"
            and animation["property"] in {"background-color", "opacity"}
            and animation["state"] == "running"
            and animation["currentTime"] is not None
            and 0 <= animation["currentTime"] < animation["duration"]
            for frame in frames for animation in frame["animations"]
        )
        self.assertTrue(intermediate or live, f"Scrim {action} has neither intermediate effective alpha nor a live backdrop paint transition")
        if action == "close":
            self.assertEqual(frames[-1]["backdropAlpha"], 0)

    def test_native_entry_has_live_surface_and_scrim_transitions(self):
        for width in [390, 1440]:
            for scheme in ["light", "dark"]:
                with self.subTest(width=width, scheme=scheme), self.scene(width=width, scheme=scheme) as (page, trigger, dialog):
                    result = self.sample(page, dialog, "open")
                    frames = result["frames"]
                    partial = [frame for frame in frames if 0 < frame["opacity"] < 1]
                    self.assertTrue(partial, "Native showModal() jumps straight to opaque; no entry fade rendered")
                    self.assertTrue(all(frame["modal"] for frame in partial))
                    properties = {animation["property"] for frame in partial for animation in frame["animations"]}
                    self.assertIn("opacity", properties)
                    self.assert_scrim_fade(result, "open")
                    durations = [animation["duration"] for frame in partial for animation in frame["animations"]]
                    self.assertTrue(all(0 < value < 300 for value in durations))
                    self.assertEqual(frames[-1]["opacity"], 1)
                    self.assertEqual(frames[-1]["display"], "flex")
                    self.assertEqual(frames[-1]["direction"], "column")
                    expect(dialog.get_by_role("button", name="Close product details", exact=True)).to_be_focused()
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth-innerWidth"), 1)


    def test_native_exit_retains_surface_scrim_and_geometry_until_faded(self):
        for width in [390, 1440]:
            for scheme in ["light", "dark"]:
                with self.subTest(width=width, scheme=scheme), self.scene(width=width, scheme=scheme) as (page, trigger, dialog):
                    entry = self.sample(page, dialog, "open")
                    entry_duration = max(animation["duration"] for frame in entry["frames"] for animation in frame["animations"])
                    result = self.sample(page, dialog, "close")
                    frames, before = result["frames"], result["before"]
                    self.assertFalse(frames[0]["open"], "CSS must not delay native close()")
                    partial = [frame for frame in frames if frame["display"] != "none" and 0 < frame["opacity"] < 1]
                    self.assertTrue(partial, "Native close() removes the surface before an exit fade can render")
                    properties = {animation["property"] for frame in partial for animation in frame["animations"]}
                    self.assertTrue({"opacity", "display", "overlay"} <= properties)
                    exit_duration = max(animation["duration"] for frame in partial for animation in frame["animations"])
                    self.assertLess(exit_duration, entry_duration)
                    self.assertLess(exit_duration, 300)
                    self.assert_scrim_fade(result, "close")
                    for frame in partial:
                        self.assertEqual(frame["display"], "flex")
                        self.assertEqual(frame["direction"], "column", "Closing must not swap the reading stack into a row")
                        self.assertEqual(frame["shadow"], before["shadow"])
                        self.assertEqual(frame["overlay"], "auto", "Exiting surface leaves the top layer prematurely")
                        for axis, value in before["rect"].items():
                            self.assertAlmostEqual(frame["rect"][axis], value, delta=1, msg=f"Exit changes surface {axis}")
                        for expected_child, actual_child in zip(before["children"], frame["children"]):
                            for axis, value in expected_child.items():
                                self.assertAlmostEqual(actual_child[axis], value, delta=1, msg=f"Exit reflows dialog content {axis}")
                    self.assertEqual(frames[-1]["display"], "none")
                    self.assertEqual(frames[-1]["opacity"], 0)
                    expect(trigger).to_be_focused()
                    expect(page.locator("body")).not_to_have_css("position", "fixed")


    def test_reduced_motion_keeps_a_brief_fade_without_spatial_travel(self):
        for width in [390, 1440]:
            for scheme in ["light", "dark"]:
                with self.subTest(width=width, scheme=scheme), self.scene(width=width, scheme=scheme, motion="reduce") as (page, trigger, dialog):
                    durations = []
                    for action in ["open", "close"]:
                        result = self.sample(page, dialog, action)
                        self.assert_scrim_fade(result, action)
                        partial = [frame for frame in result["frames"] if frame["display"] != "none" and 0 < frame["opacity"] < 1]
                        # A loaded host can skip every intermediate frame of a
                        # 70ms fade. Require a live generated opacity transition,
                        # not an intermediate rAF sample that timing can miss.
                        frames = result["frames"]
                        live = [animation for frame in frames for animation in frame["animations"]]
                        self.assertTrue(any(animation["property"] == "opacity" for animation in live), f"Reduced-motion {action} has no live opacity transition")
                        self.assertTrue(all(0 < animation["duration"] <= 100 for animation in live), "Reduced-motion fade is not shorter than normal motion")
                        durations.append(max(animation["duration"] for animation in live))
                        settled = frames[-1]
                        self.assertEqual(settled["opacity"], 1 if action == "open" else 0)
                        self.assertEqual(settled["display"], "flex" if action == "open" else "none")
                        self.assertEqual(settled["modal"], action == "open")
                        for frame in result["frames"]:
                            self.assertEqual(frame["transform"], "none")
                            self.assertEqual(frame["translate"], "none")
                            self.assertEqual(frame["scale"], "none")
                        for frame in partial:
                            for axis, value in result["frames"][0]["rect"].items():
                                self.assertAlmostEqual(frame["rect"][axis], value, delta=1, msg="Reduced motion moves the surface")
                    self.assertLess(durations[1], durations[0], "Reduced exit must be faster than reduced entry")
                    expect(trigger).to_be_focused()
                    expect(page.locator("body")).not_to_have_css("position", "fixed")


    def test_interrupted_entry_and_exit_keep_native_keyboard_focus_and_scroll(self):
        for width in [390, 1440]:
            for scheme in ["light", "dark"]:
                for motion in ["no-preference", "reduce"]:
                    with self.subTest(width=width, scheme=scheme, motion=motion), self.scene(width=width, scheme=scheme, motion=motion) as (page, trigger, dialog):
                        original_y = page.evaluate("scrollY")
                        # Deterministic generated-transition stress-state check,
                        # NOT rendered midpoint/smoothness evidence. Create,
                        # observe and interrupt in one browser operation so no
                        # CDP round trip can consume the 100ms reduced entry.
                        interrupted_entry = dialog.evaluate("""dialog => {
                          document.querySelector(`[data-product-open="${dialog.id}"]`).click();
                          getComputedStyle(dialog).opacity;
                          const entry = dialog.getAnimations().filter(a =>
                            a.transitionProperty === 'opacity' && !a.effect.pseudoElement
                          ).map(a => ({state:a.playState, currentTime:a.currentTime,
                            duration:a.effect.getComputedTiming().duration}));
                          const before = {open:dialog.open, modal:dialog.matches(':modal'),
                            focusInside:dialog.contains(document.activeElement),
                            scrollLocked:getComputedStyle(document.body).position === 'fixed', entry};
                          dialog.close();
                          return {before, closed:!dialog.open, modalAfter:dialog.matches(':modal')};
                        }""")
                        before = interrupted_entry["before"]
                        self.assertTrue(before["open"] and before["modal"])
                        self.assertTrue(before["focusInside"] and before["scrollLocked"])
                        self.assertTrue(before["entry"], "Rapid close must exercise a genuine generated opacity entry")
                        for animation in before["entry"]:
                            self.assertEqual(animation["state"], "running")
                            self.assertIsNotNone(animation["currentTime"])
                            self.assertGreater(animation["duration"], 0)
                            self.assertGreaterEqual(animation["currentTime"], 0)
                            self.assertLess(animation["currentTime"], animation["duration"], "Entry finished before interruption")
                        self.assertTrue(interrupted_entry["closed"], "Native close() must not be delayed")
                        self.assertFalse(interrupted_entry["modalAfter"])
                        expect(dialog).not_to_have_attribute("open", "")
                        expect(page.locator("body")).not_to_have_css("position", "fixed")
                        expect(trigger).to_be_focused()
                        self.assertAlmostEqual(page.evaluate("scrollY"), original_y, delta=1)
                        dialog.evaluate("e => Promise.allSettled(e.getAnimations({subtree:true}).map(a => a.finished))")
                        # Separate real keyboard Enter/Escape coverage remains;
                        # it does not pretend a short real-time midpoint was seen.
                        trigger.press("Enter")
                        self.assertTrue(dialog.evaluate("e => e.open && e.matches(':modal')"))
                        dialog.evaluate("e => Promise.allSettled(e.getAnimations({subtree:true}).map(a => a.finished))")
                        # Reopen synchronously after the application's native
                        # close listener. This measures a genuine unfinished exit
                        # without Python/CDP round trips consuming the 70ms path.
                        dialog.evaluate("""dialog => {
                          window.__rapidReopen = new Promise(resolve => {
                            dialog.addEventListener('close', () => {
                              const style = getComputedStyle(dialog);
                              const exit = {open:dialog.open, display:style.display,
                                overlay:style.overlay,
                                opacityTransition:dialog.getAnimations().some(a =>
                                  a.transitionProperty === 'opacity' && a.playState === 'running')};
                              document.querySelector(`[data-product-open="${dialog.id}"]`).click();
                              resolve(exit);
                            }, {once:true});
                          });
                        }""")
                        page.keyboard.press("Escape")
                        interrupted = page.evaluate("window.__rapidReopen")
                        self.assertEqual(interrupted, {"open": False, "display": "flex", "overlay": "auto", "opacityTransition": True})
                        self.assertTrue(dialog.evaluate("e => e.open && e.matches(':modal')"))
                        expect(page.locator("body")).to_have_css("position", "fixed")
                        expect(dialog.get_by_role("button", name="Close product details", exact=True)).to_be_focused()
                        # Await this specific reentry, not an arbitrary sleep.
                        dialog.evaluate("e => Promise.allSettled(e.getAnimations({subtree:true}).map(a => a.finished))")
                        self.assertEqual(dialog.evaluate("e => Number(getComputedStyle(e).opacity)"), 1)
                        for _ in range(6):
                            page.keyboard.press("Tab")
                            self.assertTrue(dialog.evaluate("e => e.contains(document.activeElement)"))
                        dialog.get_by_role("button", name="Close", exact=True).click()
                        expect(dialog).not_to_have_attribute("open", "")
                        dialog.evaluate("e => Promise.allSettled(e.getAnimations({subtree:true}).map(a => a.finished))")
                        expect(dialog).not_to_be_visible()
                        expect(trigger).to_be_focused()
                        expect(page.locator("body")).not_to_have_css("position", "fixed")
                        self.assertAlmostEqual(page.evaluate("scrollY"), original_y, delta=1)


    def test_closed_surface_does_not_block_rapid_pointer_reopen(self):
        for width in [390, 1440]:
            for motion in ["no-preference", "reduce"]:
                with self.subTest(width=width, motion=motion), self.scene(width=width, motion=motion) as (page, trigger, dialog):
                    point = trigger.bounding_box()
                    point = {"x": point["x"] + point["width"] / 2, "y": point["y"] + point["height"] / 2}
                    self.sample(page, dialog, "open")
                    dialog.evaluate("""(dialog, point) => {
                      window.__exitHitTest = new Promise(resolve => {
                        dialog.addEventListener('close', () => {
                          const hit = document.elementFromPoint(point.x, point.y);
                          resolve({open:dialog.open, display:getComputedStyle(dialog).display,
                            hitTrigger:!!hit?.closest('[data-product-open]')});
                        }, {once:true});
                      });
                    }""", point)
                    page.keyboard.press("Escape")
                    hit_test = page.evaluate("window.__exitHitTest")
                    self.assertFalse(hit_test["open"])
                    self.assertEqual(hit_test["display"], "flex", "Hit testing must exercise a retained exit surface")
                    self.assertTrue(hit_test["hitTrigger"], "Closed surface/backdrop blocks the returned trigger during its exit")
                    trigger.click()
                    self.assertTrue(dialog.evaluate("e => e.open && e.matches(':modal')"))
                    expect(dialog.get_by_role("button", name="Close product details", exact=True)).to_be_focused()


if __name__ == "__main__":
    unittest.main(verbosity=2)
