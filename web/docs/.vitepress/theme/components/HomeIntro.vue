<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!--
  The opening of the home page, above the example given in the page's Markdown:
  the logo, which is the page's heading, what the library is, and the ways in.
-->
<script setup lang="ts">
import { withBase } from "vitepress";
</script>

<template>
  <section class="intro">
    <h1>
      <picture>
        <source media="(prefers-color-scheme: dark)" :srcset="withBase('/logo-dark.svg')" />
        <img :src="withBase('/logo-light.svg')" alt="libmorpheus" width="595" height="117" />
      </picture>
    </h1>
    <p class="description">
      A modernization of the Morpheus morphological analyzer for Ancient Greek and Latin,
      as a thread&#8209;safe library for C, Python, Node.js, and WebAssembly.
    </p>
    <p class="what">
      Give it an inflected form, such as <span lang="grc">ἔλυσα</span>: it returns the lemma,
      <span lang="grc">λύω</span>, the stem and the ending, and the morphology, here the first
      person singular of the aorist indicative active. For Greek, it also generates the forms
      of a lemma.
    </p>
    <div class="actions">
      <a class="action primary" :href="withBase('/guide/getting-started')">Get started</a>
      <a class="action" :href="withBase('/guide/how-it-works')">How it works</a>
    </div>
    <p class="paths">
      <span>Working on texts?
        <a :href="withBase('/guide/recipes/lemmatize-a-text')">Lemmatize a text</a>, or
        <a :href="withBase('/guide/recipes/search-by-lemma')">search it by lemma</a>.</span>
      <span>Writing C? <a :href="withBase('/c/install-and-link')">The C library</a>.</span>
      <span>In a browser or at the edge?
        <a :href="withBase('/wasm/module-and-data')">WebAssembly</a>.</span>
    </p>
  </section>
</template>

<style scoped>
.intro {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24px;
  padding: 64px 0 40px;
  text-align: center;
}
h1 {
  margin: 0;
  border: 0;
  line-height: 0;
}
h1 img {
  width: min(440px, 80vw);
  height: auto;
}
.description {
  max-width: 44rem;
  margin: 0;
  color: var(--ink-muted);
  font-size: 22px;
  line-height: 30px;
  text-wrap: balance;
}
.what {
  max-width: 40rem;
  margin: 0;
  font-size: 17px;
  line-height: 27px;
  text-wrap: pretty;
}
.actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
}
.action {
  padding: 12px 24px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: var(--surface-raised);
  color: var(--ink);
  font-weight: 600;
  line-height: 24px;
  text-decoration: none;
  transition: border-color 0.15s ease, background-color 0.15s ease;
}
.action:hover {
  border-color: var(--ink-muted);
  color: var(--ink);
}
.action.primary {
  border-color: var(--link);
  background: var(--link);
  color: var(--surface);
}
.action.primary:hover {
  border-color: var(--link-hover);
  background: var(--link-hover);
}
.paths a {
  color: var(--link);
  text-decoration: underline;
  text-decoration-color: color-mix(in srgb, currentColor 40%, transparent);
  text-underline-offset: 0.2em;
}
.paths a:hover {
  text-decoration-color: currentColor;
}
.paths {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 4px 12px;
  margin: 0;
  color: var(--ink-muted);
  font-size: 15px;
}
@media (max-width: 640px) {
  .intro {
    padding-top: 40px;
  }
  .description {
    font-size: 18px;
    line-height: 26px;
  }
}
</style>
