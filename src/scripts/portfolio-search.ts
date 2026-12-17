import { work } from "../data/work";
import profile from "../data/profile.json";
import archive from "../data/portfolio-archive.json";
import experience from "../data/experience.json";
import { products, lifecycle } from "../data/product-practice";
const extraPages = [
  {
    title: "Work",
    url: "/work/",
    text: JSON.stringify(products),
  },
  {
    title: "From safety signals to product decisions.",
    url: "/research/safety-signals/",
    text: JSON.stringify(archive.publications[0]),
  },
  {
    title: "Research & publications",
    url: "/research/",
    text: JSON.stringify(archive.publications),
  },
  {
    title: "Project archive",
    url: "/projects/",
    text: JSON.stringify(archive.projects),
  },
  {
    title: "Community & recommendations",
    url: "/community/",
    text: JSON.stringify([archive.volunteering, archive.recommendations]),
  },
  {
    title: "Experience",
    url: "/experience/",
    text: JSON.stringify(experience),
  },
  {
    title: "About me",
    url: "/about/",
    text: JSON.stringify([
      lifecycle,
      profile.about,
      profile.focus,
      profile.background,
      profile.education,
      profile.topSkills,
      profile.languages,
      profile.causes,
    ]),
  },
  {
    title: "Learning & credentials",
    url: "/credentials/",
    text: JSON.stringify([
      profile.certifications,
      profile.courses,
      profile.awards,
    ]),
  },
];
interface Hit {
  url: string;
  title: string;
}
interface SearchIndex {
  search: (query: string) => Promise<{
    results: Array<{
      data: () => Promise<{ url: string; meta: { title?: string } }>;
    }>;
  }>;
}
const form = document.querySelector<HTMLFormElement>("#work-search");
const input = document.querySelector<HTMLInputElement>("#search-query");
const results = document.querySelector<HTMLUListElement>("#search-results");
const status = document.querySelector("#search-status");
let request = 0;
let indexPromise: Promise<SearchIndex> | undefined;
function fallback(query: string): Hit[] {
  const term = query.toLowerCase();
  return [
    ...products
      .filter(product => JSON.stringify(product).toLowerCase().includes(term))
      .map(product => ({
        title: product.name,
        url: `/work/products/${product.anchor}/`,
      })),
    ...work
      .filter(item =>
        `${item.title} ${item.subtitle} ${item.description}`
          .toLowerCase()
          .includes(term)
      )
      .map(item => ({ title: item.title, url: `/work/${item.slug}/` })),
    ...extraPages
      .filter(item => `${item.title} ${item.text}`.toLowerCase().includes(term))
      .map(({ title, url }) => ({ title, url })),
  ];
}
async function find(
  query: string
): Promise<{ hits: Hit[]; fullText: boolean }> {
  if (import.meta.env.DEV) return { hits: fallback(query), fullText: false };
  try {
    const moduleURL = "/pagefind/pagefind.js";
    indexPromise ??= import(/* @vite-ignore */ moduleURL);
    const index = await indexPromise;
    const response = await index.search(query);
    const data = await Promise.all(
      response.results.slice(0, 10).map(result => result.data())
    );
    return {
      hits: data.map(item => ({
        title: item.meta.title ?? "Public work",
        url: item.url,
      })),
      fullText: true,
    };
  } catch {
    indexPromise = undefined;
    return { hits: fallback(query), fullText: false };
  }
}
form?.addEventListener("submit", async event => {
  event.preventDefault();
  if (!input || !results || !status) return;
  const id = ++request;
  const query = input.value.trim();
  results.replaceChildren();
  if (!query) {
    status.textContent = "Enter a topic, skill or project to begin.";
    return;
  }
  status.textContent = "Searching…";
  const { hits, fullText } = await find(query);
  if (id !== request) return;
  for (const hit of hits) {
    const url = new URL(hit.url, window.location.origin);
    if (url.origin !== window.location.origin) continue;
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = url.pathname + url.search + url.hash;
    a.textContent = hit.title;
    li.append(a);
    results.append(li);
  }
  const count = results.children.length;
  if (count) {
    status.textContent = `${count} ${count === 1 ? "result" : "results"}.${fullText ? "" : " Full-text search is unavailable; showing summary matches."}`;
  } else {
    const recovery = document.createElement("a");
    recovery.href = "/work/";
    recovery.textContent = "browse selected work";
    const message = fullText
      ? "No matches. Try another term or "
      : "No summary matches. Full-text search is unavailable; try another term or ";
    status.replaceChildren(message, recovery, ".");
  }
});
