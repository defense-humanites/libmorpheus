// SPDX-License-Identifier: AGPL-3.0-or-later
//
// The subset of a stemlib that the libmorpheus runtime reads: what open()
// validates (the rule tables, the stem indices and their pre-index sidecars,
// the ending and derivation indices, and the compound verb list) plus what
// analysis and generation read lazily (the ending tables by stem class and
// the generation indices). The historical sources under stemsrc/, the index
// production scripts, the old copies of the rule tables and the per-dataset
// extras are not read at run time.

/** Stemlib directory of each ISO 639-3 language code the datasets declare. */
export const LANGUAGE_DIRECTORIES = Object.freeze({ grc: "Greek", lat: "Latin" });

/**
 * Path of the generation index of each language. The Greek one is at the
 * stemlib root, where it was before there was another.
 */
export const GENERATION_INDICES = Object.freeze({ grc: "gener.index", lat: "Latin/gener.index" });

const RUNTIME_FILE =
  /^(?:rule_files\/[^/]+\.table|steminds\/(?:nomind|vbind)(?:\.lindex)?|endtables\/(?:indices|out)\/[^/]+|derivs\/indices\/derivind|stemsrc\/vbs\.cmp\.ml)$/;

/** The language whose directory holds `path`, or undefined if none does. */
function languageOf(path) {
  const directory = path.slice(0, Math.max(path.indexOf("/"), 0));
  return Object.keys(LANGUAGE_DIRECTORIES)
    .find((code) => LANGUAGE_DIRECTORIES[code] === directory);
}

/**
 * Whether the full subset of `languages` (ISO 639-3 codes) keeps `path`: all
 * but the directories of the other languages.
 */
export function isLanguageFile(path, languages) {
  const language = languageOf(path);
  return language === undefined || languages.includes(language);
}

/**
 * Whether `path` (relative to the stemlib root, `/`-separated) belongs to
 * the runtime subset of one of `languages` (ISO 639-3 codes).
 */
export function isRuntimeFile(path, languages) {
  if (path === GENERATION_INDICES.grc) return true;
  if (path === GENERATION_INDICES.lat) return languages.includes("lat");
  const language = languageOf(path);
  if (language === undefined || !languages.includes(language)) return false;
  return RUNTIME_FILE.test(path.slice(path.indexOf("/") + 1));
}

/**
 * Validate a list of ISO 639-3 codes against a dataset's languages. Returns
 * the dataset's own order.
 */
export function selectLanguages(requested, available) {
  if (requested === undefined) return [...available];
  const codes = [...new Set(requested)];
  if (codes.length === 0) throw new TypeError("at least one language is required");
  for (const code of codes) {
    if (!(code in LANGUAGE_DIRECTORIES)) throw new TypeError(`unknown language: ${code}`);
    if (!available.includes(code)) throw new TypeError(`language ${code} is not in this dataset`);
  }
  return available.filter((code) => codes.includes(code));
}
