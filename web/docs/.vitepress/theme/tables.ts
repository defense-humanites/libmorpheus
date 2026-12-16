// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * A table wider than the page scrolls in its frame (`config.ts`). The frame
 * then fades on the right while columns are out of sight (`style.css`), and
 * the keyboard reaches it, under a name: the title that the table is below.
 */
const heard = new WeakSet<Element>();

function fade(frame: Element): void {
  const left = frame.scrollWidth - frame.clientWidth - frame.scrollLeft;
  frame.classList.toggle("goes-on", left > 1);
}

export function frameTables(): void {
  let title = "";
  for (const element of document.querySelectorAll(".vp-doc :is(h1, h2, h3, .table)")) {
    if (!element.classList.contains("table")) {
      title = element.firstChild?.textContent?.trim() ?? "";
      continue;
    }
    if (element.scrollWidth > element.clientWidth) {
      element.setAttribute("tabindex", "0");
      element.setAttribute("role", "region");
      element.setAttribute("aria-label", `Table: ${title}`);
    } else {
      for (const name of ["tabindex", "role", "aria-label"]) element.removeAttribute(name);
    }
    fade(element);
    if (!heard.has(element)) {
      heard.add(element);
      element.addEventListener("scroll", () => fade(element), { passive: true });
    }
  }
}
