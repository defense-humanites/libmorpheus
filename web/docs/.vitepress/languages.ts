// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * The languages of the snippets. The documentation covers three languages,
 * Python, JavaScript, and C; JavaScript has two packages, Node.js and
 * WebAssembly, whose calls differ (one is asynchronous and names the values,
 * the other is synchronous and returns the codes of the C ABI), so that a
 * reader of JavaScript also chooses between them.
 */
export type Variant = "python" | "node" | "wasm" | "c";

export const VARIANTS: readonly Variant[] = ["python", "node", "wasm", "c"];

/** The tabs of a snippet, in their order: a language, and its variants. */
export const TABS: readonly {
  readonly label: string;
  readonly variants: readonly Variant[];
}[] = [
  { label: "Python", variants: ["python"] },
  { label: "JavaScript", variants: ["node", "wasm"] },
  { label: "C", variants: ["c"] },
];

export const LABELS: Readonly<Record<Variant, string>> = {
  python: "Python",
  node: "Node.js",
  wasm: "WebAssembly",
  c: "C",
};

/** What a fence or a `for` container may name: `js` stands for both packages. */
export const NAMES: Readonly<Record<string, readonly Variant[]>> = {
  python: ["python"],
  js: ["node", "wasm"],
  node: ["node"],
  wasm: ["wasm"],
  c: ["c"],
};

/** The variants of a fence, from its info string: ` ```js [wasm] `, ` ```sh [python] `. */
export function variantsOf(info: string): readonly Variant[] {
  const label = info.match(/\[([\w ]+)\]/)?.[1];
  if (label !== undefined) {
    return label.split(" ").flatMap((name) => {
      const variants = NAMES[name];
      if (variants === undefined) {
        throw new Error(`unknown snippet language: ${name}`);
      }
      return variants;
    });
  }
  return NAMES[info.trim().split(/[\s{:]/)[0]!] ?? [];
}
