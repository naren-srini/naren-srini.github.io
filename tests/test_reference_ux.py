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


EVIDENCE_PROBE = """({selector}) => {
  const target=document.querySelector(selector);
  if(!target)throw new Error('Missing evidence probe target');
  const state=window.__referenceEvidence={animations:[],samples:[],done:false,stop:false,
    phase:'arrival',phaseStarted:performance.now()};
  const seen=new Map();
  function sample(now){
    const style=getComputedStyle(target),rect=target.getBoundingClientRect();
    const intersection={width:Math.max(0,Math.min(rect.right,innerWidth)-Math.max(rect.left,0)),
      height:Math.max(0,Math.min(rect.bottom,innerHeight)-Math.max(rect.top,0))};
    const row={time:now,phase:state.phase,intersection,opacity:Number(style.opacity),active:[]};
    for(const animation of target.getAnimations()){
      if(animation.effect?.target!==target||animation.effect.pseudoElement||seen.has(animation))continue;
      const id=seen.size,timing=animation.effect.getComputedTiming();
      seen.set(animation,id);
      state.animations.push({id,duration:timing.duration,iterations:timing.iterations,frames:animation.effect.getKeyframes()});
    }
    for(const [animation,id]of seen){
      const timing=animation.effect.getComputedTiming();
      row.active.push({id,currentTime:animation.currentTime,startTime:animation.startTime,
        delay:timing.delay,activeDuration:timing.activeDuration,progress:timing.progress,
        playState:animation.playState});
    }
    state.samples.push(row);
    if(now-state.phaseStarted>=1800)state.done=true;
    // Observe continuously across exit/reentry, including reused Animation objects.
    if(!state.stop)requestAnimationFrame(sample);
  }
  requestAnimationFrame(sample);
}"""


class ReferenceUXTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime = sync_playwright().start()
        cls.browser = cls.runtime.chromium.launch(channel="chrome", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()

    def test_scrolled_evidence_arrives_once(self):
        context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        try:
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            target = page.locator("main .research-letter")
            self.assertEqual(target.count(), 1)
            self.assertGreater(target.bounding_box()["y"], 1000, "The test needs initially below-fold evidence")
            page.evaluate(EVIDENCE_PROBE, {"selector": ".research-letter"})
            page.mouse.move(700, 700)
            page.mouse.wheel(0, target.bounding_box()["y"] - 180)
            page.wait_for_function("window.__referenceEvidence.done", timeout=6000)
            first = page.evaluate("window.__referenceEvidence")
            effects = [a for a in first["animations"] if any("opacity" in f for f in a["frames"])]
            self.assertEqual(len(effects), 1, "One actual group-opacity arrival must be generated: " + str(first["animations"]))
            entrance = effects[0]
            self.assertTrue(isinstance(entrance["duration"], (int, float)) and 300 <= entrance["duration"] <= 450)
            self.assertEqual(entrance["iterations"], 1)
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
            self.assertGreaterEqual(len(keyframe_opacities), 2)
            self.assertGreater(keyframe_opacities[-1], keyframe_opacities[0],
                               "The qualifying effect must fade in, not fade out and revert")
            self.assertTrue(all(later >= earlier for earlier, later
                                in zip(keyframe_opacities, keyframe_opacities[1:])),
                            "Entrance opacity keyframes must not decrease")
            intermediate = [
                (sample, timing)
                for sample in first["samples"] for timing in sample["active"]
                if timing["id"] == entrance["id"] and timing["playState"] == "running"
                and isinstance(timing["currentTime"], (int, float))
                and timing["delay"] <= timing["currentTime"] < timing["delay"] + timing["activeDuration"]
                and timing["progress"] is not None and 0 < timing["progress"] < 1
                and sample["intersection"]["width"] > 0 and sample["intersection"]["height"] > 0
                and 0.01 < sample["opacity"] < 0.98
            ]
            self.assertGreaterEqual(len({round(sample["opacity"], 3) for sample, _ in intermediate}), 2,
                                    "Need visible intermediate opacity during this exact arrival")
            self.assertTrue(any(
                later["opacity"] > earlier["opacity"] + 0.001
                and later_timing["currentTime"] > earlier_timing["currentTime"]
                and later_timing["progress"] > earlier_timing["progress"]
                for (earlier, earlier_timing), (later, later_timing)
                in zip(intermediate, intermediate[1:])
            ), "Rendered opacity must increase as that same 300–450ms entrance advances")
            self.assertAlmostEqual(first["samples"][-1]["opacity"], 1, delta=0.01)
            page.evaluate("scrollTo({top:0,behavior:'instant'})")
            page.wait_for_function("""() => {
              const last=window.__referenceEvidence.samples.at(-1);
              return document.querySelector('.research-letter').getBoundingClientRect().top>innerHeight
                && last.intersection.height===0;
            }""")
            page.evaluate("""() => {
              const state=window.__referenceEvidence;
              state.phase='reentry';state.phaseStarted=performance.now();state.done=false;
            }""")
            page.mouse.wheel(0, target.bounding_box()["y"] - 180)
            page.wait_for_function("window.__referenceEvidence.done", timeout=6000)
            repeat = page.evaluate("() => {window.__referenceEvidence.stop=true;return window.__referenceEvidence;}")
            self.assertEqual(repeat["animations"], first["animations"], "Evidence must not generate new effects on reentry")
            reentry = [sample for sample in repeat["samples"] if sample["phase"] == "reentry"]
            self.assertTrue(reentry)
            self.assertGreater(reentry[-1]["intersection"]["width"], 0, "The second wheel must really reenter the viewport")
            self.assertGreater(reentry[-1]["intersection"]["height"], 0, "The second wheel must really reenter the viewport")
            for sample in reentry:
                self.assertAlmostEqual(sample["opacity"], 1, delta=0.01)

            # Object identity is not run identity: retain and check its entire clock.
            playback = [timing for sample in repeat["samples"] for timing in sample["active"]
                        if timing["id"] == entrance["id"]]
            active = [
                timing["playState"] in ("running", "paused")
                and isinstance(timing["currentTime"], (int, float))
                and timing["delay"] <= timing["currentTime"] < timing["delay"] + timing["activeDuration"]
                and timing["progress"] is not None
                for timing in playback
            ]
            self.assertEqual(sum(running and (i == 0 or not active[i - 1])
                                 for i, running in enumerate(active)), 1,
                             "The same Animation object must not enter another active run")
            for earlier, later in zip(playback, playback[1:]):
                for clock in ("currentTime", "progress"):
                    if isinstance(earlier[clock], (int, float)) and isinstance(later[clock], (int, float)):
                        self.assertGreaterEqual(later[clock], earlier[clock] - 0.000001,
                                                "The entrance must not rewind its " + clock)
                if earlier["startTime"] is not None and later["startTime"] is not None:
                    self.assertAlmostEqual(later["startTime"], earlier["startTime"], delta=0.001,
                                           msg="The entrance must not restart on a new timeline origin")
        finally:
            context.close()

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
