// SPDX-License-Identifier: AGPL-3.0-or-later
// @ts-self-types="./index.d.ts"
//
// JavaScript facade for the libmorpheus WebAssembly module.
//
// The module (dist/morpheus.mjs plus dist/morpheus.wasm) is the complete
// public C API compiled by Emscripten. This file owns the memory discipline
// at the boundary: it marshals Beta Code in, copies fixed-layout result
// structures out, and frees every native object it creates. It runs wherever
// the module runs: browsers, web workers, Node.js, Deno, and Bun.
//
// No linguistic data is bundled. Callers place a compiled stemlib in the
// module's virtual file system, either by mounting a host directory (Node.js)
// or by writing fetched bytes into memory (browsers).

import {
  MORPHEUS_EMSCRIPTEN_VERSION,
  MORPHEUS_NATIVE_ABI_VERSION,
  MORPHEUS_NATIVE_VERSION,
  MORPHEUS_WASM_VERSION,
} from "./internal/version.mjs";

export {
  MORPHEUS_EMSCRIPTEN_VERSION,
  MORPHEUS_NATIVE_ABI_VERSION,
  MORPHEUS_NATIVE_VERSION,
  MORPHEUS_WASM_VERSION,
};

/** ABI version this facade understands. */
export const ABI_VERSION = MORPHEUS_NATIVE_ABI_VERSION;

/** Numeric language selectors accepted by `open()`. */
export const MorpheusLanguage = Object.freeze({
  Greek: 0,
  Latin: 1,
  Italian: 2,
});

/** Status codes returned by the stable ABI. */
export const MorpheusStatus = Object.freeze({
  Ok: 0,
  InvalidArgument: 1,
  AbiMismatch: 2,
  NoMemory: 3,
  InputTooLong: 4,
  OutOfRange: 5,
  InternalError: 6,
  BufferTooSmall: 7,
  StemlibError: 8,
  ResultLimitExceeded: 9,
});

/** Bit flags customizing `analyze()`. Combine with `|` (BigInt). */
export const MorpheusAnalysisOption = Object.freeze({
  StrictCase: 1n << 0n,
  IgnoreAccents: 1n << 1n,
  VerbsOnly: 1n << 2n,
  NoCrasis: 1n << 3n,
  Quick: 1n << 4n,
  HqDictionary: 1n << 5n,
  DialectAeolic: 1n << 16n,
  DialectAttic: 2n << 16n,
  DialectDoric: 4n << 16n,
  DialectHomeric: 8n << 16n,
  DialectIonic: 16n << 16n,
  DialectLesbian: 32n << 16n,
  DialectNonHomericEpic: 64n << 16n,
  DialectParadigm: 128n << 16n,
  DialectEpic: 72n << 16n,
  DialectProse: 256n << 16n,
});
/** @deprecated Use `MorpheusAnalysisOption`, which is the same object. */
export const MorpheusOption = MorpheusAnalysisOption;

/**
 * Flags for the historical text output of `analyzeCompat()`.
 * @deprecated With `analyzeCompat()`: use `analyze()`.
 */
export const MorpheusCompatFlag = Object.freeze({
  BufferAnalyses: 0o10,
  CheckPreverb: 0o20,
  KeepBeta: 0o40,
  ShowFullInfo: 0o100,
  DatabaseFormat: 0o200,
  DatabaseShort: 0o600,
  StrictCase: 0o1000,
  ParseFormat: 0o2000,
  PerseusFormat: 0o4000,
  EndingIndex: 0o10000,
  IgnoreAccents: 0o20000,
  LexiconOutput: 0o40000,
  LemmaCount: 0o200000,
  VerbsOnly: 0o400000,
});

/**
 * Files that `open()` requires under `<root>/<Language>/`. The analyzer also
 * reads `endtables/out/*.out` lazily, by stem class and analysis path;
 * generation reads `<root>/gener.index` for Greek and
 * `<root>/Latin/gener.index` for Latin.
 */
export const REQUIRED_STEMLIB_FILES = Object.freeze({
  common: Object.freeze([
    "rule_files/vowcontr.table",
    "rule_files/conseuph.table",
    "rule_files/stemtypes.table",
    "rule_files/derivtypes.table",
    "rule_files/domainlist.table",
    "rule_files/raw_preverbs.table",
    "steminds/nomind",
    "steminds/nomind.lindex",
    "steminds/vbind",
    "steminds/vbind.lindex",
    "endtables/indices/nendind",
    "endtables/indices/vbendind",
    "derivs/indices/derivind",
  ]),
  greek: Object.freeze(["stemsrc/vbs.cmp.ml", "rule_files/ppasslist.table"]),
  latin: Object.freeze(["stemsrc/vbs.cmp.ml"]),
});

