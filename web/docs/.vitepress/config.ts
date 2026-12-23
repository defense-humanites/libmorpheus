// SPDX-License-Identifier: AGPL-3.0-or-later

import { writeFile } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, type DefaultTheme, type HeadConfig } from "vitepress";
import { CODE_THEMES } from "./code-theme.ts";
import { VARIANTS } from "./languages.ts";
import { readPage, writeLlms } from "./llms.ts";
import { GROUPS, LANGUAGES_LABEL, PROJECT, REPOSITORY } from "./sidebar.ts";
import { snippets, withoutC } from "./snippets.ts";
import { VERSIONS } from "../scripts/versions.mjs";

/** The site's own domain, which it holds alone, from its root. */
const SITE = "https://libmorpheus.humanites.fr";
const DESCRIPTION =
  "A library for Python, Node.js, WebAssembly, and C that analyzes Ancient Greek and Latin word forms, generates the inflected forms of a lemma, and scans verse. It modernizes Morpheus, the morphological analyzer of the Perseus Digital Library.";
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

/**
 * Cloudflare Web Analytics: visits counted without cookies, on the published
 * site alone, whose build runs in the CI. The beacon counts each change of
 * address as a view of a page: those that stay on the page, a title of the
 * outline or a language in `?code=`, are hidden from it. `async`: the script
 * runs when it comes, and holds back none of the page's.
 */
const ANALYTICS: HeadConfig[] = process.env.CI === undefined ? [] : [
  ["script", {}, `window.navigation?.addEventListener("navigate", (event) => {
  const { sameDocument, url } = event.destination;
  if (sameDocument && new URL(url).pathname === location.pathname) event.stopImmediatePropagation();
});`],
  ["script", {
    type: "module",
    async: "",
    src: "https://static.cloudflareinsights.com/beacon.min.js",
    "data-cf-beacon": '{"token": "c219fdf36cf749968b0083a27bbf086d"}',
  }],
];

/** Without scripts: every variant, with its name, and no selector to press. */
const WITHOUT_SCRIPTS = `.language-select, .snippet .tabs { display: none !important; }
.snippet > .variant, .only { display: block !important; }
:is(.only, .variant)::before { content: attr(data-label); display: block; padding: 8px 24px 0; font-weight: 600; }
.only { margin-top: 16px; }
.only::before { padding: 0; }
.name, .in { display: inline !important; }
.in::before { content: " " attr(data-label) ": "; font-weight: 600; }
.name + .name::before { content: "/ "; }`;

/**
 * The addresses of the sections, `/guide` for one, which have no page of
 * their own: each leads to the first page of the section.
 */
async function writeSections(outDir: string): Promise<void> {
  const first = new Map<string, string>();
  for (const page of GROUPS.flatMap(({ pages }) => pages)) {
    const section = page.slice(0, page.lastIndexOf("/"));
    if (!first.has(section)) first.set(section, page);
  }
  for (const [section, page] of first) {
    await writeFile(
      join(outDir, section, "index.html"),
      `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>libmorpheus</title>
<link rel="canonical" href="${SITE}/${page}">
<meta http-equiv="refresh" content="0; url=${BASE}${page}">
<p><a href="${BASE}${page}">Go to the documentation</a></p>
</html>
`,
    );
  }
}

const entry = async (path: string): Promise<DefaultTheme.SidebarItem> => ({
  text: (await readPage(SRC, path)).title,
  link: `/${path}`,
});

