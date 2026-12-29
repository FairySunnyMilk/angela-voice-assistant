import type { RigIR } from '../types.js';
/** Parse a `rig_manifest.json` (and its transform-placed variant). */
export declare function parseFanhhh(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
/** Parse a `rig_config.json` (layer ids with part PNGs in `parts/`). */
export declare function parseVitasid(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
/** Safely parse `window.DEFAULT_MODEL = { ... };` from a `model.js` descriptor without eval(). */
export declare function extractJsObjectLiteral(src: string, marker?: string): Record<string, unknown> | null;
/** Parse a `model.js` descriptor (or its JSON representation) with crop & affine placement. */
export declare function parseKumi(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
/** Parse a `project.json` layer list (`layers[]` with `image`, `bbox`, `pin`). */
export declare function parseJeff(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string): Promise<RigIR>;
