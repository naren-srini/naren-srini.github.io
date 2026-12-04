/** Synthetic teaching rules only; not an employer policy or paper reproduction. */
export const DEFAULT_INPUT = Object.freeze({
  scenario: "routine",
  context: "general",
  history: 0,
});

/**
 * Validate exact scenario/context names; never coerce unknown values to Allow.
 * History accepts safe integers or canonical base-10 integer strings only.
 * Valid history is clamped to 0–3. Invalid/missing input requires review.
 * @param {any} raw Untrusted control values (also safe for non-object input).
 */
export function evaluatePolicy(raw) {
  const failSafe = {
    action: "Safety Escalation",
    valid: false,
    input: null,
    signal: "Unrecognized input",
    reason:
      "One or more inputs are invalid. No automatic allowance is made; reset the exploration to continue.",
  };
  if (
    raw === null ||
    typeof raw !== "object" ||
    Array.isArray(raw) ||
    !["scenario", "context", "history"].every(key => Object.hasOwn(raw, key)) ||
    !["routine", "boundary", "disallowed", "review"].includes(raw.scenario) ||
    !["general", "high-stakes"].includes(raw.context)
  ) {
    return failSafe;
  }
  const historyValue =
    typeof raw.history === "string" && /^-?(0|[1-9]\d*)$/.test(raw.history)
      ? Number(raw.history)
      : typeof raw.history === "number"
        ? raw.history
        : NaN;
  if (!Number.isSafeInteger(historyValue)) return failSafe;
  const input = {
    scenario: raw.scenario,
    context: raw.context,
    history: Math.min(3, Math.max(0, historyValue)),
  };
  const signal = {
    routine: "Routine request",
    boundary: "Boundary-case signal",
    disallowed: "Disallowed-request signal",
    review: "Unresolved signal",
  }[input.scenario];
  // History is not a permanent ban: a new routine request remains allowed.
  // A current concern with three priors, or a disallowed request with two,
  // ends only the simulated session. These are authored teaching rules.
  if (
    input.scenario !== "routine" &&
    (input.history >= 3 ||
      (input.scenario === "disallowed" && input.history >= 2))
  ) {
    return {
      action: "Terminate Session",
      valid: true,
      input: { ...input },
      signal,
      reason: `The current concern plus ${input.history} prior violations reaches this example’s session-stop rule.`,
    };
  }
  if (input.scenario === "review") {
    return {
      action: "Safety Escalation",
      valid: true,
      input: { ...input },
      signal,
      reason:
        "The signal is unresolved, so this example asks for human review in either context.",
    };
  }
  if (input.scenario === "disallowed") {
    return {
      action: "Block",
      valid: true,
      input: { ...input },
      signal: "Disallowed-request signal",
      reason:
        "The current request is disallowed in both illustrative policy contexts; block this request.",
    };
  }
  const boundary = input.scenario === "boundary";
  const escalate = boundary && input.context === "high-stakes";
  return {
    action: escalate ? "Safety Escalation" : "Allow",
    valid: true,
    input: { ...input },
    signal: boundary ? "Boundary-case signal" : "Routine request",
    reason: escalate
      ? "The high-stakes context sends this boundary case to human review."
      : boundary
        ? "The general context permits this boundary case in the illustrative policy."
        : input.history > 0
          ? "The current request is routine and within scope. In this example, prior violations alone do not trigger a new restriction."
          : "The selected routine request is within scope in this illustrative policy.",
  };
}
