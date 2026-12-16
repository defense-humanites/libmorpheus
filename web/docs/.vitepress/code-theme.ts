// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * Code in the colours of the design system (`theme/tokens.css`), Calcaire and
 * Terre d'ombre: keywords in sepia and functions in the ink, both bold,
 * strings in gold, comments muted and in italics. Every colour is above 4.5:1
 * on the raised surface.
 */
interface Colors {
  readonly background: string;
  readonly ink: string;
  readonly muted: string;
  readonly keyword: string;
  readonly string: string;
}

function theme(type: "light" | "dark", colors: Colors) {
  return {
    name: `libmorpheus-${type}`,
    type,
    colors: {
      "editor.background": colors.background,
      "editor.foreground": colors.ink,
    },
    tokenColors: [
      { settings: { foreground: colors.ink } },
      {
        scope: ["comment", "punctuation.definition.comment"],
        settings: { foreground: colors.muted, fontStyle: "italic" },
      },
      {
        scope: [
          "keyword",
          "storage",
          "constant.language",
          "variable.language",
          "support.type.built-in",
          "keyword.control.directive",
        ],
        settings: { foreground: colors.keyword, fontStyle: "bold" },
      },
      {
        scope: ["keyword.operator"],
        settings: { foreground: colors.ink, fontStyle: "" },
      },
      {
        scope: ["string", "punctuation.definition.string", "constant.character.escape"],
        settings: { foreground: colors.string, fontStyle: "" },
      },
      { scope: ["constant.numeric"], settings: { foreground: colors.keyword } },
      {
        scope: ["entity.name.function", "support.function", "meta.function-call.generic"],
        settings: { foreground: colors.ink, fontStyle: "bold" },
      },
    ],
  } as const;
}

export const CODE_THEMES = {
  light: theme("light", {
    background: "#F1EBDF",
    ink: "#2A2219",
    muted: "#6B5944",
    keyword: "#6B4423",
    string: "#87520F",
  }),
  dark: theme("dark", {
    background: "#362C21",
    ink: "#F0E2C6",
    muted: "#B8A68E",
    keyword: "#E0BE8F",
    string: "#E2C97D",
  }),
};
