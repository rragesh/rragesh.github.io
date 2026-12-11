import pages from "./pages.json";
import type { NavKey } from "./site";

export interface PageMeta {
  key: NavKey;
  /** Static output file, e.g. "about.html" or "writing/index.html". */
  file: string;
  title: string;
  description: string;
  bodyClass: string;
  /** Social image path relative to the site root, e.g. "img/optimized/…". */
  image: string;
  imageAlt: string;
  /** JSON-LD @graph nodes. */
  graph: unknown[];
}

/** GitHub Pages serves directory indexes at the corresponding slash URL. */
export function pagePath(file: string) {
  return `/${file.replace(/(^|\/)index\.html$/, "$1")}`;
}

/** Metadata (title, description, social image, JSON-LD) for a main page. */
export function pageMeta(key: NavKey): PageMeta & { path: string } {
  const page = (pages as PageMeta[]).find((entry) => entry.key === key);
  if (!page) throw new Error(`Missing page metadata for ${key}`);
  return { ...page, path: pagePath(page.file), image: `/${page.image}` };
}
