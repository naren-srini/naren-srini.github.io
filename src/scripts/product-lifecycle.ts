import { lifecycle } from "../data/product-practice";
const root = document.querySelector<HTMLElement>("[data-lifecycle-root]");
if (root) {
  const controls = root.querySelectorAll<HTMLButtonElement>("[data-lifecycle]");
  const heading = root.querySelector("#lifecycle-heading");
  const description = root.querySelector("#lifecycle-description");
  const output = root.querySelector("#lifecycle-output");
  if (heading && description && output) {
    root.dataset.lifecycleReady = "true";
    controls.forEach(button =>
      button.addEventListener("click", () => {
        const step = lifecycle.find(
          item => item.id === button.dataset.lifecycle
        );
        if (!step) return;
        heading.textContent = step.heading;
        description.textContent = step.description;
        output.textContent = step.output;
        controls.forEach(control =>
          control.setAttribute("aria-pressed", String(control === button))
        );
      })
    );
  }
}