/** Directory name of each language inside a stemlib root. */
export const LANGUAGE_DIRECTORIES = Object.freeze({
  [MorpheusLanguage.Greek]: "Greek",
  [MorpheusLanguage.Latin]: "Latin",
  [MorpheusLanguage.Italian]: "Italian",
});

const TEXT_CAPACITY = 64;
const DOMAIN_CAPACITY = 24;
const MORPH_FLAG_CAPACITY = 11;
/* Minimum sizes of the version-2 structures; the module reports the actual
 * sizes, which may grow in later ABI-compatible releases. */
const MIN_ANALYSIS_SIZE = 852;
const MIN_GENERATION_SIZE = 188;
const GENERATION_OPTIONS_SIZE = 64;
const GENERATION_OPTIONS_VERSION = 1;
const POINTER_SIZE = 4;
const MIN_SCANSION_SIZE = 20;
const MIN_SYLLABLE_SIZE = 44;
const SCANSION_OPTIONS_SIZE = 24;
const SCANSION_OPTIONS_VERSION = 1;
const ELIDED = 1;
const VERSE_END = 1 << 9;
// The signs of scando, without its separators.
const PATTERN_SIGNS = [".", "u", "-", "?"];
const patternSign = (weight, flags) =>
  flags & ELIDED ? ""
    : weight === 3 && flags & VERSE_END ? "x"
    : PATTERN_SIGNS[weight] ?? ".";

/** Meters of `scan()`. */
export const MorpheusMeter = Object.freeze({
  None: 0,
  Hexameter: 1,
  Pentameter: 2,
  IambicTrimeter: 3,
});

/** The quantity of the vowel of a syllable. */
export const MorpheusQuantity = Object.freeze({ Unknown: 0, Short: 1, Long: 2 });

/** What tells the quantity of a vowel. */
export const MorpheusEvidence = Object.freeze({
  None: 0,
  Text: 1,
  Spelling: 2,
  Accent: 3,
  Marked: 4,
  Unmarked: 5,
  Readings: 6,
  Meter: 7,
});

/** The weight of a syllable; `None` for one that is not heard. */
export const MorpheusWeight = Object.freeze({ None: 0, Light: 1, Heavy: 2, Either: 3 });

/** Bit flags of a syllable; combine with `&`. */
export const MorpheusSyllableFlag = Object.freeze({
  Elided: 1 << 0,
  Prodelision: 1 << 1,
  Synizesis: 1 << 2,
  Correption: 1 << 3,
  Hiatus: 1 << 4,
  Closed: 1 << 5,
  StopAndLiquid: 1 << 6,
  Lengthened: 1 << 7,
  Shortened: 1 << 8,
  VerseEnd: 1 << 9,
});

const decoder = new TextDecoder();
const encoder = new TextEncoder();

/** Error carrying the native status code. */
export class MorpheusError extends Error {
  constructor(status, message) {
    super(message);
    this.name = "MorpheusError";
    this.status = status;
  }
}

function statusName(status) {
  for (const [name, value] of Object.entries(MorpheusStatus)) {
    if (value === status) return name;
  }
  return `Status${status}`;
}

function cString(bytes, offset, capacity) {
  const field = bytes.subarray(offset, offset + capacity);
  const terminator = field.indexOf(0);
  return decoder.decode(terminator < 0 ? field : field.subarray(0, terminator));
}

function decodeAnalysis(bytes, truncatedFields) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const numbers = [];
  for (let offset = 0; offset < 48; offset += 4) {
    numbers.push(view.getUint32(offset, true));
  }
  let offset = 48;
  const text = () => {
    const value = cString(bytes, offset, TEXT_CAPACITY);
    offset += TEXT_CAPACITY;
    return value;
  };
  const raw = text();
  const workword = text();
  const lemma = text();
  const preverb = text();
  const augment = text();
  const stem = text();
  const suffix = text();
  const ending = text();
  const crasis = text();
  const dictionaryForm = text();
  const englishForm = text();
  const rawPreverb = text();
  const domains = cString(bytes, offset, DOMAIN_CAPACITY);
  offset += DOMAIN_CAPACITY;
  const morphFlags = bytes.slice(offset, offset + MORPH_FLAG_CAPACITY);
  return {
    structSize: numbers[0],
    partOfSpeech: numbers[1],
    dialect: numbers[2],
    geographicRegion: numbers[3],
    person: numbers[4],
    number: numbers[5],
    gender: numbers[6],
    grammaticalCase: numbers[7],
    tense: numbers[8],
    mood: numbers[9],
    voice: numbers[10],
    degree: numbers[11],
    raw,
    workword,
    lemma,
    preverb,
    augment,
    stem,
    suffix,
    ending,
    crasis,
    dictionaryForm,
    englishForm,
    rawPreverb,
    domains,
    morphFlags,
    truncatedFields,
  };
}

