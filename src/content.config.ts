import { defineCollection } from "astro:content";
import { file, glob } from "astro/loaders";
import { z } from "astro/zod";

const text = z.string().trim().min(1);

const projects = defineCollection({
  // The file loader uses each entry's `slug` as its id, so historical slugs (including
  // "Saksha" and "8_leg_dummy") keep their /projects/<id>.html URLs.
  loader: file("src/data/projects.json"),
  schema: ({ image }) =>
    z.strictObject({
      slug: z.string().regex(/^[\w-]+$/),
      storyChapter: z.enum(["origins", "control"]),
      seoTitle: text.optional(),
      summary: text,
      title: text,
      intro: text,
      context: text,
      /** Path relative to src/data/projects.json, e.g. "../assets/work/recharge.jpeg". A missing file fails the build. */
      image: image(),
      imageAlt: text,
      sections: z.array(z.strictObject({ heading: text, paragraphs: z.array(text).min(1) })).min(1),
      /** External URLs, or root-absolute site paths such as "/about.html#origins". */
      links: z.array(z.strictObject({ url: z.string().regex(/^(https?:\/\/|\/)\S/), label: text })),
      /** YouTube video ids. */
      videos: z.array(z.string().regex(/^[\w-]{11}$/)),
    }),
});

const writing = defineCollection({
  loader: glob({ pattern: "*.md", base: "./src/content/writing" }),
  schema: z.strictObject({
    title: text,
    seoTitle: text,
    description: text,
    summary: text,
    group: z.enum(["container-fundamentals", "shipping-and-fleets", "containers-and-linux", "role-and-career"]),
    author: z.literal("Ragesh Ramachandran"),
    order: z.number().int().positive(),
    mediumSources: z.array(z.url()).default([]),
    faq: z.array(z.strictObject({ question: text, answer: text })).default([]),
  }),
});

export const collections = { projects, writing };
