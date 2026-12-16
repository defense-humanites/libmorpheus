// SPDX-License-Identifier: AGPL-3.0-or-later

import { ref } from "vue";
import { type Variant, VARIANTS } from "../languages.ts";

const KEY = "morpheus-code";
/** The reader's last JavaScript package, to which the JavaScript tab returns. */
const PACKAGE_KEY = "morpheus-code-js";

/** The language of the snippets, shared by every selector of the page. */
export const language = ref<Variant>("python");

function stored(key: string): Variant | null {
  try {
    const value = localStorage.getItem(key) as Variant | null;
    return value !== null && VARIANTS.includes(value) ? value : null;
  } catch {
    return null;
  }
}

function store(key: string, value: Variant): void {
  try {
    localStorage.setItem(key, value);
  } catch {
    // Storage refused: the choice lasts as long as the page.
  }
}

/**
 * Shows the snippets in a language. `anchor`, the button pressed, stays where
 * it is on the screen: the snippets above it change height too.
 */
export function pick(variant: Variant, anchor?: Element): void {
  const before = anchor?.getBoundingClientRect().top;
  language.value = variant;
  document.documentElement.dataset.code = variant;
  store(KEY, variant);
  if (variant === "node" || variant === "wasm") store(PACKAGE_KEY, variant);
  // An address that names a language names the one that shows.
  const url = new URL(location.href);
  if (url.searchParams.has("code")) {
    url.searchParams.set("code", variant);
    history.replaceState(history.state, "", url);
  }
  if (anchor !== undefined && before !== undefined) {
    const shift = anchor.getBoundingClientRect().top - before;
    if (shift !== 0) scrollBy({ top: shift, behavior: "instant" });
  }
}

/**
 * What the reader is reading: the first title, paragraph, or item in sight,
 * of those that every language has, to keep it in place when the selector of
 * the header changes the text above it.
 */
export function place(): Element | undefined {
  const header = document.querySelector(".VPLocalNav, .VPNav")?.getBoundingClientRect().bottom ?? 0;
  const blocks = document.querySelectorAll(".vp-doc :is(h1, h2, h3, p, li, dt, tr)");
  return [...blocks].find((block) =>
    block.closest(".only, .snippet") === null &&
    block.getBoundingClientRect().top >= Math.max(header, 0)
  );
}

/** A link of the site that names a language, `?code=c`, as a first visit does. */
export function address(): void {
  const named = new URLSearchParams(location.search).get("code") as Variant | null;
  if (named !== null && VARIANTS.includes(named) && named !== language.value) pick(named);
}

/** Takes up the choice made before the page was drawn, and hears the tabs. */
export function listen(): () => void {
  const current = document.documentElement.dataset.code as Variant | undefined;
  if (current !== undefined && VARIANTS.includes(current)) language.value = current;
  const click = (event: MouseEvent) => {
    const button = (event.target as Element | null)?.closest?.("[data-pick]");
    if (!button) return;
    const choices = button.getAttribute("data-pick")!.split(" ") as Variant[];
    if (choices.includes(language.value)) return;
    const last = stored(PACKAGE_KEY);
    pick(last !== null && choices.includes(last) ? last : choices[0]!, button);
  };
  // Another tab of the browser chose a language.
  const storage = (event: StorageEvent) => {
    const value = event.newValue as Variant | null;
    if (event.key === KEY && value !== null && VARIANTS.includes(value)) {
      language.value = value;
      document.documentElement.dataset.code = value;
    }
  };
  addEventListener("click", click);
  addEventListener("storage", storage);
  return () => {
    removeEventListener("click", click);
    removeEventListener("storage", storage);
  };
}

/** Tells assistive technology which tab of each snippet is the current one. */
export function markPressed(): void {
  for (const button of document.querySelectorAll("[data-pick]")) {
    const snippet = button.closest("[data-has]");
    const has = snippet?.getAttribute("data-has")?.split(" ") ?? [];
    // A snippet without the reader's language shows its first one.
    const shown = has.includes(language.value)
      ? language.value
      : snippet?.querySelector("[data-first]")?.getAttribute("data-for")?.split(" ")[0] ?? "";
    const pressed = button.getAttribute("data-pick")!.split(" ").includes(shown);
    button.setAttribute("aria-pressed", String(pressed));
  }
}
