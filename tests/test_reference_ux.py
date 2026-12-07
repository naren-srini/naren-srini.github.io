"""Reference-led UX contracts against the real production build."""
import math
import os
import unittest
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PORTFOLIO_URL", "http://127.0.0.1:4325").rstrip("/")

HERO_PROBE = """(() => {
  const state=window.__referenceHero={animations:[],samples:[],foundAt:null,timedOut:false,done:false};
  const seen=new Map();
  let hero=null;
  const overallTimer=setTimeout(()=>{state.timedOut=true;state.done=true;},5000);
  function sample(now){
    if(state.done)return;
    hero=hero||document.querySelector('[data-home-intro]')||document.querySelector('.product-intro');
    if(hero){
      if(state.foundAt===null)state.foundAt=now;
      const style=getComputedStyle(hero);
      const rendered={time:now,opacity:Number(style.opacity),transform:style.transform,animations:[]};
      for(const animation of hero.getAnimations()){
        if(animation.effect?.target!==hero||animation.effect.pseudoElement||seen.has(animation))continue;
        const id=seen.size, timing=animation.effect.getComputedTiming();
        seen.set(animation,id);
        state.animations.push({id,name:animation.animationName||'',duration:timing.duration,
          iterations:timing.iterations,frames:animation.effect.getKeyframes()});
      }
      // Keep finished effects too: getAnimations() drops animations without fill.
      for(const [animation,id] of seen){
        const timing=animation.effect.getComputedTiming();
        rendered.animations.push({id,currentTime:animation.currentTime,delay:timing.delay,
          duration:timing.duration,activeDuration:timing.activeDuration,progress:timing.progress,
          playState:animation.playState});
      }
      state.samples.push(rendered);
    }
    if(state.foundAt!==null&&now-state.foundAt>=1600){
      clearTimeout(overallTimer);
      state.done=true;
    }else requestAnimationFrame(sample);
  }
  requestAnimationFrame(sample);
})();"""


class ReferenceUXTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_home_evidence_precedes_the_complete_delivery_walkthrough(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            work = page.locator("main #selected-work")
            self.assertEqual(work.count(), 1)
            self.assertEqual(page.locator("main [data-delivery-journey]").count(), 1)
            self.assertTrue(
                work.evaluate("e => Boolean(e.compareDocumentPosition(document.querySelector('[data-delivery-journey]')) & Node.DOCUMENT_POSITION_FOLLOWING)"),
                "Selected evidence must lead into the full delivery explanation, not follow it",
            )
            self.assertEqual(page.locator("[data-delivery-stage]").count(), 7)
        finally:
            context.close()

    def test_first_home_arrival_has_a_bounded_visible_fade(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.add_init_script(HERO_PROBE)
            page.goto(BASE + "/", wait_until="domcontentloaded")
            page.wait_for_function("window.__referenceHero.done", timeout=7000)
            state = page.evaluate("window.__referenceHero")
            self.assertEqual(page.evaluate("document.visibilityState"), "visible")
            self.assertIsNotNone(state["foundAt"], "Home hero was never found")
            self.assertFalse(state["timedOut"], "Hero observation did not finish within the overall timeout")
            opacity_animations = [
                animation for animation in state["animations"]
                if any("opacity" in frame for frame in animation["frames"])
            ]
            self.assertEqual(
                len(opacity_animations), 1,
                "Expected one hero opacity entrance, without competing opacity effects: "
                + str(state["animations"]),
            )
            entrance = opacity_animations[0]
            self.assertTrue(
                isinstance(entrance["duration"], (int, float))
                and 600 <= entrance["duration"] <= 800,
                "The opacity-changing hero entrance itself must last 600–800ms: " + str(entrance),
            )
            self.assertEqual(entrance["iterations"], 1, "The hero entrance must finish after one iteration")
            keyframe_opacities = []
            for frame in entrance["frames"]:
                if "opacity" not in frame:
                    continue
                value = str(frame["opacity"]).strip()
                try:
                    opacity = float(value[:-1]) / 100 if value.endswith("%") else float(value)
                except ValueError:
                    continue
                if math.isfinite(opacity):
                    keyframe_opacities.append(opacity)
            self.assertGreater(
                len(set(keyframe_opacities)), 1,
                "The qualifying entrance must itself have opacity-changing keyframes: " + str(entrance),
            )
            opacities = [sample["opacity"] for sample in state["samples"]]
            self.assertTrue(opacities)
            self.assertLess(min(opacities), 0.98, "A declaration without rendered opacity change is not an entrance")
            self.assertAlmostEqual(opacities[-1], 1, delta=0.01)

            # Join rendered opacity to this exact effect, not another animation's clock.
            entrance_samples = [
                (sample, timing)
                for sample in state["samples"]
                for timing in sample["animations"]
                if timing["id"] == entrance["id"]
            ]
            intermediate = [
                (sample, timing) for sample, timing in entrance_samples
                if timing["playState"] == "running"
                and isinstance(timing["currentTime"], (int, float))
                and timing["delay"] <= timing["currentTime"] < timing["delay"] + timing["activeDuration"]
                and timing["progress"] is not None and 0 < timing["progress"] < 1
                and 0.01 < sample["opacity"] < 0.98
            ]
            self.assertGreaterEqual(
                len({round(sample["opacity"], 3) for sample, _ in intermediate}), 2,
                "Need two distinct rendered intermediate opacities during the opacity entrance's active interval: "
                + str(entrance_samples),
            )
            self.assertTrue(
                any(
                    later["opacity"] > earlier["opacity"] + 0.001
                    and later_timing["currentTime"] > earlier_timing["currentTime"]
                    and later_timing["progress"] > earlier_timing["progress"]
                    for (earlier, earlier_timing), (later, later_timing)
                    in zip(intermediate, intermediate[1:])
                ),
                "Rendered opacity must increase as that same entrance advances: " + str(intermediate),
            )
            settled = [
                sample for sample, timing in entrance_samples
                if timing["playState"] == "finished"
                and isinstance(timing["currentTime"], (int, float))
                and timing["currentTime"] >= timing["delay"] + timing["activeDuration"]
            ]
            self.assertGreaterEqual(len(settled), 2, "The opacity entrance never visibly settled after finishing")
            for sample in settled:
                self.assertAlmostEqual(sample["opacity"], 1, delta=0.01)
            self.assertTrue(page.locator('.intro-actions a[href="/work/"]').is_visible())
        finally:
            context.close()


if __name__ == "__main__":
    unittest.main()
