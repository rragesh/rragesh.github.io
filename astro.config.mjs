// @ts-check
import { copyFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";
import linkPolicy from "./src/integrations/link-policy.mjs";

const SITE = "https://rragesh.github.io";

/** Keep /sitemap.xml synced with @astrojs/sitemap output for existing Search Console submissions. */
function legacySitemapAlias() {
  return {
    name: "legacy-sitemap-alias",
    hooks: {
      /** @param {{ dir: URL }} context */
      "astro:build:done": async ({ dir }) => {
        const outDir = fileURLToPath(dir);
        await copyFile(`${outDir}/sitemap-0.xml`, `${outDir}/sitemap.xml`);
      },
    },
  };
}

const DIRECTORY_PREFIXES = ["/writing", "/talks/"];

export default defineConfig({
  site: SITE,
  // Keep historical .html pages (about.html, projects/*.html) and emit clean slash URLs for directory index routes.
  build: { format: "preserve" },
  trailingSlash: "ignore",
  integrations: [
    sitemap({
      namespaces: { news: false, xhtml: false, image: false, video: false },
      filter: (page) => !page.endsWith("/writing.html"),
      serialize(item) {
        const url = new URL(item.url);
        if (url.pathname === "/") return item;
        if (DIRECTORY_PREFIXES.some((prefix) => url.pathname === prefix || url.pathname.startsWith(prefix))) {
          if (!url.pathname.endsWith("/")) url.pathname = `${url.pathname}/`;
        } else if (!url.pathname.endsWith(".html")) {
          url.pathname = `${url.pathname}.html`;
        }
        item.url = url.href;
        return item;
      },
    }),
    legacySitemapAlias(),
    linkPolicy(),
  ],
});
