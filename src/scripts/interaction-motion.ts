/* Paint-only feedback: callers update content, ARIA and controls immediately.
   No first-render choreography, opacity loss, timers or queued interactions. */
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const activeFeedback = new Map<HTMLElement, Animation>();

function stopFeedback() {
  activeFeedback.forEach(animation => animation.cancel());
  activeFeedback.clear();
}

reducedMotion.addEventListener("change", () => {
  if (reducedMotion.matches) stopFeedback();
});
window.addEventListener("pagehide", stopFeedback);

export function acknowledgeUpdate(target: HTMLElement | null) {
  if (!target) return;
  activeFeedback.get(target)?.cancel();
  if (reducedMotion.matches || typeof target.animate !== "function") return;

  const animation = target.animate(
    [{ transform: "translateY(3px)" }, { transform: "translateY(0)" }],
    { duration: 160, easing: "cubic-bezier(0.16, 1, 0.3, 1)" }
  );
  animation.id = "portfolio-feedback";
  activeFeedback.set(target, animation);
  const clear = () => {
    if (activeFeedback.get(target) === animation) activeFeedback.delete(target);
  };
  // Cancellation is expected on rapid input or a changed motion preference.
  animation.finished.then(clear, clear);
}
