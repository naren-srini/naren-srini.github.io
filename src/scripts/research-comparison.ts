import { evaluatePolicy } from "../lib/research-policy.mjs";

const root = document.querySelector<HTMLElement>("[data-research-feature]");
if (root) {
  const scenarios = root.querySelectorAll<HTMLInputElement>(
    "input[data-comparison-scenario]"
  );
  const signal = root.querySelector<HTMLElement>("[data-comparison-signal]");
  const controls = root.querySelector<HTMLElement>(
    "[data-comparison-controls]"
  );
  const staticNote = root.querySelector<HTMLElement>(
    "[data-comparison-static]"
  );
  const decisions = root.querySelectorAll<HTMLElement>(
    "[data-comparison-context]"
  );

  if (
    scenarios.length === 4 &&
    signal &&
    controls &&
    staticNote &&
    decisions.length === 2
  ) {
    const updateComparison = () => {
      for (const decision of decisions) {
        const result = evaluatePolicy({
          scenario: root.querySelector<HTMLInputElement>(
            "input[data-comparison-scenario]:checked"
          )?.value,
          context: decision.dataset.comparisonContext,
          history: 0,
        });
        signal.textContent = result.signal;
        decision.querySelector<HTMLElement>(
          "[data-comparison-action]"
        )!.textContent = result.action;
        decision.querySelector<HTMLElement>(
          "[data-comparison-reason]"
        )!.textContent = result.reason;
      }
    };

    controls.addEventListener("input", updateComparison);
    updateComparison();
    controls.hidden = false;
    staticNote.hidden = true;
    root.dataset.comparisonReady = "true";
  }
}
