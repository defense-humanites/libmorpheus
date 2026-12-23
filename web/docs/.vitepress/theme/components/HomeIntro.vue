<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!--
  The opening of the home page, above the example given in the page's Markdown:
  the logo, which is the page's heading, what the library is, and the way in.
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
      A library for Python, Node.js, WebAssembly, and C that analyzes Ancient Greek and Latin
      word forms, generates the inflected forms of a lemma, and scans verse.
    </p>
    <p class="description origin">
      It modernizes Morpheus, the morphological analyzer of the Perseus Digital Library.
    </p>
    <div class="actions">
      <a class="action primary" :href="withBase('/guide/getting-started')">Get started</a>
      <a class="action" :href="withBase('/guide/how-it-works')">How it works</a>
    </div>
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
.origin {
  margin-top: -12px;
  font-size: 18px;
  line-height: 26px;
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
  border-radius: var(--radius);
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
@media (max-width: 640px) {
  .intro {
    padding-top: 40px;
  }
  .description {
    font-size: 18px;
    line-height: 26px;
  }
  .origin {
    font-size: 16px;
    line-height: 24px;
  }
}
/* On a wide screen, with the example in two columns: see style.css. */
@media (min-width: 1920px) {
  .intro {
    gap: 28px;
    padding: 48px 0 72px;
  }
  h1 img {
    width: 560px;
  }
  .description {
    max-width: 50rem;
    font-size: 25px;
    line-height: 35px;
  }
  .origin {
    font-size: 20px;
    line-height: 28px;
  }
}
</style>
