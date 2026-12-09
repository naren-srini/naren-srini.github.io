import type Lenis from "lenis";
import type { LenisOptions } from "lenis";

type LenisConstructor = (typeof import("lenis"))["default"];

// One module/listener set per document; vendor code is requested only if eligible.
let media: MediaQueryList | undefined;
let instance: Lenis | undefined;
let vendor: Promise<LenisConstructor | undefined> | undefined;
let frame: number | undefined;
let generation = 0;
let holds = 0;
let pageHidden = false;
let failed = false;
let supported = false;
let initialized = false;
let pageSwapping = false;

const nativeIslands = [
  ".experience-index",
  "[data-experience-scroller]",
  "[data-delivery-guide]",
  ".product-dialog-body",
  "#site-navigation",
  "input",
  "textarea",
  "select",
  '[contenteditable]:not([contenteditable="false"])',
  ".prose pre",
  ".prose .katex-display",
  ".table-wrapper",
  ".overflow-x-auto",
].join(",");

const nativeKeys = new Set([
  "ArrowUp",
  "ArrowDown",
  "ArrowLeft",
  "ArrowRight",
  "PageUp",
  "PageDown",
  "Home",
  "End",
  " ",
  "Spacebar",
  "Tab",
]);

function eligible() {
  try {
    return (
      supported &&
      !failed &&
      media?.matches === true &&
      document.visibilityState === "visible" &&
      !pageHidden &&
      !pageSwapping &&
      holds === 0 &&
      // Conservatively leave even nonmodal open dialogs entirely native.
      !document.querySelector("dialog[open]")
    );
  } catch {
    return false;
  }
}

function destroyMotion() {
  const current = instance;
  instance = undefined;
  if (!current) return;
  // Public reset synchronizes to actual scroll without writing a scroll position.
  try {
    current.reset();
  } catch {
    failed = true;
  }
  try {
    current.destroy();
  } catch {
    // Do not create another instance after an incomplete vendor cleanup.
    failed = true;
  }
}

function resetActiveMotion() {
  try {
    if (instance?.isScrolling === "smooth") instance.reset();
  } catch {
    failed = true;
    destroyMotion();
  }
}

function resetDivergedMotion() {
  try {
    const current = instance;
    // Instant Lenis writes can round; only external movement interrupts inertia.
    if (
      current?.isScrolling === "smooth" &&
      Math.abs(current.actualScroll - current.animatedScroll) > 1
    )
      current.reset();
  } catch {
    failed = true;
    destroyMotion();
  }
}

function suspendMotion() {
  generation += 1;
  if (frame !== undefined) {
    try {
      window.cancelAnimationFrame(frame);
    } catch {
      failed = true;
    }
    frame = undefined;
  }
  destroyMotion();
}

const options: LenisOptions = {
  duration: 1,
  autoRaf: true,
  smoothWheel: true,
  syncTouch: false,
  anchors: false,
  autoToggle: false,
  allowNestedScroll: true,
  stopInertiaOnNavigate: false,
  respectReducedMotion: true,
  prevent(node) {
    // Lenis walks ancestors; match only known roots, not an overflow heuristic.
    if (!(node instanceof Element) || !node.matches(nativeIslands))
      return false;
    resetActiveMotion();
    return true;
  },
  virtualScroll({ event }) {
    if (!eligible()) {
      suspendMotion();
      return false;
    }
    const accept =
      event instanceof WheelEvent &&
      event.cancelable &&
      !event.defaultPrevented &&
      !event.ctrlKey &&
      !event.metaKey &&
      !event.altKey &&
      !event.shiftKey &&
      event.deltaY !== 0 &&
      Math.abs(event.deltaY) > Math.abs(event.deltaX);
    // Returning false alone bypasses Lenis's own touch/inertia cancellation.
    if (!accept) resetActiveMotion();
    return accept;
  },
};

function loadVendor() {
  vendor ??= import("lenis")
    .then(module => module.default)
    .catch(() => undefined);
  return vendor;
}

async function reconcile(token: number) {
  if (token !== generation || instance || !eligible()) return;
  const Constructor = await loadVendor();
  // Holds, lifecycle and media can all change while the chunk is in flight.
  if (!Constructor || token !== generation || instance || !eligible()) return;
  try {
    // The constructor starts at actualScroll; never restore a saved Lenis target.
    instance = new Constructor(options);
  } catch {
    // A throwing partial constructor is not safely retryable in this document.
    failed = true;
  }
}

function scheduleMotion() {
  if (frame !== undefined || instance || !eligible()) return;
  const token = generation;
  try {
    frame = window.requestAnimationFrame(() => {
      frame = undefined;
      // Keep vendor/import failures isolated from other page enhancements.
      void reconcile(token).catch(() => {
        failed = true;
        suspendMotion();
      });
    });
  } catch {
    failed = true;
  }
}

function refreshMotion() {
  // Invalidations are synchronous; eligible resumes coalesce into one frame.
  suspendMotion();
  scheduleMotion();
}

/** Suspend before a modal snapshots/fixes the body; release after restoration. */
export function acquireScrollMotionHold(): () => void {
  holds += 1;
  suspendMotion();
  let released = false;
  return () => {
    if (released) return;
    released = true;
    holds -= 1;
    scheduleMotion();
  };
}

export function initializeScrollMotion() {
  if (
    initialized ||
    typeof window === "undefined" ||
    typeof document === "undefined"
  )
    return;
  initialized = true;
  try {
    if (
      typeof window.matchMedia !== "function" ||
      typeof window.ResizeObserver !== "function" ||
      typeof window.requestAnimationFrame !== "function" ||
      typeof window.cancelAnimationFrame !== "function" ||
      typeof window.WheelEvent !== "function"
    )
      return;
    media = window.matchMedia(
      "screen and (min-width: 761px) and (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)"
    );
    if (
      typeof media.matches !== "boolean" ||
      typeof media.addEventListener !== "function"
    )
      return;

    media.addEventListener("change", refreshMotion);
    document.addEventListener("visibilitychange", refreshMotion);
    window.addEventListener("pagehide", () => {
      pageHidden = true;
      suspendMotion();
    });
    window.addEventListener("pageshow", () => {
      pageHidden = false;
      refreshMotion();
    });
    // Native MPA navigation still uses pagehide/pageshow. These guards also
    // release outgoing DOM if an Astro ClientRouter is introduced later.
    document.addEventListener("astro:before-swap", () => {
      pageSwapping = true;
      suspendMotion();
    });
    document.addEventListener("astro:page-load", () => {
      pageSwapping = false;
      scheduleMotion();
    });
    // Reset only, before native defaults; every button/modifier/link stays native.
    document.addEventListener("pointerdown", resetActiveMotion, true);
    window.addEventListener("scroll", resetDivergedMotion, {
      capture: true,
      passive: true,
    });
    document.addEventListener(
      "keydown",
      event => {
        if (nativeKeys.has(event.key)) resetActiveMotion();
      },
      true
    );
    document.addEventListener("focusin", resetActiveMotion, true);
    document.addEventListener(
      "click",
      event => {
        if (
          event
            .composedPath()
            .some(node => node instanceof Element && node.matches("a[href]"))
        )
          resetActiveMotion();
      },
      true
    );
    window.addEventListener("popstate", resetActiveMotion);
    window.addEventListener("hashchange", resetActiveMotion);
    supported = true;
    scheduleMotion();
  } catch {
    failed = true;
    suspendMotion();
  }
}
