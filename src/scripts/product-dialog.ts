import { acquireScrollMotionHold } from "./scroll-motion";

let activeProductCleanup: (() => void) | undefined;
window.addEventListener("pagehide", () => activeProductCleanup?.());
document.addEventListener("astro:before-swap", () => activeProductCleanup?.());

function lockProductScroll() {
  const releaseMotion = acquireScrollMotionHold();
  const body = document.body;
  const html = document.documentElement;
  const x = window.scrollX;
  const y = window.scrollY;
  const gap = window.innerWidth - html.clientWidth;
  const properties = ["position", "top", "left", "width", "padding-right"];
  const saved = properties.map(property => [
    property,
    body.style.getPropertyValue(property),
    body.style.getPropertyPriority(property),
  ]);
  const overflow = html.style.getPropertyValue("overflow");
  const overflowPriority = html.style.getPropertyPriority("overflow");
  const behavior = html.style.getPropertyValue("scroll-behavior");
  const behaviorPriority = html.style.getPropertyPriority("scroll-behavior");
  const padding = parseFloat(getComputedStyle(body).paddingRight) || 0;
  html.style.setProperty("scroll-behavior", "auto");
  html.style.setProperty("overflow", "hidden");
  body.style.position = "fixed";
  body.style.top = `-${y}px`;
  body.style.left = `-${x}px`;
  body.style.width = "100%";
  body.style.paddingRight = `${padding + gap}px`;
  let released = false;
  return () => {
    if (released) return;
    released = true;
    saved.forEach(([property, value, priority]) =>
      body.style.setProperty(property, value, priority)
    );
    html.style.setProperty("overflow", overflow, overflowPriority);
    window.scrollTo({ left: x, top: y, behavior: "instant" });
    html.style.setProperty("scroll-behavior", behavior, behaviorPriority);
    releaseMotion();
  };
}

function initializeProductDialogs() {
  if (
    typeof HTMLDialogElement === "undefined" ||
    !HTMLDialogElement.prototype.showModal
  )
    return;

  document
    .querySelectorAll<HTMLElement>("[data-product-previews]")
    .forEach(root => {
      if (root.dataset.dialogsReady) return;
      root.dataset.dialogsReady = "true";

      root
        .querySelectorAll<HTMLElement>("[data-product-open]")
        .forEach(trigger => {
          const dialog = document.getElementById(
            trigger.dataset.productOpen ?? ""
          );
          if (!(dialog instanceof HTMLDialogElement) || !root.contains(dialog))
            return;

          let releaseScroll: (() => void) | undefined;
          let leaving = false;
          const finishNavigation = () => {
            leaving = true;
            if (dialog.open) dialog.close();
            releaseScroll?.();
            releaseScroll = undefined;
            if (activeProductCleanup === finishNavigation)
              activeProductCleanup = undefined;
          };
          let backdropPointer = false;
          const outside = (event: MouseEvent) => {
            const bounds = dialog.getBoundingClientRect();
            return (
              event.clientX < bounds.left ||
              event.clientX > bounds.right ||
              event.clientY < bounds.top ||
              event.clientY > bounds.bottom
            );
          };
          trigger.setAttribute("aria-haspopup", "dialog");
          trigger.setAttribute("aria-controls", dialog.id);
          trigger.addEventListener("click", event => {
            if (
              event.defaultPrevented ||
              event.button !== 0 ||
              event.metaKey ||
              event.ctrlKey ||
              event.shiftKey ||
              event.altKey ||
              trigger.hasAttribute("download") ||
              (trigger.getAttribute("target") && trigger.getAttribute("target") !== "_self")
            )
              return;
            if (dialog.open) return;
            leaving = false;
            releaseScroll = lockProductScroll();
            activeProductCleanup = finishNavigation;
            try {
              dialog.showModal();
              dialog.querySelector(".product-dialog-body")?.scrollTo(0, 0);
              event.preventDefault();
            } catch {
              releaseScroll();
              releaseScroll = undefined;
              // Recover through the sole primary link if a native button cannot
              // open the modal. Existing anchor triggers keep their own default.
              if (trigger instanceof HTMLButtonElement) {
                const primary = trigger
                  .closest("[data-product-preview]")
                  ?.querySelector<HTMLAnchorElement>("h3 a[href]");
                if (primary) primary.click();
                else trigger.hidden = true;
              }
            }
          });
          dialog
            .querySelectorAll<HTMLButtonElement>("[data-product-close]")
            .forEach(button => {
              button.addEventListener("click", () => dialog.close());
            });
          dialog.addEventListener("close", () => {
            releaseScroll?.();
            releaseScroll = undefined;
            if (activeProductCleanup === finishNavigation)
              activeProductCleanup = undefined;
            if (!leaving) trigger.focus({ preventScroll: true });
          });
          dialog
            .querySelectorAll<HTMLAnchorElement>("a[href]")
            .forEach(link => {
              link.addEventListener("click", event => {
                if (
                  event.defaultPrevented ||
                  event.button !== 0 ||
                  event.metaKey ||
                  event.ctrlKey ||
                  event.shiftKey ||
                  event.altKey ||
                  link.hasAttribute("download") ||
                  (link.target && link.target !== "_self")
                )
                  return;
                finishNavigation();
              });
            });
          dialog.addEventListener("pointerdown", event => {
            backdropPointer = event.target === dialog && outside(event);
          });
          dialog.addEventListener("click", event => {
            if (backdropPointer && event.target === dialog && outside(event))
              dialog.close();
            backdropPointer = false;
          });
          // Native modality makes the background inert. Cycle only the edges so
          // Tab does not leave the document for browser chrome in Chromium.
          dialog.addEventListener("keydown", event => {
            if (event.key !== "Tab") return;
            const stops = Array.from(
              dialog.querySelectorAll<HTMLElement>(
                'a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])'
              )
            ).filter(element => element.getClientRects().length > 0);
            const first = stops[0];
            const last = stops[stops.length - 1];
            if (event.shiftKey && document.activeElement === first) {
              event.preventDefault();
              last?.focus();
            } else if (!event.shiftKey && document.activeElement === last) {
              event.preventDefault();
              first?.focus();
            }
          });
          // Expose an optional control only after its real modal is fully wired.
          trigger.hidden = false;
        });
    });
}

initializeProductDialogs();
document.addEventListener("astro:page-load", initializeProductDialogs);
