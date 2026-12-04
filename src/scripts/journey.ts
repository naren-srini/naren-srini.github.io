import { journey } from "../data/journey";
const controls = document.querySelectorAll<HTMLButtonElement>("[data-journey]");
const panel = document.querySelector<HTMLElement>("#journey-panel");
const title = document.querySelector("#journey-title");
const story = document.querySelector("#journey-story");
const proof = document.querySelector("#journey-proof");
const link = document.querySelector<HTMLAnchorElement>("#journey-evidence");
if (panel && title && story && proof && link) {
  document.documentElement.classList.add("journey-ready");
  controls.forEach(button => button.addEventListener("click", () => {
    const item = journey.find(x => x.id === button.dataset.journey);
    if (!item) return;
    title.textContent = item.title;
    story.textContent = item.story;
    proof.textContent = item.proof;
    link.href = item.url;
    const label = link.querySelector("span");
    if (label) label.textContent = item.evidence;
    controls.forEach(control => control.setAttribute("aria-pressed", String(control === button)));
    panel.dataset.chapter = item.id;
  }));
}
