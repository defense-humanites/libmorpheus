// SPDX-License-Identifier: AGPL-3.0-or-later

import DefaultTheme from "vitepress/theme";
import type { Theme } from "vitepress";
import Layout from "./Layout.vue";
import HomeIntro from "./components/HomeIntro.vue";
import "./tokens.css";
import "./style.css";
import "./snippets.css";

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    app.component("HomeIntro", HomeIntro);
  },
} satisfies Theme;
