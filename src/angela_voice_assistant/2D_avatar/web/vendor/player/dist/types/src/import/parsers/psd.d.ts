import { type PixelBudget } from '../budget.js';
import type { RigIR } from '../types.js';
/** Parse an Adobe PSD v1 Blob into RigIR with zero external dependencies (Raw + PackBits RLE, 8/16-bit RGB).
 *  Streams layer records and channel slices from the Blob and automatically downscales oversized 4K/8K PSDs
 *  row-by-row so they fit comfortably in WebGL2 browser memory. */
export declare function parsePsd(blob: Blob, nameHint: string, px: PixelBudget, signal?: AbortSignal): Promise<RigIR>;
/** Parse a project ZIP (`project.json` + `parts/*.png`). */
export declare function parseSayakaProject(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
/** Fallback parser for loose RGBA PNG/WebP part directories. */
export declare function parseLooseFolder(files: Map<string, Blob>, baseDir: string, nameHint: string, optionalJson?: Record<string, unknown>): Promise<RigIR>;
