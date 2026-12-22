// SPDX-License-Identifier: AGPL-3.0-or-later

export const REPOSITORY = "https://github.com/defense-humanites/libmorpheus";

import type { Variant } from "./languages.ts";

/**
 * One documentation for every language: the guide, whose snippets follow the
 * language selector, then a part for what belongs to one language alone. A
 * page is listed under its own title: to rename an entry, rename the page.
 *
 * The menu shows every page. The links to the previous and the next pages
 * leave out the parts of the other languages (`route`), so that a reader of
 * Python does not go through the C library. `llms.ts` lists all the pages.
 */
export interface Group {
  readonly label: string;
  readonly pages: readonly string[];
  /** The only language that the group is for, listed with the others' groups. */
  readonly variant?: Variant;
}

export const GROUPS: readonly Group[] = [
  {
    label: "Start here",
    pages: [
      "guide/getting-started",
      "guide/greek-text",
      "guide/latin",
      "guide/how-it-works",
      "guide/stem-data",
    ],
  },
  {
    label: "Work on a text",
    pages: [
      "guide/recipes/lemmatize-a-text",
      "guide/recipes/annotate-a-text",
      "guide/recipes/search-by-lemma",
      "guide/recipes/analyze-a-corpus",
    ],
  },
  {
    label: "Read the results",
    pages: [
      "guide/reading-an-analysis",
      "guide/analysis-options",
      "guide/coverage",
      "guide/publish-your-results",
    ],
  },
  {
    label: "Generate and scan",
    pages: ["guide/generation", "guide/compound-verbs", "guide/scansion"],
  },
  { label: "Python", variant: "python", pages: ["packages/python"] },
  { label: "Node.js", variant: "node", pages: ["packages/node"] },
  {
    label: "WebAssembly",
    variant: "wasm",
    pages: ["wasm/module-and-data", "wasm/browsers", "wasm/servers", "wasm/cloudflare-workers"],
  },
  {
    label: "C library",
    variant: "c",
    pages: [
      "c/install-and-link",
      "c/memory-and-ownership",
      "c/records-and-abi",
      "c/writing-a-binding",
      "c/building",
      "c/cruncher",
      "c/api",
    ],
  },
  {
    label: "Going further",
    pages: [
      "guide/troubleshooting",
      "guide/contexts",
      "guide/errors",
      "guide/performance",
      "guide/upgrading",
    ],
  },
  {
    label: "Reference",
    pages: [
      "reference/functions",
      "reference/fields",
      "reference/values",
      "reference/morphology-flags",
      "packages/data",
      "guide/glossary",
      "reference/platforms",
      "reference/versions",
      "reference/licensing",
    ],
  },
];

/** The title, in the menu, of the parts that belong to one language. */
export const LANGUAGES_LABEL = "Your language";

/** The pages that a reader of a language goes through, in their order. */
export function route(variant: Variant): string[] {
  return GROUPS.filter((group) => group.variant === undefined || group.variant === variant)
    .flatMap(({ pages }) => pages);
}

/**
 * The language whose route a page is on, for a reader of `variant`: that
 * reader's, unless the page belongs to another language.
 */
export function routeOf(page: string, variant: Variant): Variant {
  return GROUPS.find(({ pages }) => pages.includes(page))?.variant ?? variant;
}

/** Documents of the repository, for who checks or develops the library. */
export const PROJECT: readonly (readonly [string, string])[] = [
  ["Changelog", "CHANGELOG.md"],
  ["Public C API contract", "docs/public-api.md"],
  ["Benchmarks", "docs/benchmarks.md"],
  ["Generation measurements", "docs/gener-derivations.md"],
  ["Architecture", "docs/architecture.md"],
  ["Source provenance", "docs/provenance.md"],
];
