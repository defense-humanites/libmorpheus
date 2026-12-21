// SPDX-License-Identifier: AGPL-3.0-or-later

export const REPOSITORY = "https://github.com/defense-humanites/libmorpheus";

/**
 * One documentation for every language: the guide, whose snippets follow the
 * language selector, then a section for what belongs to one language or one
 * package alone. The links to the previous and next pages follow this order,
 * and `llms.ts` lists the pages for AI agents in it. A page is listed under
 * its own title: to rename an entry, rename the page.
 */
export interface Group {
  readonly label: string;
  readonly collapsed?: boolean;
  readonly pages: readonly string[];
}

export const GROUPS: readonly Group[] = [
  {
    label: "Start here",
    pages: [
      "guide/getting-started",
      "guide/how-it-works",
      "guide/stem-data",
      "guide/glossary",
    ],
  },
  {
    label: "Analysis",
    pages: [
      "guide/reading-an-analysis",
      "guide/analysis-options",
      "guide/greek-text",
      "guide/latin",
      "guide/coverage",
    ],
  },
  {
    label: "Generation",
    pages: ["guide/generation", "guide/compound-verbs"],
  },
  {
    label: "Scansion",
    pages: ["guide/scansion"],
  },
  {
    label: "Recipes",
    pages: [
      "guide/recipes/lemmatize-a-text",
      "guide/recipes/annotate-a-text",
      "guide/recipes/search-by-lemma",
    ],
  },
  {
    label: "Going further",
    pages: [
      "guide/contexts",
      "guide/errors",
      "guide/performance",
      "guide/upgrading",
    ],
  },
  {
    label: "C library",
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
    label: "WebAssembly",
    pages: ["wasm/module-and-data", "wasm/servers", "wasm/browsers", "wasm/cloudflare-workers"],
  },
  {
    label: "Packages",
    pages: ["packages/python", "packages/node", "packages/data"],
  },
  {
    label: "Reference",
    pages: [
      "reference/functions",
      "reference/fields",
      "reference/values",
      "reference/morphology-flags",
      "reference/platforms",
      "reference/versions",
      "reference/licensing",
    ],
  },
];

/** Documents of the repository, for who checks or develops the library. */
export const PROJECT: readonly (readonly [string, string])[] = [
  ["Changelog", "CHANGELOG.md"],
  ["Public C API contract", "docs/public-api.md"],
  ["Benchmarks", "docs/benchmarks.md"],
  ["Generation measurements", "docs/gener-derivations.md"],
  ["Architecture", "docs/architecture.md"],
  ["Source provenance", "docs/provenance.md"],
];
