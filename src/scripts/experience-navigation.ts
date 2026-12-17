// Reading-state enhancement only. Anchors, history, focus and document scrolling
// belong to the browser; this module may scroll only the career index itself.
const root = document.querySelector<HTMLElement>(".experience-page");
const index = root?.querySelector<HTMLElement>(".experience-index");
const scroller = index?.querySelector<HTMLElement>(
  "[data-experience-scroller]"
);

if (root && index && scroller) {
  const links = Array.from(
    index.querySelectorAll<HTMLAnchorElement>("[data-experience-link]")
  );
  const roles = links.map(link => document.getElementById(link.hash.slice(1)));
  const header = document.querySelector<HTMLElement>(".site-header");
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  let current = -1;
  let frame = 0;
  let pointerWithin = false;
  let pauseUntil = 0;

  function measureIndex() {
    if (!root || !index || !scroller) return;
    // Measure the candidate layout, not the previous fallback, on every resize.
    root.removeAttribute('data-experience-sticky');
    const fontSize = parseFloat(getComputedStyle(document.documentElement).fontSize);
    const headerInset = header && getComputedStyle(header).position === 'sticky'
      ? header.getBoundingClientRect().height : 0;
    const horizontal = scroller.scrollWidth > scroller.clientWidth + 1;
    const firstHeight = links[0]?.getBoundingClientRect().height ?? 0;
    // A horizontal strip needs a complete row and three reading lines below it.
    // A vertical rail must additionally contain at least two complete records.
    const fits = horizontal
      ? scroller.scrollHeight <= scroller.clientHeight + 1 &&
        innerHeight - headerInset - index.getBoundingClientRect().height >= 6 * fontSize
      : scroller.clientHeight >= 2 * firstHeight;
    root.dataset.experienceSticky = String(fits);
    root.style.setProperty('--career-index-height', `${index.getBoundingClientRect().height}px`);
    schedule();
  }

  function follow(link: HTMLAnchorElement) {
    if (
      !index ||
      !scroller ||
      pointerWithin ||
      index.contains(document.activeElement) ||
      performance.now() < pauseUntil
    )
      return;
    const viewport = scroller.getBoundingClientRect();
    const item = link.getBoundingClientRect();
    const horizontal = scroller.scrollWidth > scroller.clientWidth + 1;
    const start = horizontal
      ? item.left - viewport.left
      : item.top - viewport.top;
    const end = horizontal
      ? item.right - viewport.right
      : item.bottom - viewport.bottom;
    const delta = start < 0 ? start : end > 0 ? end : 0;
    if (!delta) return;
    scroller.scrollTo({
      left: scroller.scrollLeft + (horizontal ? delta : 0),
      top: scroller.scrollTop + (horizontal ? 0 : delta),
      behavior: reducedMotion.matches ? "instant" : "smooth",
    });
  }

  function update() {
    frame = 0;
    const headerBottom =
      header && getComputedStyle(header).position === "sticky"
        ? header.getBoundingClientRect().bottom
        : 0;
    const stacked = getComputedStyle(root!.querySelector('.experience-layout')!).display !== 'grid';
    const occlusion = stacked && getComputedStyle(index!).position === 'sticky'
      ? Math.max(headerBottom, index!.getBoundingClientRect().bottom)
      : headerBottom;
    const readingLine = occlusion + Math.min((innerHeight - occlusion) * 0.2, 160);
    let next = 0;
    roles.forEach((role, position) => {
      if (role && role.getBoundingClientRect().top <= readingLine)
        next = position;
    });
    // A short final record may never reach the read line before page end.
    const last = roles.at(-1);
    if (
      Math.ceil(scrollY + innerHeight) >=
        document.documentElement.scrollHeight &&
      last &&
      last.getBoundingClientRect().top < innerHeight
    )
      next = roles.length - 1;
    if (next === current) return;
    links[current]?.removeAttribute("aria-current");
    roles[current]?.removeAttribute("data-active-role");
    links[next].setAttribute("aria-current", "location");
    roles[next]?.setAttribute("data-active-role", "true");
    current = next;
    follow(links[next]);
  }

  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }

  const stopFollow = () => {
    scroller.scrollTo({
      left: scroller.scrollLeft,
      top: scroller.scrollTop,
      behavior: "instant",
    });
  };
  function pauseFollow() {
    pauseUntil = performance.now() + 1500;
    stopFollow();
  }
  index.addEventListener("focusin", stopFollow);
  index.addEventListener("pointerenter", event => {
    pointerWithin = event.pointerType !== "touch";
    if (pointerWithin) stopFollow();
  });
  index.addEventListener("pointerleave", () => {
    pointerWithin = false;
  });
  index.addEventListener("pointerdown", pauseFollow, { passive: true });
  index.addEventListener("wheel", pauseFollow, { passive: true });
  index.addEventListener("keydown", event => {
    if (
      ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End", "PageUp", "PageDown", " "].includes(event.key)
    ) pauseFollow();
  });
  reducedMotion.addEventListener("change", () => {
    if (reducedMotion.matches) stopFollow();
  });
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", measureIndex, { passive: true });
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(measureIndex).observe(index);
  else window.addEventListener('resize', measureIndex, { passive: true });
  root.addEventListener("toggle", schedule, true);
  document.fonts?.ready.then(measureIndex);
  // Deliberately no IntersectionObserver dependency: native scrolling and the
  // same lightweight read-line check also work in older/limited browsers.
  measureIndex();
  update();
  index.dataset.experienceReady = "true";
}
