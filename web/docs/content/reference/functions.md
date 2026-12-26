---
# SPDX-License-Identifier: AGPL-3.0-or-later
title: "Functions and classes"
description: "The interface of each package: opening the library and a context, analyzing, generating, scanning, and closing, with the signatures in the language you choose."
keywords: "API reference, TypeScript, typings, type hints, methods"
---

# Functions and classes

This page gives the interface of each package, in the language of your choice.

## Library and contexts

::: for python
```python no-run
class Library:
    def __init__(self, path: str | PathLike[str]) -> None: ...
    def context(
        self, stemlib_path: str | PathLike[str], language: Language
    ) -> Context: ...
    def close(self) -> None: ...


class Context:
    def analyze(
        self, beta_code: str, options: AnalysisOption = AnalysisOption.NONE
    ) -> tuple[Analysis, ...]: ...
    def analyze_raw(
        self, beta_code: str, options: AnalysisOption = AnalysisOption.NONE
    ) -> tuple[RawAnalysis, ...]: ...
    def generate(
        self, lemma: str, options: GenerationOptions = ...
    ) -> Generations[Generation]: ...
    def generate_raw(
        self, lemma: str, options: GenerationOptions = ...
    ) -> Generations[RawGeneration]: ...
    def scan(
        self, text: str, options: ScansionOptions = ...
    ) -> tuple[Scansion, ...]: ...
    def close(self) -> None: ...
```

Both classes are context managers. `close()` can be called twice. `Library.close()` raises `RuntimeError` while a context is open.
:::

::: for node
```ts
class MorpheusLibrary {
  constructor(path: string | URL);
  createContext(
    stemlibPath: string,
    language: MorpheusLanguage,
  ): MorpheusContext;
  close(): void;
}

class MorpheusContext {
  analyze(
    betaCode: string,
    options?: bigint,
  ): Promise<readonly MorpheusAnalysis[]>;
  analyzeRaw(
    betaCode: string,
    options?: bigint,
  ): Promise<readonly MorpheusRawAnalysis[]>;
  generate(
    lemma: string,
    options?: MorpheusGenerationOptions,
  ): Promise<MorpheusGenerations<MorpheusGeneration>>;
  generateRaw(
    lemma: string,
    options?: MorpheusGenerationOptions,
  ): Promise<MorpheusGenerations<MorpheusRawGeneration>>;
  scan(
    text: string,
    options?: MorpheusScansionOptions,
  ): Promise<readonly MorpheusScansion[]>;
  close(): Promise<void>;
}
```

`close()` can be called twice. `library.close()` throws while a context is open. `MorpheusGenerations` is an array with the property `skippedRecords`.
:::

::: for wasm
```ts
function createMorpheus(options?: {
  factory?: (options?: object) => Promise<MorpheusEmscriptenModule>;
  moduleUrl?: string | URL;
  wasmModule?: WebAssembly.Module;
  moduleOptions?: Record<string, unknown>;
}): Promise<Morpheus>;

class Morpheus {
  readonly version: string;
  readonly abiVersion: number;
  fetchStemlib(
    baseUrl: string | URL,
    paths: Iterable<string>,
    options?: { root?: string; fetch?: typeof fetch; concurrency?: number },
  ): Promise<string>;
  writeStemlib(entries: StemlibEntries, root?: string): string;
  mountDirectory(hostPath: string, mountPoint?: string): string;
  open(options: {
    stemlib?: string; // "/stemlib", where the three methods put it
    language: MorpheusLanguage;
  }): MorpheusContext;
  closeAll(): void;
  static requiredFiles(language: MorpheusLanguage): string[];
}

class MorpheusContext {
  readonly language: MorpheusLanguage;
  readonly closed: boolean;
  analyze(
    betaCode: string,
    options?: bigint | number | MorpheusAnalyzeOptions,
  ): MorpheusRawAnalysis[];
  generate(
    lemma: string,
    options?: MorpheusGenerationOptions,
  ): MorpheusGenerations;
  scan(text: string, options?: MorpheusScansionOptions): MorpheusScansion[];
  analyzeCompat(betaCode: string, flags?: number): MorpheusCompatOutput;
  close(): void;
}
```

Two stem libraries in one instance need two directories: give the second one a `root`, or a `mountPoint`, of its own.
:::

