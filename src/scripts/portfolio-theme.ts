type Preference = "system" | "light" | "dark";
const key = "naren-portfolio-theme";
const media = window.matchMedia("(prefers-color-scheme: dark)");
const select = document.querySelector<HTMLSelectElement>("#theme-choice");
function storedPreference(): Preference {
  try { const value = localStorage.getItem(key); return value === "light" || value === "dark" ? value : "system"; }
  catch { return "system"; }
}
let preference: Preference = storedPreference();
function apply(): void {
  document.documentElement.dataset.theme = preference === "system" ? (media.matches ? "dark" : "light") : preference;
  if (select) select.value = preference;
}
select?.addEventListener("change", () => {
  const value = select.value;
  preference = value === "light" || value === "dark" ? value : "system";
  try { localStorage.setItem(key, preference); } catch { /* Storage can be unavailable; the control still works. */ }
  apply();
});
media.addEventListener("change", () => { if (preference === "system") apply(); });
window.addEventListener("storage", (event) => { if (event.key === key) { preference = storedPreference(); apply(); } });
apply();