function decodeGeneration(bytes, truncatedFields) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const numbers = [];
  for (let offset = 0; offset < 48; offset += 4) {
    numbers.push(view.getUint32(offset, true));
  }
  const surface = cString(bytes, 48, TEXT_CAPACITY);
  const lemma = cString(bytes, 48 + TEXT_CAPACITY, TEXT_CAPACITY);
  const morphFlagOffset = 48 + 2 * TEXT_CAPACITY;
  return {
    structSize: numbers[0],
    partOfSpeech: numbers[1],
    dialect: numbers[2],
    geographicRegion: numbers[3],
    person: numbers[4],
    number: numbers[5],
    gender: numbers[6],
    grammaticalCase: numbers[7],
    tense: numbers[8],
    mood: numbers[9],
    voice: numbers[10],
    degree: numbers[11],
    surface,
    lemma,
    morphFlags: bytes.slice(morphFlagOffset, morphFlagOffset + MORPH_FLAG_CAPACITY),
    truncatedFields,
  };
}

// A filter is a number of the library; 0, null, and undefined mean none. A
// name, or NaN, would be written as 0 and give every form.
function filterValue(options, name) {
  const value = options[name] ?? 0;
  if (!Number.isInteger(value) || value < 0 || value > 0xffff_ffff) {
    throw new TypeError(`${name} must be one of its numeric values, not ${JSON.stringify(value) ?? typeof value}`);
  }
  return value;
}

function encodeGenerationOptions(options) {
  const resultLimit = options.resultLimit ?? 0;
  if (
    !Number.isSafeInteger(resultLimit) || resultLimit < 0 ||
    resultLimit > 65_536
  ) {
    throw new RangeError("resultLimit must be an integer from 0 to 65536");
  }
  const bytes = new Uint8Array(GENERATION_OPTIONS_SIZE);
  const view = new DataView(bytes.buffer);
  view.setUint32(0, GENERATION_OPTIONS_VERSION, true);
  view.setUint32(4, GENERATION_OPTIONS_SIZE, true);
  view.setBigUint64(8, BigInt(resultLimit), true);
  view.setUint32(
    16,
    (options.excludeDuals ? 1 : 0) | (options.excludePreverbVariants ? 2 : 0) |
      (options.exhaustive ? 4 : 0),
    true,
  );
  view.setUint32(20, filterValue(options, "partOfSpeech"), true);
  view.setUint32(24, filterValue(options, "dialect"), true);
  view.setUint32(28, filterValue(options, "geographicRegion"), true);
  view.setUint32(32, filterValue(options, "person"), true);
  view.setUint32(36, filterValue(options, "number"), true);
  view.setUint32(40, filterValue(options, "gender"), true);
  view.setUint32(44, filterValue(options, "grammaticalCase"), true);
  view.setUint32(48, filterValue(options, "tense"), true);
  view.setUint32(52, filterValue(options, "mood"), true);
  view.setUint32(56, filterValue(options, "voice"), true);
  view.setUint32(60, filterValue(options, "degree"), true);
  return bytes;
}

function encodeScansionOptions(options) {
  const resultLimit = options.resultLimit ?? 0;
  if (!Number.isSafeInteger(resultLimit) || resultLimit < 0 || resultLimit > 16) {
    throw new RangeError("resultLimit must be an integer from 0 to 16");
  }
  const meter = options.meter ?? MorpheusMeter.None;
  if (!Object.values(MorpheusMeter).includes(meter)) {
    throw new TypeError(`meter must be one of MorpheusMeter, not ${JSON.stringify(meter) ?? typeof meter}`);
  }
  const bytes = new Uint8Array(SCANSION_OPTIONS_SIZE);
  const view = new DataView(bytes.buffer);
  view.setUint32(0, SCANSION_OPTIONS_VERSION, true);
  view.setUint32(4, SCANSION_OPTIONS_SIZE, true);
  view.setUint32(8, meter, true);
  view.setUint32(12, options.spellingOnly ? 1 : 0, true);
  view.setBigUint64(16, BigInt(resultLimit), true);
  return bytes;
}

function encodeInput(text, label) {
  if (typeof text !== "string") throw new TypeError(`${label} must be a string`);
  const bytes = encoder.encode(text);
  if (bytes.includes(0)) {
    throw new MorpheusError(
      MorpheusStatus.InvalidArgument,
      `${label} must not contain NUL`,
    );
  }
  return bytes;
}

