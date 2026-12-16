// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * The documentation for AI agents, written after each build beside the pages,
 * after the llms.txt convention (https://llmstxt.org/): `llms.txt`, an index
 * of the pages in the order of the sidebar, with their descriptions, and each
 * page in Markdown at its address followed by `.md`. The marks of the language
 * selector are written out: a name in every language, a passage with the
 * languages it is for.
 */
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { LABELS, NAMES } from "./languages.ts";
import { GROUPS, PROJECT, REPOSITORY } from "./sidebar.ts";
import { names } from "./snippets.ts";

export interface Page {
  readonly title: string;
  readonly description: string;
  readonly body: string;
}

/** A page of `content/`, its front matter read and its license comment left out. */
export async function readPage(srcDir: string, path: string): Promise<Page> {
  const text = await readFile(join(srcDir, `${path}.md`), "utf8");
  const match = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (match === null) throw new Error(`${path}.md has no front matter`);
  const field = (name: string) => {
    const value = match[1]!.match(new RegExp(`^${name}:\\s*(.+)$`, "m"))?.[1];
    if (value === undefined) throw new Error(`${path}.md has no ${name}`);
    return value.startsWith('"') ? JSON.parse(value) as string : value.trim();
  };
  return {
    title: field("title"),
    description: field("description"),
    body: text.slice(match[0].length).trim(),
  };
}

export async function writeLlms(
  srcDir: string,
  outDir: string,
  site: string,
  description: string,
): Promise<void> {
  const link = (text: string) =>
    text.replace(/\]\((\/[^)#\s]*)(#[^)\s]*)?\)/g, (_, path, hash = "") =>
      `](${site}${path}.md${hash})`);
  const plain = (text: string) =>
    link(text)
      .replace(/:n\[((?:[^\[\]]|\[[^\[\]]*\])+)\]/g, (_, parts: string) =>
        names(parts.split(" / "))
          .map(([variants, name]) =>
            `\`${name}\` (${variants.length > 1 ? "JavaScript" : LABELS[variants[0]!]})`
          ).join(", "))
      .replace(/^:{3,} for (.+)$/gm, (_, list: string) =>
        `**${
          list.trim().split(/\s+/)
            .map((name) => name === "js" ? "JavaScript" : LABELS[NAMES[name]![0]!]).join(", ")
        }:**\n`)
      .replace(/^:{3,} (\w+)(.*)$/gm, (_, kind: string, title: string) =>
        `**${title.trim() || kind[0]!.toUpperCase() + kind.slice(1)}:**\n`)
      .replace(/^:{3,}[ \t]*$/gm, "")
      .replace(/ \{#[\w-]+\}$/gm, "");

  const sections: string[] = [];
  for (const group of GROUPS) {
    const entries: string[] = [];
    for (const path of group.pages) {
      const page = await readPage(srcDir, path);
      const file = join(outDir, `${path}.md`);
      await mkdir(dirname(file), { recursive: true });
      await writeFile(file, `# ${page.title}\n\n> ${page.description}\n\n${plain(page.body).replace(/^# .+\n+/, "")}\n`);
      entries.push(`- [${page.title}](${site}/${path}.md): ${page.description}`);
    }
    sections.push(`## ${group.label}\n\n${entries.join("\n")}`);
  }
  const raw = REPOSITORY.replace("github.com", "raw.githubusercontent.com");
  sections.push(
    `## Optional\n\n${
      PROJECT.map(([label, path]) => `- [${label}](${raw}/main/${path})`).join("\n")
    }`,
  );
  await writeFile(
    join(outDir, "llms.txt"),
    `# libmorpheus\n\n> ${description}\n\nPython: \`pip install libmorpheus\`. Node.js: \`npm install @libmorpheus/node\`. Browsers, Deno, Bun, and edge runtimes: \`npm install @libmorpheus/wasm\`. C: release archives on GitHub. No package contains linguistic data, which is acquired apart. Greek is given and returned in Beta Code, not in Greek script.\n\nEvery page of this site is also in Markdown: add \`.md\` to its address, as the links below do.\n\n${
      sections.join("\n\n")
    }\n`,
  );
}
