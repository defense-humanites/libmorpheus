// SPDX-License-Identifier: AGPL-3.0-or-later
// @ts-self-types="./names.d.ts"
//
// Names for the numeric codes that `analyze()`, `generate()`, and `scan()`
// return, and constants for the filters of `generate()`. The names, the
// constants, and the shape of the named records are those of
// @libmorpheus/node. This file imports nothing, so that it can be copied into
// a page, and an application that keeps the codes does not load it.

export const MorpheusPartOfSpeech = Object.freeze({
  Unknown: 0, Noun: 1, Verb: 2, Adjective: 3, Adverb: 4, Article: 5,
  Pronoun: 6, Numeral: 7, Preposition: 8, Conjunction: 9, Particle: 10,
  Interjection: 11,
});
export const MorpheusPerson = Object.freeze({ None: 0, First: 1, Second: 2, Third: 3 });
export const MorpheusNumber = Object.freeze({ None: 0, Singular: 1, Dual: 2, Plural: 3 });
export const MorpheusGender = Object.freeze({
  None: 0, Adverbial: 1, Feminine: 2, Masculine: 4, Neuter: 8,
});
export const MorpheusCase = Object.freeze({
  None: 0, Ablative: 1, Accusative: 2, Dative: 4, Genitive: 8,
  Nominative: 16, Vocative: 32,
});
export const MorpheusTense = Object.freeze({
  None: 0, Present: 1, Imperfect: 2, Future: 3, Aorist: 4, Perfect: 5,
  Pluperfect: 6, FuturePerfect: 7, PastAbsolute: 8,
});
export const MorpheusMood = Object.freeze({
  None: 0, Conditional: 1, Gerundive: 2, Imperative: 3, Indicative: 4,
  Infinitive: 5, Optative: 6, Participle: 7, Subjunctive: 8, Supine: 9,
});
export const MorpheusVoice = Object.freeze({
  None: 0, Active: 1, Passive: 2, Middle: 4, MedioPassive: 6, Deponent: 5,
});
export const MorpheusDegree = Object.freeze({
  None: 0, Positive: 1, Comparative: 2, Superlative: 3,
});
export const MorpheusDialect = Object.freeze({
  All: 0, Aeolic: 1, Attic: 2, Doric: 4, Homeric: 8, Ionic: 16,
  Lesbian: 32, NonHomericEpic: 64, Paradigm: 128, Epic: 72, Prose: 256,
});
export const MorpheusGeographicRegion = Object.freeze({
  None: 0, Arcadia: 1, Argolid: 2, Boeotia: 4, Cos: 8, Crete: 16,
  Cyprus: 32, Cyrene: 64, Elis: 128, Heraclea: 256, Laconia: 512,
  Locris: 1024, Megarid: 2048, Phocis: 4096, Rhodes: 8192, Thera: 16384,
});
export const MorpheusTruncatedField = Object.freeze({
  None: 0, Raw: 1 << 0, Workword: 1 << 1, Lemma: 1 << 2,
  Preverb: 1 << 3, Augment: 1 << 4, Stem: 1 << 5, Suffix: 1 << 6,
  Ending: 1 << 7, Crasis: 1 << 8, DictionaryForm: 1 << 9,
  EnglishForm: 1 << 10, RawPreverb: 1 << 11, Domains: 1 << 12,
});