function normalizeAnalyzeOptions(options) {
  if (options === undefined) return 0n;
  if (typeof options === "bigint" || typeof options === "number") {
    const flags = BigInt(options);
    if (flags !== BigInt.asUintN(64, flags)) {
      throw new RangeError("analyze options exceed uint64");
    }
    return flags;
  }
  if (typeof options !== "object" || options === null) {
    throw new TypeError("analyze options must be a bigint, number, or object");
  }
  let flags = 0n;
  if (options.strictCase) flags |= MorpheusAnalysisOption.StrictCase;
  if (options.ignoreAccents) flags |= MorpheusAnalysisOption.IgnoreAccents;
  if (options.verbsOnly) flags |= MorpheusAnalysisOption.VerbsOnly;
  if (options.noCrasis) flags |= MorpheusAnalysisOption.NoCrasis;
  if (options.quick) flags |= MorpheusAnalysisOption.Quick;
  if (options.hqDictionary) flags |= MorpheusAnalysisOption.HqDictionary;
  for (const dialect of options.dialects ?? []) {
    const flag = MorpheusAnalysisOption[`Dialect${dialect}`];
    if (flag === undefined) throw new RangeError(`unknown dialect: ${dialect}`);
    flags |= flag;
  }
  return flags;
}

/** The path of a stemlib file, which must stay under the stemlib's root. */
function stemlibPath(path) {
  const text = String(path);
  if (/[\\\0]/.test(text) || text.split("/").includes("..")) {
    throw new Error(`unsafe stemlib path: ${text}`);
  }
  return text;
}

/** Scoped native allocations released together. */
class Arena {
  #module;
  #pointers = [];
  constructor(module) {
    this.#module = module;
  }
  alloc(size) {
    const pointer = this.#module._malloc(Math.max(size, 1));
    if (!pointer) throw new MorpheusError(MorpheusStatus.NoMemory, "out of memory");
    this.#pointers.push(pointer);
    return pointer;
  }
  bytes(source) {
    const pointer = this.alloc(source.length);
    this.#module.HEAPU8.set(source, pointer);
    return pointer;
  }
  release() {
    for (const pointer of this.#pointers) this.#module._free(pointer);
    this.#pointers.length = 0;
  }
}

function withArena(module, body) {
  const arena = new Arena(module);
  try {
    return body(arena);
  } finally {
    arena.release();
  }
}

/** One opened stemlib and language, owning a native context. */
export class MorpheusContext {
  #library;
  #module;
  #pointer;
  #language;

  /** @internal */
  constructor(library, module, pointer, language) {
    this.#library = library;
    this.#module = module;
    this.#pointer = pointer;
    this.#language = language;
  }

  /** Numeric language of this context. */
  get language() {
    return this.#language;
  }

  /** Whether `close()` has run. */
  get closed() {
    return this.#pointer === 0;
  }

  #require() {
    if (!this.#pointer) throw new MorpheusError(MorpheusStatus.InvalidArgument, "context is closed");
    return this.#pointer;
  }

