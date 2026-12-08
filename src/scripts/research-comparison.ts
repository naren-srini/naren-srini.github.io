import { evaluatePolicy } from "../lib/research-policy.mjs";

const root = document.querySelector<HTMLElement>("[data-research-feature]");
if (root) {
  const scenario = root.querySelector<HTMLSelectElement>(
    "[data-comparison-scenario]"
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

  if (scenario && signal && controls && staticNote && decisions.length === 2) {
    const updateComparison = () => {
      for (const decision of decisions) {
        const result = evaluatePolicy({
          scenario: scenario.value,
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

    scenario.addEventListener("input", updateComparison);
    updateComparison();
    controls.hidden = false;
    staticNote.hidden = true;
    root.dataset.comparisonReady = "true";
  }
}
