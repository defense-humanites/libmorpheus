// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * The Markdown of the language selector.
 *
 * - **Snippets.** Code blocks that follow one another, one per language,
 *   make one snippet with a tab for each language:
 *
 *       ```python
 *       ```
 *
 *       ```js [node]
 *       ```
 *
 *       ```js [wasm]
 *       ```
 *
 *       ```c
 *       ```
 *
 *   `js` alone is for both JavaScript packages. Another language, such as a
 *   shell command, names its reader: ` ```sh [python] `. A language that
 *   comes twice begins a new snippet.
 * - **Names.** `:n[skipped_records / skippedRecords / …_skipped_records()]` writes
 *   a name as the reader's language spells it: Python, JavaScript, C, or,
 *   with four parts, Python, Node.js, WebAssembly, C.
 * - **Passages.** `::: for python`, `::: for node wasm`: a passage for the
 *   readers of these languages alone.
 * - **Sentences.** `:in[python]{ Run \`python first.py\`.}`: a part of a
 *   paragraph for these readers alone, so that what they all read and what
 *   each does makes one paragraph, and not two of a line.
 *
 * Every variant is in the page; the stylesheet shows the reader's
 * (`theme/snippets.css`), from the `data-code` attribute that a script in the
 * head sets before the page is drawn. Without a choice, Python shows.
 */
import container from "markdown-it-container";
import deflist from "markdown-it-deflist";
import type MarkdownIt from "markdown-it";
import { LABELS, NAMES, TABS, type Variant, VARIANTS, variantsOf } from "./languages.ts";

const GREEK =
  /[Ͱ-Ͽἀ-῿][̀-ͯͰ-Ͽἀ-῿’·]*(?:[ ,]+[Ͱ-Ͽἀ-῿][̀-ͯͰ-Ͽἀ-῿’·]*)*/g;

export function snippets(md: MarkdownIt): void {
  md.use(deflist);
  md.use(container, "for", {
    validate: (params: string) => /^for\s+\w/.test(params.trim()),
    render(tokens: any[], index: number) {
      if (tokens[index].nesting !== 1) return "</div>\n";
      const variants = variantsNamed(tokens[index].info.trim().replace(/^for\s+/, ""));
      return `<div class="only" data-for="${variants.join(" ")}" data-label="${label(variants)}">\n`;
    },
  });

  md.core.ruler.push("snippets", (state) => {
    const html = (content: string) => {
      const token = new state.Token("html_block", "", 0);
      token.content = content;
      return token;
    };
    const { tokens } = state;
    const out: typeof tokens = [];
    for (let index = 0; index < tokens.length; index++) {
      const group: { token: (typeof tokens)[number]; variants: readonly Variant[] }[] = [];
      const seen = new Set<Variant>();
      for (; index < tokens.length && tokens[index]!.type === "fence"; index++) {
        const variants = variantsOf(tokens[index]!.info);
        if (variants.length === 0 || variants.some((variant) => seen.has(variant))) break;
        variants.forEach((variant) => seen.add(variant));
        group.push({ token: tokens[index]!, variants });
      }
      if (group.length < 2) {
        for (const { token } of group) out.push(token);
        if (group.length === 0) out.push(tokens[index]!);
        else index--;
        continue;
      }
      index--;
      const has = VARIANTS.filter((variant) => seen.has(variant));
      out.push(html(
        `<div class="snippet" data-has="${has.join(" ")}">\n${tabs(has)}`,
      ));
      group.forEach(({ token, variants }, position) => {
        out.push(
          html(
            `<div class="variant" data-for="${variants.join(" ")}" data-label="${label(variants)}"${
              position === 0 ? " data-first" : ""
            }>\n`,
          ),
          token,
          html("</div>\n"),
        );
      });
      out.push(html("</div>\n"));
    }
    state.tokens = out;
  });

  md.inline.ruler.before("link", "names", (state, silent) => {
    const match = /^:n\[((?:[^\[\]]|\[[^\[\]]*\])+)\]/.exec(state.src.slice(state.pos));
    if (match === null) return false;
    if (!silent) {
      const token = state.push("html_inline", "", 0);
      token.content = names(match[1]!.split(" / ")).map(([variants, name]) =>
        `<code class="name" data-for="${variants.join(" ")}" v-pre>${
          // A long name may break after a `_` or a dot.
          md.utils.escapeHtml(name).replace(/[_.](?=\w)/g, "$&<wbr>")
        }</code>`
      ).join("");
    }
    state.pos += match[0].length;
    return true;
  });

  md.inline.ruler.before("link", "in", (state, silent) => {
    const match = /^:in\[([\w ]+)\]\{/.exec(state.src.slice(state.pos, state.posMax));
    if (match === null) return false;
    const start = state.pos + match[0].length;
    const end = closing(state.src, start);
    if (end > state.posMax) return false;
    if (!silent) {
      const variants = variantsNamed(match[1]!);
      const open = state.push("in_open", "span", 1);
      open.attrs = [["class", "in"], ["data-for", variants.join(" ")], ["data-label", label(variants)]];
      const { posMax } = state;
      state.pos = start;
      state.posMax = end;
      state.md.inline.tokenize(state);
      state.posMax = posMax;
      state.push("in_close", "span", -1);
    }
    state.pos = end + 1;
    return true;
  });

  // The italics of the page on Latin are its Latin words.
  md.core.ruler.push("latin", (state) => {
    if (state.env.relativePath !== "guide/latin.md") return;
    for (const { children } of state.tokens) {
      for (const token of children ?? []) if (token.type === "em_open") token.attrSet("lang", "la");
    }
  });

  // Each entry of the glossary has an address, that of its first name.
  md.core.ruler.push("glossary", (state) => {
    if (state.env.relativePath !== "guide/glossary.md") return;
    state.tokens.forEach((token, index, tokens) => {
      if (token.type !== "dt_open") return;
      const [name] = tokens[index + 1]!.content.split(",");
      token.attrSet("id", name!.trim().toLowerCase().replace(/\s+/g, "-"));
    });
  });

  // A column without a title, as the one that names the rows, has no header.
  md.core.ruler.push("headers", (state) => {
    state.tokens.forEach((token, index, tokens) => {
      if (token.type !== "th_open" || tokens[index + 1]?.content !== "") return;
      token.tag = "td";
      tokens[index + 2]!.tag = "td";
    });
  });

  // Greek in running text: its language, for screen readers and the typeface.
  md.core.ruler.push("greek", (state) => {
    state.tokens.forEach((block, index) => {
      if (block.type !== "inline" || block.children === null) return;
      if (state.tokens[index - 1]?.type === "heading_open") return;
      block.children = block.children.flatMap((token) => {
        if (token.type !== "text" || !/[Ͱ-Ͽἀ-῿]/.test(token.content)) {
          return [token];
        }
        const made = new state.Token("html_inline", "", 0);
        made.content = md.utils.escapeHtml(token.content).replace(
          GREEK,
          (greek) => `<span lang="grc">${greek}</span>`,
        );
        return [made];
      });
    });
  });
}

/** Where the brace opened before `start` closes; the braces inside go by two. */
export function closing(source: string, start: number): number {
  let depth = 1;
  for (let at = start; at < source.length; at++) {
    if (source[at] === "{") depth++;
    else if (source[at] === "}" && --depth === 0) return at;
  }
  throw new Error(`":in" does not close: ${source.slice(start, start + 40)}`);
}

/** The variants of `for python node`, or of `:in[python node]`. */
export function variantsNamed(names: string): Variant[] {
  return names.trim().split(/\s+/).flatMap((name) => {
    const variants = NAMES[name];
    if (variants === undefined) throw new Error(`unknown language: ${name}`);
    return variants;
  });
}

/** Replaces every `:in[…]{…}` of a source. */
export function sentences(source: string, replace: (variants: Variant[], text: string) => string): string {
  let out = "";
  let from = 0;
  for (const match of source.matchAll(/:in\[([\w ]+)\]\{/g)) {
    const start = match.index + match[0].length;
    const end = closing(source, start);
    out += source.slice(from, match.index) + replace(variantsNamed(match[1]!), source.slice(start, end));
    from = end + 1;
  }
  return out + source.slice(from);
}

/** The names of variants, for a reader without scripts, who sees them all. */
function label(variants: readonly Variant[]): string {
  return variants.map((variant) => LABELS[variant]).join(", ");
}

/**
 * The source of a page for the index of the search, without what is for C
 * alone, which the pages of the C library have: a search then leads a reader
 * to a page on which the word shows.
 */
export function withoutC(source: string): string {
  return sentences(source, (variants, text) => variants.join() === "c" ? "" : text)
    .replace(/^```c\b[\s\S]*?^```$/gm, "")
    .replace(/^(:{3,}) for c$[\s\S]*?^\1$/gm, "")
    .replace(/:n\[((?:[^\[\]]|\[[^\[\]]*\])+)\]/g, (_, parts: string) =>
      [...new Set(parts.split(" / ").slice(0, -1))].map((name) => `\`${name}\``).join(" "));
}

/** The parts of `:n[…]`, with the variants each is for. */
export function names(parts: readonly string[]): (readonly [readonly Variant[], string])[] {
  if (parts.length === 3) {
    return [[["python"], parts[0]!], [["node", "wasm"], parts[1]!], [["c"], parts[2]!]];
  }
  if (parts.length === 4) return VARIANTS.map((variant, index) => [[variant], parts[index]!]);
  throw new Error(`:n[${parts.join(" / ")}] needs three or four parts`);
}

/** The tabs of a snippet, for the languages it has. */
function tabs(has: readonly Variant[]): string {
  const button = (label: string, variants: readonly Variant[], className: string) =>
    `<button type="button" class="${className}" data-pick="${variants.join(" ")}">${label}</button>`;
  const languages = TABS.flatMap(({ label, variants }) => {
    const present = variants.filter((variant) => has.includes(variant));
    return present.length === 0 ? [] : [button(label, present, "tab")];
  });
  const packages = TABS.flatMap(({ variants }) =>
    variants.length > 1 && variants.every((variant) => has.includes(variant))
      ? [
        `<div class="packages" role="group" aria-label="JavaScript package" data-for="${
          variants.join(" ")
        }">${
          variants.map((variant) => button(LABELS[variant], [variant], "package")).join("")
        }</div>`,
      ]
      : []
  );
  return `<div class="tabs"><div class="languages" role="group" aria-label="Language of the snippet">${
    languages.join("")
  }</div>${packages.join("")}</div>\n`;
}
