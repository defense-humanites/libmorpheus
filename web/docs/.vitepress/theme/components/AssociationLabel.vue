<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<!--
  The end of each page: the label of the association that carries the project,
  as on the site of greek-conversion, and the link to edit the page. The logo is the association's own file, on its
  site, light or dark as the page: loaded from there, it changes in one place.
-->
<script setup lang="ts">
import { useData } from "vitepress";
import { computed } from "vue";
import { REPOSITORY } from "../../sidebar.ts";

defineProps<{ home?: boolean }>();
const { page, frontmatter } = useData();
/** A page made from the sources, which has no file to edit, says so. */
const edit = computed(() =>
  frontmatter.value.editLink === false
    ? undefined
    : `${REPOSITORY}/edit/main/web/docs/content/${page.value.filePath}`
);
const LOGOS = "https://humanites.fr/logos/logo-horizontal";
</script>

<template>
  <section class="association" :class="{ home }" aria-label="Publisher">
    <div class="project">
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
    </div>
    <a v-if="!home && edit" class="edit" :href="edit" target="_blank" rel="noopener">
      <span class="vpi-square-pen" aria-hidden="true" />Edit this page
    </a>
  </section>
</template>

<style scoped>
.association {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  margin-top: 28px;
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
.project {
  display: flex;
  align-items: center;
  gap: 14px;
}
a {
  display: inline-flex;
}
.edit {
  align-items: center;
  gap: 7px;
  margin-left: auto;
  color: inherit;
  white-space: nowrap;
}
.edit:hover {
  color: var(--link);
}
/* Where the line is too short, the logo goes under its words, and shrinks if
   it must. */
@media (max-width: 479px) {
  .association:not(.home) {
    flex-wrap: nowrap;
  }
  .association:not(.home) :is(.project, .project a, picture) {
    min-width: 0;
    max-width: 100%;
  }
  .association:not(.home) .project {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
@media print {
  .edit {
    display: none;
  }
}
img {
  width: auto;
  max-width: 100%;
  height: 36px;
  object-fit: contain;
  object-position: left;
  pointer-events: none;
}
</style>
