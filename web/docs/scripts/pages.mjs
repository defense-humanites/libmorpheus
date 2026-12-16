// SPDX-License-Identifier: AGPL-3.0-or-later

import { readdir, readFile } from "node:fs/promises";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

export const CONTENT = fileURLToPath(new URL("../content/", import.meta.url));

/** Every page, by its path from `content/`. */
export async function readPages() {
  const files = (await readdir(CONTENT, { recursive: true, withFileTypes: true }))
    .filter((file) => file.isFile() && file.name.endsWith(".md"))
    .map((file) => join(file.parentPath, file.name)).sort();
  return Promise.all(
    files.map(async (file) => ({ path: relative(CONTENT, file), text: await readFile(file, "utf8") })),
  );
}

/** The code blocks of a page: the info string, the code, and the line. */
export function fences(text) {
  const found = [];
  let open;
  text.split("\n").forEach((line, index) => {
    const mark = line.match(/^(`{3,})(.*)$/);
    if (open === undefined) {
      if (mark !== null) open = { mark: mark[1], info: mark[2].trim(), line: index + 1, code: [] };
    } else if (line.trim() === open.mark) {
      found.push({ info: open.info, line: open.line, code: open.code.join("\n") });
      open = undefined;
    } else open.code.push(line);
  });
  return found;
}
