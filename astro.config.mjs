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

export default defineConfig({
  site: SITE,
  // Emit about.html, projects/astra.html, … so every published URL stays unchanged.
  build: { format: "file" },
  trailingSlash: "never",
  integrations: [
    sitemap({
      namespaces: { news: false, xhtml: false, image: false, video: false },
      serialize(item) {
        const url = new URL(item.url);
        if (url.pathname !== "/" && !url.pathname.endsWith(".html")) {
          url.pathname = `${url.pathname}.html`;
          item.url = url.href;
        }
        return item;
      },
    }),
    legacySitemapAlias(),
    linkPolicy(),
  ],
});