::: for c
```c no-run
morpheus_status morpheus_open_path(
    uint32_t abi_version, const uint8_t *stemlib_path,
    size_t stemlib_path_length, uint32_t language,
    morpheus_context **context);
void morpheus_close(morpheus_context *context);

morpheus_status morpheus_analyze(
    morpheus_context *context, const uint8_t *beta_code, size_t length,
    morpheus_options options, morpheus_result **result);
size_t morpheus_result_count(const morpheus_result *result);
morpheus_status morpheus_result_get(
    const morpheus_result *result, size_t index,
    morpheus_analysis *analysis);
void morpheus_result_free(morpheus_result *result);

morpheus_status morpheus_generate(
    morpheus_context *context, const uint8_t *lemma, size_t length,
    const morpheus_generation_options *options,
    morpheus_generation_result **result);

morpheus_status morpheus_scan(
    morpheus_context *context, const uint8_t *text, size_t length,
    const morpheus_scansion_options *options,
    morpheus_scansion_result **result);
size_t morpheus_scansion_result_count(
    const morpheus_scansion_result *result);
morpheus_status morpheus_scansion_result_get(
    const morpheus_scansion_result *result, size_t index,
    morpheus_scansion *scansion);
morpheus_status morpheus_scansion_result_syllable(
    const morpheus_scansion_result *result, size_t index,
    size_t syllable_index, morpheus_syllable *syllable);
void morpheus_scansion_result_free(morpheus_scansion_result *result);
```
:::

## Options of an analysis

