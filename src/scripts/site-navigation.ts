/** A disclosure, not a router: native links retain native browser behavior. */
const header = document.querySelector<HTMLElement>(".site-header");
const toggle = header?.querySelector<HTMLButtonElement>(".menu-toggle");
const disclosure = header?.querySelector<HTMLElement>("#site-navigation");

if (header && toggle && disclosure) {
  const phone = window.matchMedia("(max-width: 760px)");
  const setOpen = (open: boolean, returnFocus = false) => {
    toggle.setAttribute("aria-expanded", String(open));
    header.dataset.menuOpen = String(open);
    if (returnFocus) toggle.focus();
  };
  const synchronizeViewport = () => {
    const focusInside = disclosure.contains(document.activeElement);
    const focusOnToggle = document.activeElement === toggle;
    setOpen(!phone.matches, phone.matches && focusInside);
    if (!phone.matches && focusOnToggle) {
      disclosure.querySelector<HTMLAnchorElement>("a")?.focus();
    }
  };
  toggle.addEventListener("click", () => {
    setOpen(toggle.getAttribute("aria-expanded") !== "true");
  });
  document.addEventListener("keydown", event => {
    if (
      !event.defaultPrevented &&
      event.key === "Escape" &&
      phone.matches &&
      header.dataset.menuOpen === "true" &&
      // A top-layer modal owns Escape; do not cancel its native dismissal.
      !document.querySelector("dialog:modal")
    ) {
      event.preventDefault();
      setOpen(false, true);
    }
  });
  disclosure.addEventListener("click", event => {
    if (
      phone.matches &&
      event.target instanceof Element &&
      event.target.closest("a[href]")
    ) {
      setOpen(false);
    }
  });
  phone.addEventListener("change", synchronizeViewport);
  // BFCache restores the old document and listeners; reset an open phone menu.
  window.addEventListener("pageshow", synchronizeViewport);
  synchronizeViewport();
  toggle.hidden = false;
  header.dataset.navigationReady = "true";
}
