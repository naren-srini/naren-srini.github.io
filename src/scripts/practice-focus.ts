import { work } from "../data/work";
const controls = document.querySelectorAll<HTMLButtonElement>("[data-focus]");
const title = document.querySelector("#focus-title");
const description = document.querySelector("#focus-description");
const link = document.querySelector<HTMLAnchorElement>("#focus-link");
const nodes = document.querySelectorAll(".practice-map .node");
const labels = document.querySelectorAll(".practice-map text");
if (title && description && link) {
  document.documentElement.classList.add("focus-ready");
  controls.forEach(button => button.addEventListener("click", () => {
    const index = Number(button.dataset.focus);
    const item = work[index];
    if (!item) return;
    title.textContent = item.title;
    description.textContent = item.description;
    link.href = `/work/${item.slug}/`;
    controls.forEach((control, i) => control.setAttribute("aria-pressed", String(i === index)));
    nodes.forEach((node, i) => node.classList.toggle("active", i === index));
    labels.forEach((label, i) => label.classList.toggle("inverse", i === index));
  }));
}
