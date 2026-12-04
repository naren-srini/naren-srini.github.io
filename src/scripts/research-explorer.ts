import { DEFAULT_INPUT, evaluatePolicy } from "../lib/research-policy.mjs";

function initializeResearchExplorers() {
  document
    .querySelectorAll<HTMLElement>("[data-research-explorer]")
    .forEach(root => {
      if (root.dataset.initialized === "true") return;

      const form = root.querySelector<HTMLFormElement>("[data-lab-controls]");
      const scenario = root.querySelector<HTMLSelectElement>(
        "[data-lab-scenario]"
      );
      const context =
        root.querySelector<HTMLSelectElement>("[data-lab-context]");
      const history = root.querySelector<HTMLInputElement>(
        "[data-lab-history-input]"
      );
      const historyLabel =
        root.querySelector<HTMLElement>("[data-lab-history]");
      const action = root.querySelector<HTMLElement>("[data-lab-action]");
      const signal = root.querySelector<HTMLElement>("[data-lab-signal]");
      const reason = root.querySelector<HTMLElement>("[data-lab-reason]");
      const staticNote = root.querySelector<HTMLElement>("[data-lab-static]");
      if (
        !form ||
        !scenario ||
        !context ||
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

      const render = () => {
        const result = evaluatePolicy({
          scenario: scenario.value,
          context: context.value,
          history: history.value,
        });
        // Text-only rendering: no input reaches HTML, storage or a network API.
        reason.textContent = result.reason;
        signal.textContent = result.signal;
        action.dataset.decision = decisionStyles[result.action];
        if (result.valid && result.input) {
          history.value = String(result.input.history);
          historyLabel.textContent = String(result.input.history);
        } else {
          historyLabel.textContent = "—";
        }
        action.textContent = result.action;
      };

      const reset = () => {
        scenario.value = DEFAULT_INPUT.scenario;
        context.value = DEFAULT_INPUT.context;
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
