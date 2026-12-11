import type { APIRoute } from "astro";
import { absolute, WRITING } from "../data/site";

// GitHub Pages serves static files; preserve existing bookmarks, including section links.
export const GET: APIRoute = () => new Response(`<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Writing has moved</title>
    <link rel="canonical" href="${absolute(WRITING)}">
    <script>location.replace(${JSON.stringify(WRITING)} + location.search + location.hash);</script>
    <meta http-equiv="refresh" content="0; url=${WRITING}">
  </head>
  <body><p><a href="${WRITING}">Continue to Writing</a></p></body>
</html>`, { headers: { "Content-Type": "text/html; charset=utf-8" } });