  /**
   * Analyze one Beta Code form. `options` is a BigInt mask of
   * `MorpheusAnalysisOption`, or an object with camel-cased option names and a
   * `dialects` array of `MorpheusAnalysisOption` dialect suffixes.
   */
  analyze(betaCode, options) {
    const context = this.#require();
    const module = this.#module;
    const input = encodeInput(betaCode, "betaCode");
    const flags = normalizeAnalyzeOptions(options);
    return withArena(module, (arena) => {
      const inputPointer = arena.bytes(input);
      const resultSlot = arena.alloc(POINTER_SIZE);
      module.setValue(resultSlot, 0, "i32");
      const status = module._morpheus_analyze(
        context,
        inputPointer,
        input.length,
        flags,
        resultSlot,
      );
      this.#library._check(status, "analysis failed");
      const result = module.getValue(resultSlot, "i32");
      try {
        const count = module._morpheus_result_count(result);
        const size = this.#library.analysisSize;
        const buffer = arena.alloc(size);
        const fieldsSlot = arena.alloc(4);
        const analyses = [];
        for (let index = 0; index < count; index++) {
          this.#library._check(
            module._morpheus_result_copy(result, index, buffer, size),
            "result copy failed",
          );
          this.#library._check(
            module._morpheus_result_truncated_fields(result, index, fieldsSlot),
            "truncation query failed",
          );
          const bytes = module.HEAPU8.slice(buffer, buffer + size);
          analyses.push(decodeAnalysis(bytes, module.getValue(fieldsSlot, "i32") >>> 0));
        }
        return analyses;
      } finally {
        module._morpheus_result_free(result);
      }
    });
  }

  /**
   * Run the historical text analyzer (`cruncher` output). Returns the text
   * together with the engine's analysis and lemma counts.
   * @deprecated Use `analyze()`. It will not be in the version of the package for ABI 3.
   */
  analyzeCompat(betaCode, flags = MorpheusCompatFlag.PerseusFormat | MorpheusCompatFlag.StrictCase) {
    const context = this.#require();
    const module = this.#module;
    const input = encodeInput(betaCode, "betaCode");
    if (!Number.isInteger(flags) || flags !== (flags | 0) && flags !== flags >>> 0) {
      throw new RangeError(`flags must be a mask of MorpheusCompatFlag, not ${String(flags)}`);
    }
    return withArena(module, (arena) => {
      const inputPointer = arena.bytes(input);
      const outputSlot = arena.alloc(POINTER_SIZE);
      module.setValue(outputSlot, 0, "i32");
      const status = module._morpheus_compat_analyze(
        context,
        inputPointer,
        input.length,
        flags >>> 0,
        outputSlot,
      );
      this.#library._check(status, "compat analysis failed");
      const output = module.getValue(outputSlot, "i32");
      try {
        const data = module._morpheus_compat_output_data(output);
        const length = module._morpheus_compat_output_length(output);
        return {
          text: decoder.decode(module.HEAPU8.subarray(data, data + length)),
          analysisCount: module._morpheus_compat_output_analysis_count(output),
          lemmaCount: module._morpheus_compat_output_lemma_count(output),
        };
      } finally {
        module._morpheus_compat_output_free(output);
      }
    });
  }

  /**
   * Generate the forms of one Greek (Beta Code) or Latin lemma
   * (experimental). Requires `<root>/gener.index` for Greek and
   * `<root>/Latin/gener.index` for Latin.
   */
  generate(lemma, options = {}) {
    const context = this.#require();
    const module = this.#module;
    const input = encodeInput(lemma, "lemma");
    const encodedOptions = encodeGenerationOptions(options);
    return withArena(module, (arena) => {
      const inputPointer = arena.bytes(input);
      const optionsPointer = arena.bytes(encodedOptions);
      const resultSlot = arena.alloc(POINTER_SIZE);
      module.setValue(resultSlot, 0, "i32");
      const status = module._morpheus_generate(
        context,
        inputPointer,
        input.length,
        optionsPointer,
        resultSlot,
      );
      this.#library._check(status, "generation failed");
      const result = module.getValue(resultSlot, "i32");
      try {
        const count = module._morpheus_generation_result_count(result);
        const size = this.#library.generationSize;
        const buffer = arena.alloc(size);
        const fieldsSlot = arena.alloc(4);
        const generations = [];
        for (let index = 0; index < count; index++) {
          this.#library._check(
            module._morpheus_generation_result_copy(result, index, buffer, size),
            "generation copy failed",
          );
          this.#library._check(
            module._morpheus_generation_result_truncated_fields(result, index, fieldsSlot),
            "truncation query failed",
          );
          const bytes = module.HEAPU8.slice(buffer, buffer + size);
          generations.push(decodeGeneration(bytes, module.getValue(fieldsSlot, "i32") >>> 0));
        }
        // The count of source records the engine skipped travels with the
        // array as a read-only, non-enumerable property.
        return Object.defineProperty(generations, "skippedRecords", {
          value: module._morpheus_generation_result_skipped_records(result) >>> 0,
          enumerable: false,
          writable: false,
          configurable: false,
        });
      } finally {
        module._morpheus_generation_result_free(result);
      }
    });
  }

  /**
   * Scan a text, Beta Code for Greek and ASCII for Latin (experimental).
   * Without a meter, it may be verse or prose, and there is one scansion. With
   * one, it is one verse: the scansions that fit come the likeliest first, and
   * none when the words do not fit. Values are the numeric codes of the C ABI.
   */
  scan(text, options = {}) {
    const context = this.#require();
    const module = this.#module;
    if (typeof module._morpheus_scan !== "function") {
      throw new MorpheusError(MorpheusStatus.InvalidArgument, "this module cannot scan");
    }
    const input = encodeInput(text, "text");
    const encodedOptions = encodeScansionOptions(options);
    return withArena(module, (arena) => {
      const inputPointer = arena.bytes(input);
      const optionsPointer = arena.bytes(encodedOptions);
      const resultSlot = arena.alloc(POINTER_SIZE);
      module.setValue(resultSlot, 0, "i32");
      this.#library._check(
        module._morpheus_scan(context, inputPointer, input.length, optionsPointer, resultSlot),
        "scansion failed",
      );
      const result = module.getValue(resultSlot, "i32");
      try {
        const scansionSize = module._morpheus_scansion_size();
        const syllableSize = module._morpheus_syllable_size();
        if (scansionSize < MIN_SCANSION_SIZE || syllableSize < MIN_SYLLABLE_SIZE) {
          throw new MorpheusError(MorpheusStatus.AbiMismatch, "unexpected scansion layout");
        }
        const summary = arena.alloc(scansionSize);
        const buffer = arena.alloc(syllableSize);
        const scansions = [];
        const count = module._morpheus_scansion_result_count(result);
        for (let index = 0; index < count; index++) {
          this.#library._check(
            module._morpheus_scansion_result_copy(result, index, summary, scansionSize),
            "scansion copy failed",
          );
          const head = new DataView(module.HEAPU8.slice(summary, summary + scansionSize).buffer);
          const syllables = [];
          let pattern = "";
          for (let at = 0; at < head.getUint32(12, true); at++) {
            this.#library._check(
              module._morpheus_scansion_result_copy_syllable(result, index, at, buffer, syllableSize),
              "syllable copy failed",
            );
            const view = new DataView(module.HEAPU8.slice(buffer, buffer + syllableSize).buffer);
            const field = (number) => view.getUint32(number * 4, true);
            const syllable = {
              word: field(1),
              wordOffset: field(2),
              wordLength: field(3),
              offset: field(4),
              length: field(5),
              text: text.slice(field(4), field(4) + field(5)),
              quantity: field(6),
              evidence: field(7),
              weight: field(8),
              foot: field(9),
              flags: field(10),
            };
            pattern += patternSign(syllable.weight, syllable.flags);
            syllables.push(syllable);
          }
          scansions.push({
            meter: head.getUint32(4, true),
            penalty: head.getUint32(8, true),
            wordCount: head.getUint32(16, true),
            pattern,
            syllables,
          });
        }
        return scansions;
      } finally {
        module._morpheus_scansion_result_free(result);
      }
    });
  }

  /** Release the native context. Safe to call more than once. */
  close() {
    if (!this.#pointer) return;
    this.#module._morpheus_close(this.#pointer);
    this.#pointer = 0;
    this.#library._forget(this);
  }

}

