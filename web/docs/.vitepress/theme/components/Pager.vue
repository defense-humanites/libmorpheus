<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!--
  The previous and the next pages, on the route of the reader's language
  (`sidebar.ts`). VitePress knows one order for all: this has one pair of links
  for each route that differs, and the stylesheet shows the reader's, as it
  does for the passages of the text (`snippets.css`).
-->
<script setup lang="ts">
import { useData, withBase } from "vitepress";
import { computed } from "vue";
import { LABELS, type Variant, VARIANTS } from "../../languages.ts";
import { route, routeOf } from "../../sidebar.ts";

const { page, theme } = useData();

interface Pair {
  readonly variants: Variant[];
  readonly prev?: string;
  readonly next?: string;
}

const pairs = computed(() => {
  const path = page.value.relativePath.replace(/\.md$/, "");
  const found: Pair[] = [];
  for (const variant of VARIANTS) {
    const pages = route(routeOf(path, variant));
    const at = pages.indexOf(path);
    if (at < 0) continue;
    const [prev, next] = [pages[at - 1], pages[at + 1]];
    const same = found.find((pair) => pair.prev === prev && pair.next === next);
    if (same === undefined) found.push({ variants: [variant], prev, next });
    else same.variants.push(variant);
  }
  return found;
});
const label = (variants: readonly Variant[]) => variants.map((variant) => LABELS[variant]).join(", ");
const title = (path: string): string => theme.value.titles[path];
</script>

<template>
  <footer v-if="pairs.length > 0" class="VPDocFooter">
    <div
      v-for="{ variants, prev, next } in pairs"
      :key="variants.join()"
      class="only"
      :data-for="variants.join(' ')"
      :data-label="label(variants)"
    >
      <nav class="prev-next" aria-label="Previous and next pages">
        <div class="pager">
          <a v-if="prev" class="pager-link prev" :href="withBase(`/${prev}`)">
            <span class="desc">Previous</span>
            <span class="title">{{ title(prev) }}</span>
          </a>
        </div>
        <div class="pager">
          <a v-if="next" class="pager-link next" :href="withBase(`/${next}`)">
            <span class="desc">Next</span>
            <span class="title">{{ title(next) }}</span>
          </a>
        </div>
      </nav>
    </div>
  </footer>
</template>

<style scoped>
.VPDocFooter {
  margin-top: 64px;
}
.prev-next {
  display: grid;
  border-top: 1px solid var(--line);
}
.pager-link {
  display: block;
}
.pager-link.next {
  text-align: right;
}
.desc {
  line-height: 20px;
  font-weight: 500;
}
.title {
  display: block;
  color: var(--link);
  transition: color 0.25s;
}
</style>
