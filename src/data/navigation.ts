import { work } from "./work";
import { products } from "./product-practice";

export interface NavigationLink {
  label: string;
  href: string;
}

/** Shared order for the masthead, phone menu and primary footer index. */
export const primaryNavigation: readonly NavigationLink[] = [
  { label: "Home", href: "/" },
  { label: "Work", href: "/work/" },
  { label: "Research", href: "/research/" },
  { label: "Experience", href: "/experience/" },
  { label: "About", href: "/about/" },
  { label: "Connect", href: "/connect/" },
];

const workNavigation: readonly NavigationLink[] = [
  { label: "Selected work", href: "/work/" },
  { label: "Project archive", href: "/projects/" },
];
const aboutNavigation: readonly NavigationLink[] = [
  { label: "About", href: "/about/" },
  { label: "Community", href: "/community/" },
  { label: "Learning & credentials", href: "/credentials/" },
];

interface Route {
  label: string;
  parent?: string;
  /** A readable legacy alias belongs to the canonical destination's hierarchy. */
  alias?: string;
}

/** Page titles and parents live here, not in per-page pathname conditionals. */
const routes: Record<string, Route> = {
  ...Object.fromEntries(
    primaryNavigation.map(link => [link.href, { label: link.label }])
  ),
  "/projects/": { label: "Project archive", parent: "/work/" },
  "/community/": { label: "Community", parent: "/about/" },
  "/credentials/": { label: "Learning & credentials", parent: "/about/" },
  "/story/": { label: "About", alias: "/about/" },
  "/contact/": { label: "Connect", alias: "/connect/" },
  "/search/": { label: "Search" },
  "/404/": { label: "Page not found" },
  "/research/safety-signals/": {
    label: "From safety signals to product decisions",
    parent: "/research/",
  },
  ...Object.fromEntries(
    work.map(item => [
      `/work/${item.slug}/`,
      { label: item.title, parent: "/work/" },
    ])
  ),
  ...Object.fromEntries(
    products.map(product => [
      `/work/products/${product.anchor}/`,
      { label: product.name, parent: "/work/" },
    ])
  ),
};

export function getNavigation(
  pathname: string,
  fallbackTitle = "Page not found"
) {
  const path = pathname === "/" ? "/" : `${pathname.replace(/\/$/, "")}/`;
  const canonicalPath = routes[path]?.alias ?? path;
  const route = routes[canonicalPath] ?? {
    label: fallbackTitle.split(" — ")[0],
  };
  const activeHref = primaryNavigation.find(
    link => link.href === (route.parent ?? canonicalPath)
  )?.href;
  const breadcrumbs: NavigationLink[] =
    path === "/" ? [] : [primaryNavigation[0]];
  if (route.parent) {
    breadcrumbs.push({ label: routes[route.parent].label, href: route.parent });
  }
  if (path !== "/")
    breadcrumbs.push({ label: route.label, href: canonicalPath });
  const section =
    activeHref === "/work/"
      ? "Work"
      : activeHref === "/about/"
        ? "About"
        : undefined;
  return {
    path,
    canonicalPath,
    activeHref,
    breadcrumbs,
    section,
    sectionLinks:
      section === "Work"
        ? workNavigation
        : section === "About"
          ? aboutNavigation
          : [],
  };
}
