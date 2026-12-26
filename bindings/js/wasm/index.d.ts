// SPDX-License-Identifier: AGPL-3.0-or-later

/** Version of the WebAssembly binding and of its npm and JSR packages. */
export const MORPHEUS_WASM_VERSION: string;
/** libmorpheus release compiled into the packaged module. */
export const MORPHEUS_NATIVE_VERSION: string;
/** C ABI implemented by the packaged module. */
export const MORPHEUS_NATIVE_ABI_VERSION: 2;
/** Emscripten release that reproduces the packaged module. */
export const MORPHEUS_EMSCRIPTEN_VERSION: string;

/** ABI version this facade understands. */
export const ABI_VERSION: 2;

export const MorpheusLanguage: Readonly<{ Greek: 0; Latin: 1; Italian: 2 }>;
export type MorpheusLanguage = typeof MorpheusLanguage[keyof typeof MorpheusLanguage];

export const MorpheusStatus: Readonly<{
  Ok: 0;
  InvalidArgument: 1;
  AbiMismatch: 2;
  NoMemory: 3;
  InputTooLong: 4;
  OutOfRange: 5;
  InternalError: 6;
  BufferTooSmall: 7;
  StemlibError: 8;
  ResultLimitExceeded: 9;
}>;
export type MorpheusStatus = typeof MorpheusStatus[keyof typeof MorpheusStatus];

/** Bit flags customizing `analyze()`; combine with `|`. */
export const MorpheusAnalysisOption: Readonly<{
  StrictCase: bigint;
  IgnoreAccents: bigint;
  VerbsOnly: bigint;
  NoCrasis: bigint;
  Quick: bigint;
  HqDictionary: bigint;
  DialectAeolic: bigint;
  DialectAttic: bigint;
  DialectDoric: bigint;
  DialectHomeric: bigint;
  DialectIonic: bigint;
  DialectLesbian: bigint;
  DialectNonHomericEpic: bigint;
  DialectParadigm: bigint;
  DialectEpic: bigint;
  DialectProse: bigint;
}>;
/** @deprecated Use `MorpheusAnalysisOption`, which is the same object. */
export const MorpheusOption: typeof MorpheusAnalysisOption;

export type MorpheusDialectOption =
  | "Aeolic"
  | "Attic"
  | "Doric"
  | "Homeric"
  | "Ionic"
  | "Lesbian"
  | "NonHomericEpic"
  | "Paradigm"
  | "Epic"
  | "Prose";

/** Named form of the analysis options. Each one defaults to `false`. */
export interface MorpheusAnalyzeOptions {
  /** Require the capitalization given, instead of also trying a capitalized word in lowercase. */
  strictCase?: boolean;
  ignoreAccents?: boolean;
  verbsOnly?: boolean;
  noCrasis?: boolean;
  quick?: boolean;
  hqDictionary?: boolean;
  dialects?: readonly MorpheusDialectOption[];
}

/**
 * Flags for the historical text output of `analyzeCompat()`.
 * @deprecated With `analyzeCompat()`: use `analyze()`.
 */
export const MorpheusCompatFlag: Readonly<{
  BufferAnalyses: number;
  CheckPreverb: number;
  KeepBeta: number;
  ShowFullInfo: number;
  DatabaseFormat: number;
  DatabaseShort: number;
  StrictCase: number;
  ParseFormat: number;
  PerseusFormat: number;
  EndingIndex: number;
  IgnoreAccents: number;
  LexiconOutput: number;
  LemmaCount: number;
  VerbsOnly: number;
}>;

export const REQUIRED_STEMLIB_FILES: Readonly<{
  common: readonly string[];
  greek: readonly string[];
  latin: readonly string[];
}>;

export const LANGUAGE_DIRECTORIES: Readonly<Record<MorpheusLanguage, string>>;

