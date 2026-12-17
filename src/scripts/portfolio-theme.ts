// Keep this classic-script controller's declarations out of other controllers.
(() => {
type Preference = "system" | "light" | "dark";
const key = "naren-portfolio-theme";
const media = window.matchMedia("(prefers-color-scheme: dark)");
const toggle = document.querySelector<HTMLInputElement>("#theme-toggle");
function storedPreference(fallback: Preference = "system"): Preference {
  try { const value = localStorage.getItem(key); return value === "light" || value === "dark" ? value : "system"; }
  catch { return fallback; }
}
let preference: Preference = storedPreference();
let unsavedOverride = false;
function apply(): void {
  document.documentElement.dataset.theme = preference === "system" ? (media.matches ? "dark" : "light") : preference;
  // Theme backgrounds switch atomically. Finish generated color transitions
  // in the same rendering turn so old-theme ink never sits on the new ground.
  // Subsequent hover/focus feedback keeps its normal transition behavior.
  if (typeof CSSTransition !== "undefined") {
    for (const animation of document.getAnimations()) {
      if (animation instanceof CSSTransition && /color$/.test(animation.transitionProperty)) {
        animation.finish();
      }
    }
  }
  if (toggle) toggle.checked = document.documentElement.dataset.theme === "dark";
}
toggle?.addEventListener("change", () => {
  preference = toggle.checked ? "dark" : "light";
  try {
    localStorage.setItem(key, preference);
    unsavedOverride = false;
  } catch {
    // Keep an explicit choice usable in this document when persistence fails.
    unsavedOverride = true;
  }
  apply();
});
media.addEventListener("change", () => { if (preference === "system") apply(); });
window.addEventListener("pageshow", () => {
  if (!unsavedOverride) preference = storedPreference(preference);
  apply();
});
window.addEventListener("storage", (event) => {
  if (event.key === key || event.key === null) {
    preference = storedPreference(preference);
    unsavedOverride = false;
    apply();
  }
});
apply();
if (toggle) toggle.closest<HTMLElement>(".theme-toggle")!.hidden = false;
})();