::: for python
The members of `AnalysisOption`, which combine with `|`: [Values and codes](/reference/values#options) lists them.
:::

::: for node
The members of `MorpheusAnalysisOption`, of type `bigint`, which combine with `|`: [Values and codes](/reference/values#options) lists them.
:::

::: for wasm
```ts
interface MorpheusAnalyzeOptions {
  strictCase?: boolean; // each is false by default
  ignoreAccents?: boolean;
  verbsOnly?: boolean;
  noCrasis?: boolean;
  quick?: boolean;
  hqDictionary?: boolean;
  dialects?: readonly MorpheusDialectOption[]; // "Attic", "Ionic"…
}
```

Or the members of `MorpheusAnalysisOption`, which combine with `|`: [Values and codes](/reference/values#options) lists them.
:::

::: for c
The macros `MORPHEUS_OPTION_…`, which combine with `|`: [Values and codes](/reference/values#options) lists them.
:::

## Options of a generation

::: for python
```python no-run
@dataclass(frozen=True, slots=True)
class GenerationOptions:
    result_limit: int = 0  # 0: the default of the library, 65,536
    exclude_duals: bool = False
    part_of_speech: PartOfSpeech = PartOfSpeech.UNKNOWN
    dialect: Dialect = Dialect.ALL
    geographic_region: GeographicRegion = GeographicRegion.NONE
    person: Person = Person.NONE
    number: Number = Number.NONE
    gender: Gender = Gender.NONE
    grammatical_case: Case = Case.NONE
    tense: Tense = Tense.NONE
    mood: Mood = Mood.NONE
    voice: Voice = Voice.NONE
    degree: Degree = Degree.NONE
    exclude_preverb_variants: bool = False
    exhaustive: bool = False  # libmorpheus 0.9.0
```
:::

::: for node
```ts
interface MorpheusGenerationOptions {
  resultLimit?: number; // at most, and by default, 65,536
  excludeDuals?: boolean;
  excludePreverbVariants?: boolean;
  exhaustive?: boolean; // libmorpheus 0.9.0
  partOfSpeech?: MorpheusPartOfSpeech;
  dialect?: number; // MorpheusDialect, one or more
  geographicRegion?: number; // MorpheusGeographicRegion, one or more
  person?: MorpheusPerson;
  number?: MorpheusNumber;
  gender?: number; // MorpheusGender, one or more
  grammaticalCase?: number; // MorpheusCase, one or more
  tense?: MorpheusTense;
  mood?: MorpheusMood;
  voice?: number; // MorpheusVoice, one or more
  degree?: MorpheusDegree;
}
```
:::

::: for wasm
The filters take [codes](/reference/values).

```ts
interface MorpheusGenerationOptions {
  resultLimit?: number; // at most, and by default, 65,536
  excludeDuals?: boolean;
  excludePreverbVariants?: boolean;
  exhaustive?: boolean; // libmorpheus 0.9.0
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
```
:::

::: for c
```c no-run
typedef struct {
  uint32_t version;       /* MORPHEUS_GENERATION_OPTIONS_VERSION */
  uint32_t struct_size;   /* sizeof the structure */
  uint64_t result_limit;  /* 0: the default, 65,536 */
  morpheus_generation_flags flags;
  uint32_t part_of_speech;
  morpheus_dialect dialect;
  /* and the other traits, 0 for no filter */
} morpheus_generation_options;
```

The flags are `MORPHEUS_GENERATION_EXCLUDE_DUALS`, `MORPHEUS_GENERATION_EXCLUDE_PREVERB_VARIANTS`, and `MORPHEUS_GENERATION_EXHAUSTIVE`, which needs 0.9.0.
:::

## Options of a scansion

`scan()` needs libmorpheus 0.9.0; [Scansion](/guide/scansion) describes it.

::: for python
```python no-run
@dataclass(frozen=True, slots=True)
class ScansionOptions:
    meter: Meter = Meter.NONE
    result_limit: int = 0  # 0: 4; at most 16
    spelling_only: bool = False
```

`Meter` has `NONE`, `HEXAMETER`, `PENTAMETER`, and `IAMBIC_TRIMETER`.
:::

::: for node wasm
```ts
interface MorpheusScansionOptions {
  meter?: MorpheusMeter; // MorpheusMeter.None by default
  resultLimit?: number; // 0: 4; at most 16
  spellingOnly?: boolean;
}
```

`MorpheusMeter` has `None`, `Hexameter`, `Pentameter`, and `IambicTrimeter`.
:::

::: for c
```c no-run
typedef struct {
  uint32_t version;      /* MORPHEUS_SCANSION_OPTIONS_VERSION */
  uint32_t struct_size;  /* sizeof the structure */
  uint32_t meter;        /* MORPHEUS_METER_NONE by default */
  morpheus_scansion_flags flags;
  uint64_t result_limit; /* 0: 4; at most 16 */
} morpheus_scansion_options;
```

The flag is `MORPHEUS_SCANSION_SPELLING_ONLY`. `NULL` stands for the defaults. A text has `MORPHEUS_SCANSION_TEXT_CAPACITY` bytes at most.
:::

## Other names

::: for python
| Function | Effect |
| --- | --- |
| `has_morph_flag(record, flag)` | Whether a record, or one of a sequence, has a flag, given by its name or its index. |
| `setup_morpheus()`, `acquire_native()`, `acquire_data()` | Acquire the library and the data: [The Python package](/packages/python#the-commands). |
| `verify_gener_index()` | Checks the digest of a generation index. |

`MorpheusError` has the attribute `status`. `__version__`, `MORPHEUS_NATIVE_VERSION`, and `MORPHEUS_NATIVE_ABI_VERSION` give the version of the package, and the release and the ABI that it declares.
:::

::: for node
| Function | From | Effect |
| --- | --- | --- |
| `hasMorpheusMorphFlag(record, flag)` | `@libmorpheus/node` | Whether a record, or one of an array, has a flag, given by its name or its index. |
| `nativeLibraryPath(root)` | `…/native` | The path of the shared library in a directory made by the commands. |
| `setupMorpheus()` | `…/setup` | Acquires the library and the data: [The Node.js package](/packages/node#the-commands). |
| `acquireMorpheusNative()` | `…/native` | Acquires the library. |
| `acquireMorpheusData()` | `…/data` | Acquires the data: [The data tool](/packages/data). |

`MorpheusError` has the property `status`. `MORPHEUS_NODE_VERSION` gives the version of the package, and `MORPHEUS_NATIVE_VERSION`, from `@libmorpheus/node/native`, the release that it declares.
:::

::: for wasm
`MorpheusGenerations` is an array of records with the property `skippedRecords`. `MorpheusError` has the property `status`. `MORPHEUS_WASM_VERSION` and `MORPHEUS_NATIVE_VERSION` give the version of the package, and the release compiled in it.
:::

::: for c
[C API](/c/api) has every function and every structure, with the comments of the header.
:::