if (typeof Symbol.dispose === "symbol") {
  MorpheusContext.prototype[Symbol.dispose] = function dispose() {
    this.close();
  };
}

/** One instantiated WebAssembly module and its virtual file system. */
export class Morpheus {
  #module;
  #contexts = new Set();

  /** @internal */
  constructor(module) {
    this.#module = module;
    const abi = module._morpheus_abi_version();
    if (abi !== ABI_VERSION) {
      throw new MorpheusError(
        MorpheusStatus.AbiMismatch,
        `module implements ABI ${abi}, this facade expects ${ABI_VERSION}`,
      );
    }
    this.analysisSize = module._morpheus_analysis_size();
    this.generationSize = module._morpheus_generation_size();
    if (this.analysisSize < MIN_ANALYSIS_SIZE) {
      throw new MorpheusError(MorpheusStatus.AbiMismatch, "unexpected morpheus_analysis layout");
    }
    if (this.generationSize < MIN_GENERATION_SIZE) {
      throw new MorpheusError(MorpheusStatus.AbiMismatch, "unexpected morpheus_generation layout");
    }
  }

  /** Native size of morpheus_analysis in bytes. */
  analysisSize;
  /** Native size of morpheus_generation in bytes. */
  generationSize;

  /** The Emscripten module, for direct `FS` access. */
  get module() {
    return this.#module;
  }

  /** The Emscripten virtual file system. */
  get fs() {
    return this.#module.FS;
  }

  /** libmorpheus release that produced the module. */
  get version() {
    return this.#module.UTF8ToString(this.#module._morpheus_wasm_module_version());
  }

  /** ABI version implemented by the module. */
  get abiVersion() {
    return this.#module._morpheus_abi_version();
  }

  /** Human-readable description of a status code. */
  statusMessage(status) {
    return this.#module.UTF8ToString(this.#module._morpheus_status_message(status));
  }

  /** @internal */
  _check(status, context) {
    if (status === MorpheusStatus.Ok) return;
    throw new MorpheusError(status, `${context}: ${this.statusMessage(status)} (${statusName(status)})`);
  }

  /** @internal */
  _forget(context) {
    this.#contexts.delete(context);
  }

