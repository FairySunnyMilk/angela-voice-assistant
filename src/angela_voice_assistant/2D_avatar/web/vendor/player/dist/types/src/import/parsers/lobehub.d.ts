import type { RigIR } from '../types.js';
/** Parse a `<tool>/parts@1` manifest (cropped part PNGs placed at x, y). */
export declare function parseLobeHub(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
/** Parse an `.mbtk` package (`format: "mabataki"`). */
export declare function parseMabataki(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
/** Parse a `format: "kirie-model"` manifest. */
export declare function parseKirie(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
