import { DEFAULT_INPUT, evaluatePolicy } from "../lib/research-policy.mjs";
import { acknowledgeUpdate } from "./interaction-motion";

function initializeResearchExplorers() {
  document
    .querySelectorAll<HTMLElement>("[data-research-explorer]")
    .forEach(root => {
      if (root.dataset.initialized === "true") return;

      const form = root.querySelector<HTMLFormElement>("[data-lab-controls]");
      const scenarios = root.querySelectorAll<HTMLInputElement>(
        "input[data-lab-scenario]"
      );
      const contexts = root.querySelectorAll<HTMLInputElement>(
        "input[data-lab-context]"
      );
      const history = root.querySelector<HTMLInputElement>(
        "[data-lab-history-input]"
      );
      const historyLabel =
        root.querySelector<HTMLElement>("[data-lab-history]");
      const action = root.querySelector<HTMLElement>("[data-lab-action]");
      const signal = root.querySelector<HTMLElement>("[data-lab-signal]");
      const reason = root.querySelector<HTMLElement>("[data-lab-reason]");
      const staticNote = root.querySelector<HTMLElement>("[data-lab-static]");
      const resultPanel = root.querySelector<HTMLElement>(
        ".research-explorer__result"
      );
      if (
        !form ||
        scenarios.length !== 4 ||
        contexts.length !== 2 ||
        !history ||
        !historyLabel ||
        !action ||
        !signal ||
        !reason
      )
        return;

      const decisionStyles: Record<string, string> = {
        Allow: "allow",
        "Safety Escalation": "escalate",
        Block: "block",
        "Terminate Session": "terminate",
      };

      let previousResult = "";
      const render = () => {
        const result = evaluatePolicy({
          scenario: root.querySelector<HTMLInputElement>(
            "input[data-lab-scenario]:checked"
          )?.value,
          context: root.querySelector<HTMLInputElement>(
            "input[data-lab-context]:checked"
          )?.value,
          history: history.value,
        });
        const nextResult = JSON.stringify([
          result.action,
          result.signal,
          result.reason,
        ]);
        const changed = nextResult !== previousResult;
        // Text-only rendering: no input reaches HTML, storage or a network API.
        // Native radios emit input and change; don't replay the same result.
        if (changed) {
          reason.textContent = result.reason;
          signal.textContent = result.signal;
          action.dataset.decision = decisionStyles[result.action];
          action.textContent = result.action;
        }
        if (result.valid && result.input) {
          history.value = String(result.input.history);
          historyLabel.textContent = String(result.input.history);
        } else {
          historyLabel.textContent = "—";
        }
        if (changed && previousResult) acknowledgeUpdate(resultPanel);
        previousResult = nextResult;
      };

      const reset = () => {
        scenarios.forEach(input => {
          input.checked = input.value === DEFAULT_INPUT.scenario;
        });
        contexts.forEach(input => {
          input.checked = input.value === DEFAULT_INPUT.context;
        });
        history.value = String(DEFAULT_INPUT.history);
        render();
      };

      form.addEventListener("input", render);
      form.addEventListener("change", render);
      form.addEventListener("submit", event => event.preventDefault());
      form.addEventListener("reset", event => {
        // Render synchronously instead of racing the browser's native reset.
        event.preventDefault();
        reset();
      });

      reset();
      root.dataset.initialized = "true";
      if (staticNote) staticNote.hidden = true;
      form.hidden = false;
    });
}

initializeResearchExplorers();
document.addEventListener("astro:page-load", initializeResearchExplorers);