  #ensureDirectory(path) {
    const FS = this.#module.FS;
    let current = "";
    for (const part of path.split("/").filter(Boolean)) {
      current += "/" + part;
      if (!FS.analyzePath(current).exists) FS.mkdir(current);
    }
  }

  /**
   * Mount a host directory into the virtual file system (Node.js, Deno and
   * Bun only). Returns the mount point to pass to `open()`.
   */
  mountDirectory(hostPath, mountPoint = "/stemlib") {
    const FS = this.#module.FS;
    const NODEFS = FS.filesystems?.NODEFS;
    if (!NODEFS) {
      throw new Error("NODEFS is unavailable in this environment; use writeStemlib()");
    }
    try {
      this.#ensureDirectory(mountPoint);
      FS.mount(NODEFS, { root: hostPath }, mountPoint);
    } catch (error) {
      // Emscripten throws an ErrnoError without a message
      const ENOENT = 44;
      const EBUSY = 10;
      const reason = error?.errno === ENOENT
        ? "no such directory"
        : error?.errno === EBUSY
        ? "something is already mounted there"
        : error?.message ?? `errno ${error?.errno}`;
      throw new MorpheusError(
        MorpheusStatus.StemlibError,
        `mounting ${hostPath} at ${mountPoint} failed: ${reason}`,
      );
    }
    return mountPoint;
  }

  /**
   * Place stemlib files in the in-memory file system. `entries` maps paths
   * relative to `root` (for example `Latin/steminds/nomind`) to bytes.
   * Returns `root` to pass to `open()`.
   *
   * The bytes are adopted, not copied: the file system keeps each
   * `Uint8Array` (or a view of each `ArrayBuffer`) as the file's contents,
   * so the caller must not modify them afterwards. The module only reads
   * them; a later write to the same path replaces the array rather than
   * writing into it. Copy first (`new Uint8Array(bytes)`) to keep a buffer
   * for reuse.
   */
  writeStemlib(entries, root = "/stemlib") {
    const FS = this.#module.FS;
    const iterable = typeof entries?.[Symbol.iterator] === "function"
      ? entries
      : Object.entries(entries);
    const directories = new Set();
    for (const [relativePath, data] of iterable) {
      const fullPath = `${root}/${stemlibPath(relativePath)}`.replace(/\/+/g, "/");
      const directory = fullPath.slice(0, fullPath.lastIndexOf("/"));
      if (!directories.has(directory)) {
        this.#ensureDirectory(directory);
        directories.add(directory);
      }
      const bytes = data instanceof Uint8Array
        ? data
        : data instanceof ArrayBuffer
        ? new Uint8Array(data)
        : typeof data === "string"
        ? encoder.encode(data)
        : null;
      if (!bytes) throw new TypeError(`unsupported data for ${relativePath}`);
      // MEMFS keeps `bytes` itself; the copy into the module's heap happens
      // at each read, as it would after a copy here.
      FS.writeFile(fullPath, bytes, { canOwn: true });
    }
    return root;
  }

  /**
   * Fetch stemlib files over HTTP into the in-memory file system. `paths`
   * are relative to both `baseUrl` and `root`; pass the directory listing or
   * manifest of the served stemlib. The fetched bytes are adopted as in
   * `writeStemlib()`. Returns `root` to pass to `open()`.
   */
  async fetchStemlib(baseUrl, paths, { root = "/stemlib", fetch: fetcher = globalThis.fetch, concurrency = 8 } = {}) {
    if (typeof fetcher !== "function") throw new Error("fetch is unavailable; pass options.fetch");
    // In a page or a worker, a relative address starts from its own.
    const base = new URL(baseUrl, globalThis.location?.href);
    base.search = "";
    base.hash = "";
    if (!base.pathname.endsWith("/")) base.pathname += "/";
    const queue = [...paths];
    const entries = [];
    const worker = async () => {
      while (queue.length) {
        const relativePath = queue.shift();
        const address = new URL(stemlibPath(relativePath), base);
        // An absolute address, or one from the root of the site.
        if (!address.href.startsWith(base.href)) {
          throw new Error(`unsafe stemlib path: ${relativePath}`);
        }
        const response = await fetcher(address);
        if (!response.ok) {
          throw new MorpheusError(
            MorpheusStatus.StemlibError,
            `fetching ${relativePath} failed with HTTP ${response.status}`,
          );
        }
        entries.push([relativePath, new Uint8Array(await response.arrayBuffer())]);
      }
    };
    await Promise.all(Array.from({ length: Math.max(1, concurrency) }, worker));
    return this.writeStemlib(entries, root);
  }

  /** Relative paths `open()` validates for a language. */
  static requiredFiles(language) {
    const directory = LANGUAGE_DIRECTORIES[language];
    if (!directory) throw new RangeError(`unknown language: ${language}`);
    const files = [...REQUIRED_STEMLIB_FILES.common];
    if (language === MorpheusLanguage.Greek) files.push(...REQUIRED_STEMLIB_FILES.greek);
    if (language === MorpheusLanguage.Latin) files.push(...REQUIRED_STEMLIB_FILES.latin);
    return files.map((file) => `${directory}/${file}`);
  }

  /** Create a context for `language` over the stemlib at `stemlib` (a virtual path). */
  open({ stemlib = "/stemlib", language }) {
    if (!Object.values(MorpheusLanguage).includes(language)) {
      throw new RangeError(`unknown language: ${language}`);
    }
    const module = this.#module;
    const path = encodeInput(stemlib, "stemlib");
    return withArena(module, (arena) => {
      const pathPointer = arena.bytes(path);
      const contextSlot = arena.alloc(POINTER_SIZE);
      module.setValue(contextSlot, 0, "i32");
      const status = module._morpheus_open_path(
        ABI_VERSION,
        pathPointer,
        path.length,
        language,
        contextSlot,
      );
      this._check(status, `opening ${stemlib} for ${LANGUAGE_DIRECTORIES[language]} failed`);
      const context = new MorpheusContext(this, module, module.getValue(contextSlot, "i32"), language);
      this.#contexts.add(context);
      return context;
    });
  }

  /** Close every context created by this instance. */
  closeAll() {
    for (const context of [...this.#contexts]) context.close();
  }
}

/**
 * Compile `morpheus.wasm` next to a remotely served `morpheus.mjs`. The
 * Emscripten loader locates the `.wasm` through `node:fs` on Node-like
 * runtimes and through `fetch` elsewhere; a module served from a registry
 * (JSR's `https://jsr.io/...`) to Node.js, Deno or Bun falls between the two,
 * so the facade fetches and compiles it itself.
 */
async function compileRemoteModule(wasmUrl) {
  if (typeof fetch !== "function") {
    throw new Error(`fetch is unavailable to load ${wasmUrl.href}`);
  }
  const response = await fetch(wasmUrl);
  if (!response.ok) {
    throw new MorpheusError(
      MorpheusStatus.InternalError,
      `fetching ${wasmUrl.href} failed with HTTP ${response.status}`,
    );
  }
  if (
    typeof WebAssembly.compileStreaming === "function" &&
    response.headers.get("content-type")?.split(";")[0].trim() === "application/wasm"
  ) {
    return await WebAssembly.compileStreaming(response);
  }
  return await WebAssembly.compile(await response.arrayBuffer());
}

/**
 * Match the import object the Emscripten loader built against the import
 * module names the compiled module actually declares. Registries that treat
 * `.wasm` files as ES modules (JSR) rewrite those names into relative
 * specifiers on publish, so a module served from there imports `./env`
 * where the loader supplies `env`. Names the loader already provides are
 * passed through unchanged.
 */
function alignImports(wasmModule, imports) {
  const aligned = { ...imports };
  for (const { module: name } of WebAssembly.Module.imports(wasmModule)) {
    if (name in aligned) continue;
    const plain = name.replace(/^(\.\.?\/)+/, "");
    if (plain in imports) aligned[name] = imports[plain];
  }
  return aligned;
}

/**
 * Instantiate the module. By default the factory is imported from
 * `./dist/morpheus.mjs` next to this file; pass `moduleUrl` or an already
 * imported `factory` to load it from elsewhere. When the module URL is not a
 * `file:` URL (a package served from JSR, say), the facade fetches and
 * compiles `morpheus.wasm` itself. `wasmModule` supplies an already compiled
 * `WebAssembly.Module` (a Cloudflare Workers `.wasm` import, or one compiled
 * once and shared with a worker pool) so the loader neither fetches nor
 * compiles `morpheus.wasm`. `moduleOptions` reaches the Emscripten factory
 * (for example `locateFile` or `wasmBinary`).
 */
export async function createMorpheus(
  { factory, moduleUrl, wasmModule, moduleOptions = {} } = {},
) {
  let create = factory;
  if (!create) {
    // The literal specifiers keep the default files analyzable by bundlers,
    // which may rename each of them, and by JSR's publish-time rewriting; an
    // explicit moduleUrl is loaded as an absolute URL, which JSR reports as
    // unanalyzable and leaves as is, and which bundlers must leave too.
    const byDefault = moduleUrl === undefined || moduleUrl === null;
    const imported = byDefault
      ? await import("./dist/morpheus.mjs")
      : await import(/* webpackIgnore: true */ /* @vite-ignore */ new URL(moduleUrl).href);
    create = imported.default;
    // Only where it is needed: nothing is beside a blob: or a data: module.
    if (!wasmModule && !moduleOptions.wasmBinary) {
      const wasmUrl = byDefault
        ? new URL("./dist/morpheus.wasm", import.meta.url)
        : new URL("./morpheus.wasm", moduleUrl);
      if (wasmUrl.protocol !== "file:") wasmModule = await compileRemoteModule(wasmUrl);
    }
  }
  if (typeof create !== "function") {
    throw new TypeError("the module factory must be the default export of morpheus.mjs");
  }
  const options = { noInitialRun: true, ...moduleOptions };
  // The factory waits for the instance, and never hears of a failure.
  let instantiation;
  if (wasmModule) {
    if (!(wasmModule instanceof WebAssembly.Module)) {
      throw new TypeError("wasmModule must be a WebAssembly.Module");
    }
    instantiation = new Promise((_, reject) => {
      options.instantiateWasm = (imports, receive) => {
        WebAssembly.instantiate(wasmModule, alignImports(wasmModule, imports))
          .then((instance) => receive(instance, wasmModule))
          .catch(reject);
        return {};
      };
    });
  }
  const module = await (instantiation
    ? Promise.race([create(options), instantiation])
    : create(options));
  return new Morpheus(module);
}

export default createMorpheus;