export const MorpheusMorphFlag = Object.freeze({
  SyllAugment: 74, CompOnly: 7, Enclitic: 19, Iterative: 35,
  SuffixAccent: 73, StemAccent: 72, Contracted: 8, PersonName: 52,
  AntepenultAccent: 3, IrregularSuperlative: 34, IrregularComparative: 32,
  NoComparison: 47, ShortPenult: 69, LongPenult: 38, RecessiveAccent: 64,
  AccentOptional: 0, NeedsAccent: 43, RhoEtaIotaAlpha: 66,
  NotInComposition: 45, HasPreverb: 26, Unaugmented: 79, Dissimilation: 13,
  Proclitic: 56, Apocope: 4, IrregularForm: 33, HasAugment: 25,
  QuantityMetathesis: 60, NuMovable: 49, IntervocalicSToH: 29,
  PreverbAugment: 55, Poetic: 53, UncontractedStem: 81, Metathesis: 40,
  ElidedPreverb: 18, IndeclinableForm: 28, RootPreverb: 67, Diminutive: 12,
  Late: 36, Rare: 61, RawPreverb: 62, Early: 17, ShortSubjunctive: 70,
  UnaspiratedPreverb: 78, Reduplication: 65, UncontractedEnding: 80,
  Derivative: 10, AtticReduplication: 5, NoReduplication: 48, NInfix: 50,
  Syncope: 75, Impersonal: 27, NeedsRoughBreathing: 44, NoCircumflex: 46,
  Causal: 6, Intransitive: 30, Tmesis: 77, RawSonant: 63, Prodelision: 57,
  Frequentative: 22, Later: 37, DoubleAugment: 15, DoubleReduplication: 16,
  Desiderative: 11, PresentReduplication: 54, EndsInDigamma: 20,
  GeographicName: 23, DoubledConsonant: 14, IotaIntensive: 31,
  LostAccent: 39, SigmaToCi: 71, ShortEis: 68, ProsToPoti: 58,
  MetaToPeda: 41, ProsToProti: 59, UpoToUpai: 83, ParaToParai: 51,
  UperToUpeir: 82, EnToEni: 21, AlphaPrivative: 2, AlphaCopulative: 1,
  MetricallyLong: 42, DeltaPreverb: 9, TauPreverb: 76, GroupName: 24,
  MixedDialects: 84,
});

const MORPH_FLAG_NAMES = new Map([
  [74, "syllabic-augment"], [7, "compound-only"], [19, "enclitic"],
  [35, "iterative"], [73, "suffix-accent"], [72, "stem-accent"],
  [8, "contracted"], [52, "person-name"], [3, "antepenult-accent"],
  [34, "irregular-superlative"], [32, "irregular-comparative"],
  [47, "no-comparison"], [69, "short-penult"], [38, "long-penult"],
  [64, "recessive-accent"], [0, "accent-optional"], [43, "needs-accent"],
  [66, "rho-eta-iota-alpha"], [45, "not-in-composition"],
  [26, "has-preverb"], [79, "unaugmented"], [13, "dissimilation"],
  [56, "proclitic"], [4, "apocope"], [33, "irregular-form"],
  [25, "has-augment"], [60, "quantity-metathesis"], [49, "nu-movable"],
  [29, "intervocalic-s-to-h"], [55, "preverb-augment"], [53, "poetic"],
  [81, "uncontracted-stem"], [40, "metathesis"], [18, "elided-preverb"],
  [28, "indeclinable-form"], [67, "root-preverb"], [12, "diminutive"],
  [36, "late"], [61, "rare"], [62, "raw-preverb"], [17, "early"],
  [70, "short-subjunctive"], [78, "unaspirated-preverb"],
  [65, "reduplication"], [80, "uncontracted-ending"], [10, "derivative"],
  [5, "attic-reduplication"], [48, "no-reduplication"], [50, "n-infix"],
  [75, "syncope"], [27, "impersonal"], [44, "needs-rough-breathing"],
  [46, "no-circumflex"], [6, "causal"], [30, "intransitive"],
  [77, "tmesis"], [63, "raw-sonant"], [57, "prodelision"],
  [22, "frequentative"], [37, "later"], [15, "double-augment"],
  [16, "double-reduplication"], [11, "desiderative"],
  [54, "present-reduplication"], [20, "ends-in-digamma"],
  [23, "geographic-name"], [14, "doubled-consonant"],
  [31, "iota-intensive"], [39, "lost-accent"], [71, "sigma-to-ci"],
  [68, "short-eis"], [58, "pros-to-poti"], [41, "meta-to-peda"],
  [59, "pros-to-proti"], [83, "upo-to-upai"], [51, "para-to-parai"],
  [82, "uper-to-upeir"], [21, "en-to-eni"], [2, "alpha-privative"],
  [1, "alpha-copulative"], [42, "metrically-long"],
  [9, "delta-preverb"], [76, "tau-preverb"], [24, "group-name"],
  [84, "mixed-dialects"],
]);

