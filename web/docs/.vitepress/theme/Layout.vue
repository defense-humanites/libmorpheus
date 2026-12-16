<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<script setup lang="ts">
import { useData, useRoute } from "vitepress";
import DefaultTheme from "vitepress/theme";
import { nextTick, onMounted, onUnmounted, watch } from "vue";
import AssociationLabel from "./components/AssociationLabel.vue";
import LanguageSelect from "./components/LanguageSelect.vue";
import { language, listen, markPressed } from "./language.ts";

const { Layout } = DefaultTheme;
const route = useRoute();
const { frontmatter } = useData();
let stop: (() => void) | undefined;

onMounted(() => {
  stop = listen();
  markPressed();
});
onUnmounted(() => stop?.());
watch([language, () => route.path], () => nextTick(markPressed), { flush: "post" });
</script>

<template>
  <Layout>
    <template #nav-bar-content-before><LanguageSelect class="in-bar" /></template>
    <template #nav-screen-content-before><LanguageSelect class="in-screen" /></template>
    <template #doc-after><AssociationLabel /></template>
    <template #page-bottom><AssociationLabel v-if="frontmatter.home" home /></template>
  </Layout>
</template>