/** One structured analysis with the numeric codes of the C ABI. */
export interface MorpheusRawAnalysis {
  readonly structSize: number;
  readonly partOfSpeech: number;
  readonly dialect: number;
  readonly geographicRegion: number;
  readonly person: number;
  readonly number: number;
  readonly gender: number;
  readonly grammaticalCase: number;
  readonly tense: number;
  readonly mood: number;
  readonly voice: number;
  readonly degree: number;
  readonly raw: string;
  readonly workword: string;
  readonly lemma: string;
  readonly preverb: string;
  readonly augment: string;
  readonly stem: string;
  readonly suffix: string;
  readonly ending: string;
  readonly crasis: string;
  readonly dictionaryForm: string;
  readonly englishForm: string;
  readonly rawPreverb: string;
  readonly domains: string;
  /** Bit set of the 85 morph flags, least significant bit first. */
  readonly morphFlags: Uint8Array;
  /** Bit mask of `MORPHEUS_TRUNCATED_*` text fields. */
  readonly truncatedFields: number;
}

/** One generated form with the numeric codes of the C ABI. */
export interface MorpheusRawGeneration {
  readonly structSize: number;
  readonly partOfSpeech: number;
  readonly dialect: number;
  readonly geographicRegion: number;
  readonly person: number;
  readonly number: number;
  readonly gender: number;
  readonly grammaticalCase: number;
  readonly tense: number;
  readonly mood: number;
  readonly voice: number;
  readonly degree: number;
  readonly surface: string;
  readonly lemma: string;
  readonly morphFlags: Uint8Array;
  readonly truncatedFields: number;
}

/** Filters for `generate()`; zero or omitted traits match everything. */
export interface MorpheusGenerationOptions {
  resultLimit?: number;
  excludeDuals?: boolean;
  /** Leaves out a compound verb's preverb variants (apocope, psilosis...). */
  excludePreverbVariants?: boolean;
  /**
   * Returns all that analysis recognizes of a Greek lemma, many forms that no
   * Greek wrote among them: to invert analysis, not to show a paradigm.
   */
  exhaustive?: boolean;
  partOfSpeech?: number;
  dialect?: number;
  geographicRegion?: number;
  person?: number;
  number?: number;
  gender?: number;
  grammaticalCase?: number;
  tense?: number;
  mood?: number;
  voice?: number;
  degree?: number;
}

/** @deprecated With `analyzeCompat()`: use `analyze()`. */
export interface MorpheusCompatOutput {
  readonly text: string;
  readonly analysisCount: number;
  readonly lemmaCount: number;
}

export class MorpheusError extends Error {
  readonly status: MorpheusStatus | number;
  constructor(status: number, message: string);
}

/**
 * The records of one generation request. `skippedRecords` counts the lemma's
 * source records that the engine could not generate and skipped (records,
 * not forms, independent of the filters); a nonzero count with no records
 * means that every record of a known lemma failed.
 */
export type MorpheusGenerations = MorpheusRawGeneration[] & {
  readonly skippedRecords: number;
};

export const MorpheusMeter: Readonly<{ None: 0; Hexameter: 1; Pentameter: 2; IambicTrimeter: 3 }>;
export type MorpheusMeter = typeof MorpheusMeter[keyof typeof MorpheusMeter];
export const MorpheusQuantity: Readonly<{ Unknown: 0; Short: 1; Long: 2 }>;
export const MorpheusEvidence: Readonly<{
  None: 0;
  Text: 1;
  Spelling: 2;
  Accent: 3;
  Marked: 4;
  Unmarked: 5;
  Readings: 6;
  Meter: 7;
}>;
export const MorpheusWeight: Readonly<{ None: 0; Light: 1; Heavy: 2; Either: 3 }>;
export const MorpheusSyllableFlag: Readonly<{
  Elided: 1;
  Prodelision: 2;
  Synizesis: 4;
  Correption: 8;
  Hiatus: 16;
  Closed: 32;
  StopAndLiquid: 64;
  Lengthened: 128;
  Shortened: 256;
  VerseEnd: 512;
}>;

/**
 * Options of `scan()` (experimental). Without a meter, the text may be verse
 * or prose, and there is one scansion. With one, the text is one verse, and
 * there are as many scansions as fit, up to `resultLimit` (0 for 4, at most 16).
 */
export interface MorpheusScansionOptions {
  meter?: MorpheusMeter;
  resultLimit?: number;
  /** Judges without analyzing the words. */
  spellingOnly?: boolean;
}

/**
 * One syllable of a scansion, with the numeric codes of the C ABI. `word`
 * counts the words of the text from 0, those without a vowel too; offsets and
 * lengths are those of the text, which is ASCII. `foot` counts from 1, the
 * metron of a trimeter; it is 0 without a meter, and for a syllable that is
 * not heard.
 */
