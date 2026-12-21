<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# The documentation site

The site of libmorpheus, built with [VitePress](https://vitepress.dev/) and published on GitHub Pages by `.github/workflows/pages.yml`. One documentation covers Python, JavaScript (Node.js and WebAssembly), and C, with a language selector for its snippets; what belongs to one of them alone has pages of its own. The site needs Node.js 22.18 or later.

```sh
npm ci --prefix web/docs        # installs the site's tools
npm run dev --prefix web/docs   # serves the site, with live reload
npm run build --prefix web/docs # builds it into web/docs/.vitepress/dist/
```

| Path | What it holds |
| --- | --- |
| `content/` | The pages, in Markdown |
| `.vitepress/sidebar.ts` | The order of the pages, which the menu and `llms.txt` follow, and the route of each language, which the links to the previous and the next pages follow |
| `.vitepress/snippets.ts` | The Markdown of the language selector |
| `.vitepress/theme/` | The design system's tokens, and the theme |
| `scripts/` | The pages made from the sources, and the checks |

`docs/`, at the root of the repository, remains the place of the contracts, the release decisions, and the qualification records. The site introduces and explains; it links to `docs/` for the rest.

## Writing a page

Code blocks that follow one another, one for each language, make one snippet with tabs: ` ```python `, ` ```js [node] `, ` ```js [wasm] `, ` ```c `. ` ```js ` alone is for both JavaScript packages. A command names its reader: ` ```sh [python] `.

In the text, `:n[skipped_records / skippedRecords / morpheus_generation_result_skipped_records()]` writes a name as the reader's language has it: Python, JavaScript, C, or, with four parts, Python, Node.js, WebAssembly, C. `::: for python` … `:::` is a passage for one language alone, or for several: `::: for node wasm`. `:in[python]{ Run it.}` is a sentence for some languages inside a paragraph: prefer it to a passage of one line, which makes a paragraph of its own beside what every reader has.

Each snippet shows the reader's language, and its first one when it does not have it: write every variant where you can, and say so before the snippet where you cannot. A heading stays out of a passage for one language, since the menu of the page shows them all. `keywords`, at the head of a page, gives the search the words that readers may type and that the page does not use. The search leaves out what is for C alone, except on the pages of the C library. `?code=c` at the end of an address opens a page in a language.

## Generated pages

`scripts/generate_reference.mjs` writes `reference/values.md`, `reference/morphology-flags.md`, `reference/versions.md`, and `c/api.md` at each build, from the C headers and the sources of the bindings. Edit the sources, or the script; the meanings and the examples of the flags are in `scripts/flags.mjs`. The pages are not committed.

## Checks

```sh
cd web/docs
node scripts/setup_examples.mjs # once: acquires the packages and the data
npm run check                   # names, then examples
npm run check:examples -- latin # the examples of some pages alone
```

Every Python, JavaScript, and C example is run, and what it prints is compared with the comments that begin with an arrow (`# →`, `// →`). The examples of a page are then run one after the other, in one program, as a reader who follows the page runs them: an example that closes what the next one uses fails. In JavaScript, a name imported or declared twice fails too, so an example imports only what neither the program of Getting started nor the page has imported before it. `scripts/check_examples.mjs` says how to write one. An example that cannot run there, as one for a browser, has `no-run` after its language: try it by hand. One that needs what the one before it on the page defines has `goes-on`. The build fails on a dead link.

## Versions

The site describes the published packages. `package.json` gives their versions: those of the npm packages in `devDependencies`, and those of the native release and of the Python package in `documents`. After a release, change them there, then the file names of the archives in `guide/getting-started.md` and `c/install-and-link.md`, and the versions and the changes in `guide/upgrading.md`, and run the checks.