export function hasMorpheusMorphFlag(analysis, flag) {
  if (Array.isArray(analysis)) {
    return analysis.some((item) => hasMorpheusMorphFlag(item, flag));
  }
  if (!(analysis.morphFlags instanceof Uint8Array)) {
    const name = typeof flag === "number" ? MORPH_FLAG_NAMES.get(flag) : flag;
    return name !== undefined && analysis.morphFlags.includes(name);
  }
  if (typeof flag !== "number") {
    for (const [code, name] of MORPH_FLAG_NAMES) {
      if (name === flag) return hasMorpheusMorphFlag(analysis, code);
    }
    return false;
  }
  if (!Number.isInteger(flag) || flag < 0) return false;
  const index = Math.floor(flag / 8);
  return index < analysis.morphFlags.length &&
    (analysis.morphFlags[index] & (1 << (flag % 8))) !== 0;
}

const PART_OF_SPEECH_NAMES = [
  [0, "unknown"], [1, "noun"], [2, "verb"], [3, "adjective"],
  [4, "adverb"], [5, "article"], [6, "pronoun"], [7, "numeral"],
  [8, "preposition"], [9, "conjunction"], [10, "particle"],
  [11, "interjection"],
];
const PERSON_NAMES = [[1, "first"], [2, "second"], [3, "third"]];
const NUMBER_NAMES = [[1, "singular"], [2, "dual"], [3, "plural"]];
const GENDER_NAMES = [
  [1, "adverbial"], [2, "feminine"], [4, "masculine"], [8, "neuter"],
];
const CASE_NAMES = [
  [1, "ablative"], [2, "accusative"], [4, "dative"], [8, "genitive"],
  [16, "nominative"], [32, "vocative"],
];
const TENSE_NAMES = [
  [1, "present"], [2, "imperfect"], [3, "future"], [4, "aorist"],
  [5, "perfect"], [6, "pluperfect"], [7, "future-perfect"],
  [8, "past-absolute"],
];
const MOOD_NAMES = [
  [1, "conditional"], [2, "gerundive"], [3, "imperative"],
  [4, "indicative"], [5, "infinitive"], [6, "optative"],
  [7, "participle"], [8, "subjunctive"], [9, "supine"],
];
const VOICE_NAMES = [[1, "active"], [2, "passive"], [4, "middle"]];
const VOICE_EXACT_NAMES = [[6, "medio-passive"], [5, "deponent"]];
const DEGREE_NAMES = [[1, "positive"], [2, "comparative"], [3, "superlative"]];
const DIALECT_NAMES = [
  [1, "aeolic"], [2, "attic"], [4, "doric"], [8, "homeric"],
  [16, "ionic"], [32, "lesbian"], [64, "non-homeric-epic"],
  [128, "paradigm"], [256, "prose"],
];
const DIALECT_NAME_ORDER = [
  "attic", "ionic", "aeolic", "lesbian", "homeric", "doric", "paradigm",
  "non-homeric-epic", "epic", "prose",
];
const REGION_NAMES = [
  [1, "arcadia"], [2, "argolid"], [4, "boeotia"], [8, "cos"],
  [16, "crete"], [32, "cyprus"], [64, "cyrene"], [128, "elis"],
  [256, "heraclea"], [512, "laconia"], [1024, "locris"],
  [2048, "megarid"], [4096, "phocis"], [8192, "rhodes"], [16384, "thera"],
];
const TRUNCATED_FIELD_NAMES = [
  [1 << 0, "raw"], [1 << 1, "workword"], [1 << 2, "lemma"],
  [1 << 3, "preverb"], [1 << 4, "augment"], [1 << 5, "stem"],
  [1 << 6, "suffix"], [1 << 7, "ending"], [1 << 8, "crasis"],
  [1 << 9, "dictionaryForm"], [1 << 10, "englishForm"],
  [1 << 11, "rawPreverb"], [1 << 12, "domains"],
];

function exactName(value, entries) {
  return entries.find(([code]) => code === value)?.[1] ?? null;
}

function maskNames(value, entries, exactEntries = []) {
  const exact = exactName(value, exactEntries);
  if (exact !== null) return [exact];
  return entries.filter(([bit]) => (value & bit) === bit).map(([, name]) => name);
}

