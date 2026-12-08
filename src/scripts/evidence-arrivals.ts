/** Selected evidence only; a document never rearms after settling. */
export {};

function initializeEvidenceArrivals(): void {
  const groups = Array.from(
    document.querySelectorAll<HTMLElement>("[data-motion-reveal]")
  );
  const pending = new Set<HTMLElement>();
  const active = new Map<HTMLElement, Animation>();
  let observer: IntersectionObserver | undefined;
  let stopped = false;

  const stop = (): void => {
    if (stopped) return;
    stopped = true;
    try {
      observer?.disconnect();
    } catch {}
    pending.clear();
    for (const group of groups) group.removeAttribute("data-motion-pending");
    const animations = Array.from(active.values());
    active.clear();
    for (const animation of animations) {
      try {
        animation.cancel();
      } catch {}
    }
  };

  const settleGroup = (group: HTMLElement): void => {
    pending.delete(group);
    group.removeAttribute("data-motion-pending");
    const animation = active.get(group);
    active.delete(group);
    try {
      observer?.unobserve(group);
      animation?.cancel();
      if (!pending.size) observer?.disconnect();
    } catch {
      stop();
    }
  };

  try {
    if (
      !groups.length ||
      typeof window.IntersectionObserver !== "function" ||
      typeof Element.prototype.animate !== "function" ||
      typeof window.matchMedia !== "function" ||
      document.visibilityState !== "visible" ||
      location.hash ||
      (performance.getEntriesByType("navigation")[0] as
        | PerformanceNavigationTiming
        | undefined)?.type === "back_forward"
    ) {
      return;
    }

    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    const printing = window.matchMedia("print");
    if (reduced.matches || printing.matches) return;

    observer = new IntersectionObserver(entries => {
      if (stopped) return;
      try {
        if (
          reduced.matches || printing.matches || location.hash ||
          document.visibilityState !== "visible"
        ) {
          stop();
          return;
        }
        for (const entry of entries) {
          const group = entry.target as HTMLElement;
          // Consume before starting: duplicate callbacks and reentry cannot replay.
          if (!entry.isIntersecting || !pending.delete(group)) continue;
          observer?.unobserve(group);
          if (group.getBoundingClientRect().bottom <= 0) {
            settleGroup(group);
            continue;
          }
          const animation = group.animate(
            [{ opacity: 0 }, { opacity: 1 }],
            {
              duration: 380,
              easing: "cubic-bezier(0.16, 1, 0.3, 1)",
              iterations: 1,
              fill: "both",
            }
          );
          active.set(group, animation);
          // WAAPI owns the first frame before the pending CSS is released.
          group.removeAttribute("data-motion-pending");
          void animation.finished.then(
            () => {
              if (active.get(group) === animation) settleGroup(group);
            },
            () => {
              // Our own cancellations remove ownership first; other failures open all.
              if (active.get(group) === animation) stop();
            }
          );
        }
        if (!pending.size) observer?.disconnect();
      } catch {
        stop();
      }
    });

    // Every reset is terminal for this document, including a BFCache restoration.
    reduced.addEventListener("change", stop);
    printing.addEventListener("change", stop);
    window.addEventListener("beforeprint", stop);
    window.addEventListener("pagehide", stop);
    window.addEventListener("pageshow", event => {
      if (event.persisted) stop();
    });
    window.addEventListener("hashchange", stop);
    window.addEventListener("popstate", stop);
    document.addEventListener("beforematch", stop, true);
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState !== "visible") stop();
    });
    document.addEventListener("focusin", event => {
      if (stopped || !(event.target instanceof Node)) return;
      for (const group of groups) {
        if (group.contains(event.target)) settleGroup(group);
      }
    }, true);

    // Only arm below the initial viewport, after observer and reset handlers exist.
    for (const group of groups) {
      const bounds = group.getBoundingClientRect();
      if (
        bounds.top < window.innerHeight || bounds.height <= 0 ||
        group.contains(document.activeElement)
      ) continue;
      observer.observe(group);
      pending.add(group);
      group.setAttribute("data-motion-pending", "");
    }
    if (!pending.size) stop();
  } catch {
    // Missing APIs, setup/observe/animate/finished failures retain readable content.
    stop();
  }
}

initializeEvidenceArrivals();
