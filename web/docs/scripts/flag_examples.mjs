// SPDX-License-Identifier: AGPL-3.0-or-later

/**
 * A form that carries each morphology flag, with its lemma, in Beta Code, for
 * the page of the flags. `check_examples.mjs` analyzes every one with the
 * Alpheios stem library, and fails when an analysis no longer has the flag. A
 * flag without an example has none here that a reader would recognize.
 */
export const FLAG_EXAMPLES = {
  "apocope": ["ka/bbale", "kataba/llw"],
  "attic-reduplication": ["a)kh/koa", "a)kou/w"],
  "contracted": ["timw=men", "tima/w"],
  "desiderative": ["gelasei/w", "gela/w"],
  "elided-preverb": ["a)mfe/luse", "a)mfi/-lu/w"],
  "enclitic": ["fhsi/", "fhmi/"],
  "en-to-eni": ["e)niba/llw", "e)mba/llw"],
  "geographic-name": ["*)aqh=nai", "*)aqh=nai"],
  "has-augment": ["e)/lusa", "lu/w"],
  "has-preverb": ["a)pe/dwke", "a)podi/dwmi"],
  "impersonal": ["xrh/", "xrh/"],
  "indeclinable-form": ["kai/", "kai/"],
  "irregular-form": ["e)sti/", "ei)mi/"],
  "irregular-superlative": ["ka/llistos", "kalo/s"],
  "iterative": ["lu/eske", "lu/w"],
  "late": ["lue/twsan", "lu/w"],
  "meta-to-peda": ["pedadi/dwmai", "metadi/dwmi"],
  "n-infix": ["la/mbane", "lamba/nw"],
  "nu-movable": ["fhsi/n", "fhmi/"],
  "para-to-parai": ["paraibai/nw", "parabai/nw"],
  "poetic": ["ei)ni/", "e)n"],
  "present-reduplication": ["di/dwmi", "di/dwmi"],
  "preverb-augment": ["h)nei/xeto", "a)ne/xw"],
  "proclitic": ["o(", "o("],
  "pros-to-poti": ["potiba/llw", "prosba/llw"],
  "pros-to-proti": ["protiba/llw", "prosba/llw"],
  "rare": ["ballh/sw", "ba/llw"],
  "raw-preverb": ["proe/hke", "proi/hmi"],
  "reduplication": ["h)ga/gomen", "a)/gw"],
  "short-eis": ["e)sba/llw", "ei)sba/llw"],
  "short-penult": ["xalepw/teros", "xalepo/s"],
  "short-subjunctive": ["i)/omen", "ei)=mi"],
  "sigma-to-ci": ["cune/balon", "sumba/llw"],
  "stem-accent": ["*)aqhnai=os", "*)aqhnai=os"],
  "suffix-accent": ["path/r", "path/r"],
  "syncope": ["patro/s", "path/r"],
  "unaspirated-preverb": ["a)pi/keto", "a)fikne/omai"],
  "unaugmented": ["ba/lon", "ba/llw"],
  "uncontracted-ending": ["i(sta/ousi", "i(/sthmi"],
  "uper-to-upeir": ["u(pei/rexon", "u(pere/xw"],
};