export interface MorpheusSyllable {
  readonly word: number;
  readonly wordOffset: number;
  readonly wordLength: number;
  readonly offset: number;
  readonly length: number;
  /** The vowel or vowels of the syllable, with their marks. */
  readonly text: string;
  /** A value of `MorpheusQuantity`. */
  readonly quantity: number;
  /** A value of `MorpheusEvidence`. */
  readonly evidence: number;
  /** A value of `MorpheusWeight`. */
  readonly weight: number;
  readonly foot: number;
  /** A mask of `MorpheusSyllableFlag`. */
  readonly flags: number;
}

/**
 * One way to scan a text. `pattern` writes its weights, the syllables that
 * are not heard left out: `-` heavy, `u` light, `?` either, `x` the last
 * syllable of a verse. `penalty` is 0 without a meter.
 */
export interface MorpheusScansion {
  /** A value of `MorpheusMeter`. */
  readonly meter: MorpheusMeter;
  readonly penalty: number;
  readonly wordCount: number;
  readonly pattern: string;
  readonly syllables: readonly MorpheusSyllable[];
}

export class MorpheusContext {
  readonly language: MorpheusLanguage;
  readonly closed: boolean;
  analyze(betaCode: string, options?: bigint | number | MorpheusAnalyzeOptions): MorpheusRawAnalysis[];
  /** @deprecated Use `analyze()`. It will not be in the version of the package for ABI 3. */
  analyzeCompat(betaCode: string, flags?: number): MorpheusCompatOutput;
  generate(lemma: string, options?: MorpheusGenerationOptions): MorpheusGenerations;
  scan(text: string, options?: MorpheusScansionOptions): MorpheusScansion[];
  close(): void;
  [Symbol.dispose](): void;
}

/** Minimal view of the Emscripten module used by the facade. */
export interface MorpheusEmscriptenModule {
  FS: any;
  HEAPU8: Uint8Array;
  _malloc(size: number): number;
  _free(pointer: number): void;
  UTF8ToString(pointer: number): string;
  stringToUTF8(text: string, pointer: number, maxBytes: number): void;
  lengthBytesUTF8(text: string): number;
  getValue(pointer: number, type: string): number;
  setValue(pointer: number, value: number, type: string): void;
  [symbol: string]: any;
}

export type StemlibEntries =
  | Record<string, Uint8Array | ArrayBuffer | string>
  | Map<string, Uint8Array | ArrayBuffer | string>
  | Iterable<readonly [string, Uint8Array | ArrayBuffer | string]>;

export interface FetchStemlibOptions {
  root?: string;
  fetch?: typeof fetch;
  concurrency?: number;
}

export class Morpheus {
  readonly module: MorpheusEmscriptenModule;
  readonly fs: any;
  readonly version: string;
  readonly abiVersion: number;
  readonly analysisSize: number;
  readonly generationSize: number;
  statusMessage(status: number): string;
  mountDirectory(hostPath: string, mountPoint?: string): string;
  /**
   * Place stemlib files in the in-memory file system and return `root`. The
   * bytes are adopted, not copied: do not modify them afterwards.
   */
  writeStemlib(entries: StemlibEntries, root?: string): string;
  fetchStemlib(baseUrl: string | URL, paths: Iterable<string>, options?: FetchStemlibOptions): Promise<string>;
  static requiredFiles(language: MorpheusLanguage): string[];
  open(options: { stemlib?: string; language: MorpheusLanguage }): MorpheusContext;
  closeAll(): void;
}

export interface CreateMorpheusOptions {
  /** Already imported default export of `morpheus.mjs`. */
  factory?: (options?: Record<string, unknown>) => Promise<MorpheusEmscriptenModule>;
  /** Location of `morpheus.mjs` when `factory` is omitted. */
  moduleUrl?: string | URL;
  /** Precompiled module to instantiate instead of fetching and compiling `morpheus.wasm`. */
  wasmModule?: WebAssembly.Module;
  /** Options forwarded to the Emscripten factory (`locateFile`, `wasmBinary`, ...). */
  moduleOptions?: Record<string, unknown>;
}

export function createMorpheus(options?: CreateMorpheusOptions): Promise<Morpheus>;
export default createMorpheus;