async function sidebar(): Promise<DefaultTheme.SidebarItem[]> {
  const items: DefaultTheme.SidebarItem[] = [];
  const languages: DefaultTheme.SidebarItem[] = [];
  for (const { label, pages, variant } of GROUPS) {
    const entries = await Promise.all(pages.map(entry));
    if (variant === undefined) {
      items.push({ text: label, collapsed: false, items: entries });
      continue;
    }
    if (languages.length === 0) items.push({ text: LANGUAGES_LABEL, collapsed: false, items: languages });
    // A language with one page is this page; the others open on theirs.
    languages.push(...entries.length === 1 ? entries : [{ text: label, collapsed: true, items: entries }]);
  }
  return [...items, {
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

/** The titles of the pages, for the links to the previous and the next. */
async function titles(): Promise<Record<string, string>> {
  const pages = GROUPS.flatMap(({ pages }) => pages);
  return Object.fromEntries(await Promise.all(pages.map(async (path) => [path, (await readPage(SRC, path)).title])));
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
      ["noscript", {}, `<style>${WITHOUT_SCRIPTS}</style>`],
      ["meta", { property: "og:site_name", content: "libmorpheus" }],
      ["meta", { property: "og:type", content: "website" }],
      ["meta", { property: "og:image", content: `${SITE}/social.png` }],
      ["meta", { property: "og:image:width", content: "1280" }],
      ["meta", { property: "og:image:height", content: "640" }],
      ["meta", {
        property: "og:image:alt",
        content:
          "libmorpheus: morphological analysis, generation, and scansion for Ancient Greek and Latin. Python, Node.js, WebAssembly, C.",
      }],
      ["meta", { name: "twitter:card", content: "summary_large_image" }],
      ...ANALYTICS,
    ],
    markdown: {
      theme: CODE_THEMES as never,
      config(md) {
        snippets(md);
        // A frame scrolls a table wider than the page, so that the table
        // itself can be a table, and take the whole width.
        md.renderer.rules.table_open = () => '<div class="table"><table>\n';
        md.renderer.rules.table_close = () => "</table></div>\n";
      },
    },
    vite: {
      publicDir: "public",
      server: { fs: { allow: ["../.."] } },
    },
    // VitePress lays out the header beside the sidebar once its scripts run:
    // the page has it from the start, so that the header does not move.
    transformHtml(code, _id, { pageData }) {
      if (pageData.isNotFound || pageData.frontmatter.sidebar === false) return;
      return code.replace('class="VPNavBar"', 'class="VPNavBar has-sidebar"');
    },
    transformHead({ pageData, assets }): HeadConfig[] {
      if (pageData.isNotFound || pageData.relativePath === "404.md") {
        return [["meta", { name: "robots", content: "noindex" }]];
      }
      const path = pageData.relativePath.replace(/(^|\/)index\.md$/, "$1").replace(/\.md$/, "");
      const markdown: HeadConfig[] = path === "" ? [] : [
        ["link", { rel: "alternate", type: "text/markdown", href: `${SITE}/${path}.md` }],
      ];
      // The home page has no title in this face, but leads to pages that do.
      const title = assets.find((file) => /instrument-serif-latin-400-italic\.[\w-]+\.woff2$/.test(file));
      const fonts: HeadConfig[] = title === undefined ? [] : [
        ["link", { rel: path === "" ? "prefetch" : "preload", href: title, as: "font", type: "font/woff2", crossorigin: "" }],
      ];
      return [
        ...fonts,
        ...markdown,
        ["link", { rel: "canonical", href: `${SITE}/${path}` }],
        ["meta", { property: "og:url", content: `${SITE}/${path}` }],
        ["meta", { property: "og:title", content: pageData.title }],
        ["meta", { property: "og:description", content: pageData.description || DESCRIPTION }],
      ];
    },
    async buildEnd({ outDir }) {
      await writeLlms(SRC, outDir, SITE, DESCRIPTION);
      await writeSections(outDir);
      await writeFile(
        join(outDir, "robots.txt"),
        `User-agent: *\nAllow: /\n\nSitemap: ${SITE}/sitemap.xml\n`,
      );
    },
    themeConfig: {
      logo: { light: "/logo-light.svg", dark: "/logo-dark.svg", alt: "libmorpheus" },
      siteTitle: false,
      nav: [
        { text: "Guide", link: "/guide/getting-started", activeMatch: "^/guide/" },
        {
          text: "Languages",
          activeMatch: "^/(c|wasm|packages)/",
          items: [
            { text: "Python", link: "/packages/python" },
            { text: "Node.js", link: "/packages/node" },
            { text: "WebAssembly", link: "/wasm/module-and-data", activeMatch: "^/wasm/" },
            { text: "C library", link: "/c/install-and-link", activeMatch: "^/c/" },
          ],
        },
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
      // `Pager.vue` has the links to the previous and the next pages.
      docFooter: { prev: false, next: false },
      titles: await titles(),
      socialLinks: [
        { icon: "github", link: REPOSITORY, ariaLabel: "Source on GitHub" },
        { icon: "pypi", link: "https://pypi.org/project/libmorpheus/", ariaLabel: "PyPI" },
        { icon: "npm", link: "https://www.npmjs.com/org/libmorpheus", ariaLabel: "npm" },
      ],
      search: {
        provider: "local",
        options: {
          _render: (source, env, md) => {
            // The table of the values gives the constants of C beside the others.
            const inC = env.relativePath.startsWith("c/") || env.relativePath === "reference/values.md";
            const html = md.render(inC ? source : withoutC(source), env);
            if (env.frontmatter?.search === false) return "";
            // The words of readers that the page does not use, for the search
            // alone: "lemmatization" finds "Lemmatize a text".
            const { keywords } = env.frontmatter ?? {};
            return keywords ? html.replace("</h1>", `</h1><p>${keywords}</p>`) : html;
          },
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
