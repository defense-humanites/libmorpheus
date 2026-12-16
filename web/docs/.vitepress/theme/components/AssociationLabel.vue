<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!--
  The label of the association that carries the project, under each page, as on
  the site of greek-conversion. The logo is the association's own file, on its
  site, light or dark as the page: loaded from there, it changes in one place.
-->
<script setup lang="ts">
defineProps<{ home?: boolean }>();
const LOGOS = "https://humanites.fr/logos/logo-horizontal";
</script>

<template>
  <section class="association" :class="{ home }" aria-label="Publisher">
    <span>A project of</span>
    <a href="https://humanites.fr/" lang="fr">
      <picture>
        <source media="(prefers-color-scheme: dark)" :srcset="`${LOGOS}-dark.svg`" />
        <img
          :src="`${LOGOS}-light.svg`"
          alt="Association pour la défense des humanités"
          width="166"
          height="36"
          loading="lazy"
          decoding="async"
        />
      </picture>
    </a>
  </section>
</template>

<style scoped>
.association {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 40px;
  padding-top: 24px;
  border-top: 1px solid var(--line);
  font-size: 13px;
  line-height: 1.2;
  color: var(--ink-muted);
}
.association.home {
  justify-content: center;
  margin: 8px 0 64px;
  border-top: 0;
}
a {
  display: inline-flex;
}
img {
  width: auto;
  height: 36px;
  pointer-events: none;
}
</style>
