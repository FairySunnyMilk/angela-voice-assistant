import type { ExternalFormatId, FormatDetection } from './types.js';
/** Normalize a file path inside a package: forward slashes, strip leading `./` or `/`, strip query/hash. */
export declare function normPath(path: string): string;
/** Directory prefix of a path (with trailing `/` if nested, else `''`). */
export declare function dirOf(path: string): string;
/** Base file name (after the last `/`). */
export declare function baseOf(path: string): string;
/** A manifest's part lists (`layers`, `parts`, and `model.parts` in an envelope) hold at most LIMITS.layers entries:
 *  each entry is looked up among all the files. */
export declare function checkPartLists(raw: Record<string, unknown> | null | undefined): void;
/** Resolve a relative asset reference against a base directory with progressive fallbacks. */
export declare function resolveAsset(files: Map<string, Blob>, ref: string, baseDir: string): {
    path: string;
    blob: Blob;
} | null;
/** Check whether a Blob starts with Adobe PSD magic bytes (`8BPS`). */
export declare function isPsd(blob: Blob): Promise<boolean>;
/** Check whether a Blob starts with `.k2d` bundle magic bytes (`K2D1`). */
export declare function isK2d(blob: Blob): Promise<boolean>;
/** True for supported raster layer extensions. */
export declare function isImageFile(path: string): boolean;
/** Inspect a map of unpacked package files and determine which format family it belongs to. */
export declare function detectFormat(files: Map<string, Blob>): Promise<FormatDetection>;
/** Classify a parsed JSON manifest into its exact ExternalFormatId. */
export declare function classifyManifestJson(obj: Record<string, unknown>, baseName: string): ExternalFormatId | null;
