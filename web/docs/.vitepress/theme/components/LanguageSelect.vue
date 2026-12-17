<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!--
  The language of the snippets, for the whole site: the same choice as the tabs
  of each snippet, at hand on a page that has none but names functions and
  values in the reader's language.
-->
<script setup lang="ts">
import { LABELS, TABS, type Variant } from "../../languages.ts";
import { language, pick, place } from "../language.ts";

function change(event: Event) {
  pick((event.target as HTMLSelectElement).value as Variant, place());
}
</script>

<template>
  <label class="language-select">
    <span class="visually-hidden">Language of the snippets</span>
    <select title="Language of the snippets" :value="language" @change="change">
      <template v-for="tab in TABS" :key="tab.label">
        <option v-if="tab.variants.length === 1" :value="tab.variants[0]">{{ tab.label }}</option>
        <optgroup v-else :label="tab.label">
          <option v-for="variant in tab.variants" :key="variant" :value="variant">
            {{ LABELS[variant] }}
          </option>
        </optgroup>
      </template>
    </select>
  </label>
</template>

<style scoped>
.language-select {
  position: relative;
  display: inline-flex;
  align-items: center;
}
.language-select::after {
  content: "";
  position: absolute;
  right: 12px;
  width: 6px;
  height: 6px;
  border: solid currentColor;
  border-width: 0 1.5px 1.5px 0;
  transform: translateY(-2px) rotate(45deg);
  pointer-events: none;
}
select {
  height: 36px;
  padding: 0 30px 0 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface-raised);
  color: var(--ink);
  font-family: inherit;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  appearance: none;
}
select:hover {
  border-color: var(--ink-muted);
}
.in-bar {
  display: none;
}
.in-screen {
  display: flex;
  margin: 24px 0 8px;
}
:is(.in-screen, .in-page) select {
  width: 100%;
  height: 44px;
  font-size: 16px;
}
@media (min-width: 768px) {
  .in-bar {
    display: inline-flex;
    margin-left: 32px;
  }
}
@media (min-width: 768px) and (max-width: 1199px) {
  .in-bar {
    margin-left: 16px;
  }
  .in-bar select {
    width: 122px;
    padding: 0 22px 0 10px;
    font-size: 13px;
  }
}
</style>
