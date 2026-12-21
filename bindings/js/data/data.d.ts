// SPDX-License-Identifier: AGPL-3.0-or-later

export type MorpheusDatasetName = "alpheios" | "perseids";
export type MorpheusLanguageCode = "grc" | "lat";
export type MorpheusDataSubset = "full" | "runtime";

export interface MorpheusDatasetDefinition {
  readonly name: MorpheusDatasetName;
  readonly repository: string;
  readonly revision: string;
  readonly archiveUrl: string;
  readonly archiveRoot: string;
  readonly dataPrefix: string;
  readonly fileCount: number;
  readonly treeSha256: string;
  readonly licensePath: string;
  readonly licenseSha256: string;
  readonly languages: readonly MorpheusLanguageCode[];
  readonly generation: boolean;
  /** The language whose generation index `withGener` prepares. */
  readonly generationLanguage?: MorpheusLanguageCode;
  /** What libmorpheus corrects in this dataset, if anything. */
  readonly corrections?: MorpheusCorrectionDefinition;
}

export interface MorpheusCorrectionDefinition {
  readonly names: readonly string[];
  readonly sourcePrefix: string;
  readonly targetPrefix: string;
  /** SHA-256 of the files of the archive that the corrections read beside the dataset. */
  readonly sources: Readonly<Record<string, string>>;
  /** SHA-256 of the files that they change or add. */
  readonly files: Readonly<Record<string, string>>;
}

export interface AcquireMorpheusDataOptions {
  readonly dataset: MorpheusDatasetName;
  readonly output: string;
  /** `full` (default) writes every file of the languages kept; `runtime` only what libmorpheus reads. */
  readonly subset?: MorpheusDataSubset;
  /** Languages to keep (default: all of the dataset). */
  readonly languages?: readonly MorpheusLanguageCode[];
  /**
   * Build the experimental generation index of the dataset's
   * `generationLanguage`: Greek with Alpheios (`gener.index`), Latin with
   * Perseids (`Latin/gener.index`).
   */
  readonly withGener?: boolean;
  /**
   * Apply the corrections of libmorpheus to the dataset (default: `true`);
   * `false` writes the data exactly as their publisher has them.
   */
  readonly corrections?: boolean;
  /** Also write `stemlib-manifest.json` listing every written file. */
  readonly manifest?: boolean;
}

export interface MorpheusDataSource {
  readonly repository: string;
  readonly revision: string;
  readonly archiveUrl: string;
}

export interface MorpheusDataReceipt {
  readonly schema: number;
  readonly packageVersion: string;
  readonly dataset: MorpheusDatasetName;
  readonly languages: readonly MorpheusLanguageCode[];
  readonly source: MorpheusDataSource;
  /** The verified upstream tree. */
  readonly files: { readonly count: number; readonly treeSha256: string };
  /**
   * The corrections applied to that tree, with the number and the digest of
   * the files that they changed or added, or `null`. The receipts written
   * before 0.4.0 have no such field, and their data no correction.
   */
  readonly corrections: {
    readonly names: readonly string[];
    readonly count: number;
    readonly treeSha256: string;
  } | null;
  /** What was written, the generation index included when built. */
  readonly subset: { readonly name: MorpheusDataSubset; readonly count: number; readonly treeSha256: string };
  readonly generation: {
    readonly experimental: true;
    readonly available: boolean;
    /** Language of the index, or `null`. */
    readonly language: MorpheusLanguageCode | null;
    readonly indexSha256: string | null;
    /** Another dataset that the preparation of the index read, or `null`. */
    readonly supportSource: MorpheusDataSource | null;
  };
  /** Name of the written manifest, or `null`. */
  readonly manifest: string | null;
}

export interface MorpheusManifestEntry {
  readonly path: string;
  readonly size: number;
  readonly sha256: string;
}

/** Contents of `stemlib-manifest.json`. */
export interface MorpheusStemlibManifest {
  readonly schema: number;
  readonly dataset: MorpheusDatasetName;
  readonly revision: string;
  /** The names of the corrections applied to that revision, or `null`. */
  readonly corrections: readonly string[] | null;
  readonly subset: MorpheusDataSubset;
  readonly languages: readonly MorpheusLanguageCode[];
  readonly files: readonly MorpheusManifestEntry[];
}

export interface MorpheusDataCommandLineOptions extends AcquireMorpheusDataOptions {
  readonly help: boolean;
}

export const MORPHEUS_DATA_VERSION: string;
export const MORPHEUS_DATASETS: Readonly<Record<MorpheusDatasetName, MorpheusDatasetDefinition>>;
export const LANGUAGE_DIRECTORIES: Readonly<Record<MorpheusLanguageCode, string>>;
export const RECEIPT_FILE: "MORPHEUS-DATA.json";
export const MANIFEST_FILE: "stemlib-manifest.json";

export function acquireMorpheusData(options: AcquireMorpheusDataOptions): Promise<MorpheusDataReceipt>;
export function parseMorpheusDataArgs(args: readonly string[]): MorpheusDataCommandLineOptions;
/** Whether a stemlib-relative path belongs to the runtime subset of `languages`. */
export function isRuntimeFile(path: string, languages: readonly MorpheusLanguageCode[]): boolean;
