export {};

/** Reading-position enhancement only. Links and every chapter are native HTML. */
const root = document.querySelector<HTMLElement>("[data-delivery-journey]");
if (root) {
  const chapters = [
    ...root.querySelectorAll<HTMLElement>("[data-delivery-stage]"),
  ];
  const links = [
    ...root.querySelectorAll<HTMLAnchorElement>("[data-delivery-link]"),
  ];
  const guide = root.querySelector<HTMLElement>("[data-delivery-guide]");
  const scroller = root.querySelector<HTMLElement>("[data-delivery-scroller]");
  const position = root.querySelector<HTMLElement>("[data-delivery-position]");
  const header = document.querySelector<HTMLElement>(".site-header");
  const compact = window.matchMedia("(max-width: 60rem), (max-height: 36rem)");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

  if (
    chapters.length &&
    links.length === chapters.length &&
    guide &&
    scroller
  ) {
    let pending = false;
    let current = -1;
    let headerHeight = -1;
    let guideHeight = -1;
    let pointerWithin = false;
    let pauseUntil = 0;
    const update = () => {
      pending = false;
      const measuredHeader = header?.getBoundingClientRect().height ?? 0;
      const measuredGuide = guide.getBoundingClientRect().height;
      // Local measurements also cover a wrapped masthead and enlarged text.
      if (measuredHeader !== headerHeight) {
        headerHeight = measuredHeader;
        root.style.setProperty("--delivery-header-height", `${headerHeight}px`);
      }
      if (measuredGuide !== guideHeight) {
        guideHeight = measuredGuide;
        root.style.setProperty("--delivery-guide-height", `${guideHeight}px`);
      }
      const headerInset =
        header && getComputedStyle(header).position === "sticky"
          ? headerHeight
          : 0;
      const fontSize = parseFloat(getComputedStyle(document.documentElement).fontSize);
      // Compact chrome must leave about three body-text lines to read. A
      // desktop side index needs only to fit, with its top/bottom breathing room.
      const reserve = compact.matches ? 6 * fontSize : 32;
      root.dataset.deliverySticky = String(
        innerHeight - headerInset - guideHeight >= reserve
      );
      const stickyGuide = getComputedStyle(guide).position === "sticky";
      const top = headerInset + (compact.matches && stickyGuide ? guideHeight : 0);
      const readingLine = Math.min(
        innerHeight - 1,
        top + Math.min(120, Math.max(32, (innerHeight - top) * 0.2))
      );
      const bounds = chapters.map(chapter => chapter.getBoundingClientRect());
      let next = 0;
      bounds.forEach((rect, index) => {
        if (rect.top <= readingLine) next = index;
      });
      const distance = bounds[next + 1]?.top ?? bounds[next].bottom;
      const fraction = Math.max(
        0,
        Math.min(
          1,
          (readingLine - bounds[next].top) /
            Math.max(1, distance - bounds[next].top)
        )
      );
      root.style.setProperty(
        "--delivery-progress",
        String(Math.min(1, (next + fraction) / (chapters.length - 1)))
      );
      if (next === current) return;
      current = next;
      root.dataset.currentStage = chapters[next].dataset.deliveryStage;
      if (position) position.textContent = String(next + 1).padStart(2, "0");
      links.forEach((link, index) => {
        if (index === next) link.setAttribute("aria-current", "step");
        else link.removeAttribute("aria-current");
      });
      // Never use scrollIntoView: it can scroll ancestors, including the page.
      // Only the small horizontal index is allowed to follow the current stage.
      if (
        compact.matches &&
        !pointerWithin &&
        performance.now() >= pauseUntil &&
        !guide.contains(document.activeElement)
      ) {
        const active = links[next].getBoundingClientRect();
        const viewport = scroller.getBoundingClientRect();
        if (
          active.left < viewport.left + 4 ||
          active.right > viewport.right - 4
        ) {
          const left =
            scroller.scrollLeft +
            active.left -
            viewport.left -
            (viewport.width - active.width) / 2;
          if (typeof scroller.scrollTo === "function") {
            scroller.scrollTo({
              left,
              behavior: reduced.matches ? "auto" : "smooth",
            });
          } else scroller.scrollLeft = left;
        }
      }
    };
    const schedule = () => {
      if (pending) return;
      pending = true;
      if (typeof window.requestAnimationFrame === "function")
        window.requestAnimationFrame(update);
      else window.setTimeout(update, 16);
    };
    root.dataset.deliveryReady = "true";
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });
    window.addEventListener("pageshow", schedule);
    const stopFollow = () => {
      // Cancel native smooth motion without moving the document or either axis.
      if (typeof scroller.scrollTo === "function") {
        scroller.scrollTo({
          left: scroller.scrollLeft,
          top: scroller.scrollTop,
          behavior: "instant",
        });
      }
    };
    const pauseFollow = () => {
      pauseUntil = performance.now() + 1500;
      stopFollow();
    };
    guide.addEventListener("focusin", pauseFollow);
    guide.addEventListener("pointerenter", event => {
      pointerWithin = event.pointerType !== "touch";
      if (pointerWithin) stopFollow();
    });
    guide.addEventListener("pointerleave", () => {
      pointerWithin = false;
    });
    guide.addEventListener("pointerdown", pauseFollow, { passive: true });
    guide.addEventListener("wheel", pauseFollow, { passive: true });
    guide.addEventListener("keydown", event => {
      if (
        ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End", "PageUp", "PageDown", " "].includes(event.key)
      ) pauseFollow();
    });
    compact.addEventListener("change", schedule);
    reduced.addEventListener("change", () => {
      if (reduced.matches) stopFollow();
      schedule();
    });
    if (typeof ResizeObserver === "function") {
      const observer = new ResizeObserver(schedule);
      observer.observe(guide);
      if (header) observer.observe(header);
      observer.observe(root);
    }
    document.fonts?.ready.then(schedule);
    update();
  }
}
