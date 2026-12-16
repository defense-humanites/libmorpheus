// SPDX-License-Identifier: AGPL-3.0-or-later

import { fileURLToPath } from "node:url";
import { defineConfig, type DefaultTheme, type HeadConfig } from "vitepress";
import { CODE_THEMES } from "./code-theme.ts";
import { VARIANTS } from "./languages.ts";
import { readPage, writeLlms } from "./llms.ts";
import { GROUPS, PROJECT, REPOSITORY } from "./sidebar.ts";
import { snippets } from "./snippets.ts";
import { VERSIONS } from "../scripts/versions.mjs";

/** The site's own domain, which it holds alone, from its root. */
const SITE = "https://libmorpheus.humanites.fr";
const DESCRIPTION =
  "A modernization of the Morpheus morphological analyzer for Ancient Greek and Latin, as a thread-safe library for C, Python, Node.js, and WebAssembly.";
const SRC = fileURLToPath(new URL("../content/", import.meta.url));
/** A preview served below a path, such as a pull request's, sets its base. */
const BASE = process.env.DOCS_BASE ?? "/";

/**
 * Sets the language of the snippets before the page is drawn, so that it never
 * shows another one first: `?code=c` in the address, for a link to a snippet
 * in one language, or the reader's last choice. `theme/language.ts` goes on
 * from there.
 */
const PICK_LANGUAGE = `(() => {
  const known = ${JSON.stringify(VARIANTS)};
  let picked = new URLSearchParams(location.search).get("code");
  try {
    if (known.includes(picked)) localStorage.setItem("morpheus-code", picked);
    else picked = localStorage.getItem("morpheus-code");
  } catch {}
  document.documentElement.dataset.code = known.includes(picked) ? picked : "python";
})();`;

async function sidebar(): Promise<DefaultTheme.SidebarItem[]> {
  const groups = await Promise.all(GROUPS.map(async ({ label, collapsed, pages }) => ({
    text: label,
    collapsed: collapsed ?? false,
    items: await Promise.all(pages.map(async (path) => ({
      text: (await readPage(SRC, path)).title,
      link: `/${path}`,
    }))),
  })));
  return [...groups, {
    text: "Project",
    collapsed: true,
    items: PROJECT.map(([text, path]) => ({
      text,
      link: `${REPOSITORY}/blob/main/${path}`,
      target: "_blank",
      rel: "noopener",
    })),
  }];
}

export default async () =>
  defineConfig({
    title: "libmorpheus",
    description: DESCRIPTION,
    lang: "en",
    base: BASE,
    srcDir: "content",
    cleanUrls: true,
    // The site follows the system's appearance, as greek-conversion's does.
    appearance: "force-auto",
    lastUpdated: false,
    sitemap: { hostname: SITE },
    head: [
      ["link", { rel: "icon", href: `${BASE}favicon.svg`, type: "image/svg+xml" }],
      ["script", {}, PICK_LANGUAGE],
      ["meta", { property: "og:site_name", content: "libmorpheus" }],
      ["meta", { property: "og:type", content: "website" }],
      ["meta", { property: "og:image", content: `${SITE}/social.png` }],
      ["meta", { property: "og:image:width", content: "1280" }],
      ["meta", { property: "og:image:height", content: "640" }],
      ["meta", {
        property: "og:image:alt",
        content:
          "libmorpheus: a modernization of the Morpheus morphological analyzer for Ancient Greek and Latin. C, Python, Node.js, WebAssembly.",
      }],
      ["meta", { name: "twitter:card", content: "summary_large_image" }],
    ],
    markdown: {
      theme: CODE_THEMES as never,
      config(md) {
        snippets(md);
        // A frame scrolls a table wider than the page, so that the table
        // itself can be a table, and take the whole width.
        md.renderer.rules.table_open = () => '<div class="table" tabindex="0"><table>\n';
        md.renderer.rules.table_close = () => "</table></div>\n";
      },
    },
    vite: {
      publicDir: "public",
      server: { fs: { allow: ["../.."] } },
    },
    transformHead({ pageData }): HeadConfig[] {
      const path = pageData.relativePath.replace(/(^|\/)index\.md$/, "$1").replace(/\.md$/, "");
      return [
        ["link", { rel: "canonical", href: `${SITE}/${path}` }],
        ["meta", { property: "og:url", content: `${SITE}/${path}` }],
        ["meta", { property: "og:title", content: pageData.title }],
        ["meta", { property: "og:description", content: pageData.description || DESCRIPTION }],
      ];
    },
    async buildEnd({ outDir }) {
      await writeLlms(SRC, outDir, SITE, DESCRIPTION);
    },
    themeConfig: {
      logo: { light: "/logo-light.svg", dark: "/logo-dark.svg", alt: "libmorpheus" },
      siteTitle: false,
      nav: [
        { text: "Guide", link: "/guide/getting-started", activeMatch: "^/guide/" },
        { text: "C library", link: "/c/install-and-link", activeMatch: "^/c/" },
        { text: "WebAssembly", link: "/wasm/module-and-data", activeMatch: "^/wasm/" },
        { text: "Reference", link: "/reference/functions", activeMatch: "^/reference/" },
        {
          text: VERSIONS.native,
          items: [
            { text: "Versions and compatibility", link: "/reference/versions" },
            { text: "Changelog", link: `${REPOSITORY}/blob/main/CHANGELOG.md` },
            { text: "Releases", link: `${REPOSITORY}/releases` },
          ],
        },
      ],
      sidebar: await sidebar(),
      outline: { level: [2, 3], label: "On this page" },
      editLink: {
        pattern: `${REPOSITORY}/edit/main/web/docs/content/:path`,
        text: "Edit this page",
      },
      socialLinks: [
        { icon: "github", link: REPOSITORY, ariaLabel: "Source on GitHub" },
        { icon: "pypi", link: "https://pypi.org/project/libmorpheus/", ariaLabel: "PyPI" },
        { icon: "npm", link: "https://www.npmjs.com/org/libmorpheus", ariaLabel: "npm" },
      ],
      search: {
        provider: "local",
        options: {
          miniSearch: {
            // λογος finds λόγος: the marks of Greek and Latin are left out of
            // the index and of the query alike.
            options: {
              processTerm: (term: string) =>
                term.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase(),
            },
          },
        },
      },
    },
  });
