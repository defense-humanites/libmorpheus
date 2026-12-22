<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<script setup lang="ts">
import { useData, useRoute } from "vitepress";
import DefaultTheme from "vitepress/theme";
import { nextTick, onMounted, onUnmounted, watch } from "vue";
import AssociationLabel from "./components/AssociationLabel.vue";
import LanguageSelect from "./components/LanguageSelect.vue";
import Pager from "./components/Pager.vue";
import { address, language, listen, markPressed } from "./language.ts";
import { frameTables } from "./tables.ts";

const { Layout } = DefaultTheme;
const route = useRoute();
const { frontmatter } = useData();
let stop: (() => void) | undefined;

function mark() {
  markPressed();
  frameTables();
}
onMounted(() => {
  const unlisten = listen();
  addEventListener("resize", frameTables);
  stop = () => {
    unlisten();
    removeEventListener("resize", frameTables);
  };
  mark();
});
onUnmounted(() => stop?.());
watch(() => route.path, address);
watch([language, () => route.path], () => nextTick(mark), { flush: "post" });
</script>

<template>
  <Layout>
    <template #nav-bar-content-before><LanguageSelect class="in-bar" /></template>
    <template #nav-screen-content-before><LanguageSelect class="in-screen" /></template>
    <template #doc-before><LanguageSelect class="in-page" /></template>
    <template #doc-after>
      <Pager />
      <AssociationLabel />
    </template>
    <template #page-bottom><AssociationLabel v-if="frontmatter.home" home /></template>
  </Layout>
</template>