function dialectNames(value) {
  let remaining = value;
  const selected = new Set();
  if ((remaining & MorpheusDialect.Epic) === MorpheusDialect.Epic) {
    selected.add("epic");
    remaining &= ~MorpheusDialect.Epic;
  }
  for (const [bit, name] of DIALECT_NAMES) {
    if ((remaining & bit) === bit) selected.add(name);
  }
  return DIALECT_NAME_ORDER.filter((name) => selected.has(name));
}

const MORPH_FLAG_CAPACITY = 11;

function morphFlagNames(bytes) {
  const names = [];
  for (const [code, name] of MORPH_FLAG_NAMES) {
    if (code >> 3 < MORPH_FLAG_CAPACITY && bytes[code >> 3] & (1 << (code & 7))) {
      names.push(name);
    }
  }
  return names;
}

function namedTraits(record) {
  return {
    partOfSpeech: exactName(record.partOfSpeech, PART_OF_SPEECH_NAMES) ?? "unknown",
    dialects: dialectNames(record.dialect),
    geographicRegions: maskNames(record.geographicRegion, REGION_NAMES),
    person: exactName(record.person, PERSON_NAMES),
    grammaticalNumber: exactName(record.number, NUMBER_NAMES),
    genders: maskNames(record.gender, GENDER_NAMES),
    grammaticalCases: maskNames(record.grammaticalCase, CASE_NAMES),
    tense: exactName(record.tense, TENSE_NAMES),
    mood: exactName(record.mood, MOOD_NAMES),
    voices: maskNames(record.voice, VOICE_NAMES, VOICE_EXACT_NAMES),
    degree: exactName(record.degree, DEGREE_NAMES),
  };
}

const TEXTS = [
  "raw", "workword", "lemma", "preverb", "augment", "stem", "suffix",
  "ending", "crasis", "dictionaryForm", "englishForm", "rawPreverb",
  "domains",
];

/** An analysis with names in place of its codes. */
export function nameMorpheusAnalysis(analysis) {
  return {
    ...namedTraits(analysis),
    ...Object.fromEntries(TEXTS.map((field) => [field, analysis[field]])),
    morphFlags: morphFlagNames(analysis.morphFlags),
    truncatedFields: maskNames(analysis.truncatedFields, TRUNCATED_FIELD_NAMES),
  };
}

/** A generated form with names in place of its codes. */
export function nameMorpheusGeneration(generation) {
  const { surface, lemma, morphFlags, truncatedFields } = generation;
  return {
    ...namedTraits(generation),
    surface,
    lemma,
    morphFlags: morphFlagNames(morphFlags),
    truncatedFields: [
      ...truncatedFields & MorpheusTruncatedField.Workword ? ["surface"] : [],
      ...truncatedFields & MorpheusTruncatedField.Lemma ? ["lemma"] : [],
    ],
  };
}

const METER_NAMES = [null, "hexameter", "pentameter", "iambic-trimeter"];
const QUANTITY_NAMES = ["unknown", "short", "long"];
const EVIDENCE_NAMES = [
  "none", "text", "spelling", "accent", "marked", "unmarked", "readings",
  "meter",
];
const WEIGHT_NAMES = ["none", "light", "heavy", "either"];
const SYLLABLE_FLAG_NAMES = [
  "elided", "prodelision", "synizesis", "correption", "hiatus", "closed",
  "stop-and-liquid", "lengthened", "shortened", "verse-end",
];
function codeName(names, value) {
  return value < names.length ? names[value] : String(value);
}

/** A scansion with names in place of its codes, and of those of its syllables. */
export function nameMorpheusScansion(scansion) {
  const { meter, syllables, ...rest } = scansion;
  return {
    meter: meter < METER_NAMES.length ? METER_NAMES[meter] : String(meter),
    ...rest,
    syllables: syllables.map((syllable) => ({
      ...syllable,
      quantity: codeName(QUANTITY_NAMES, syllable.quantity),
      evidence: codeName(EVIDENCE_NAMES, syllable.evidence),
      weight: codeName(WEIGHT_NAMES, syllable.weight),
      flags: SYLLABLE_FLAG_NAMES.filter((_, bit) => (syllable.flags >>> bit) & 1),
    })),
  };
}
