import type { RigIR } from '../types.js';
/** Parse a `rig.json` part list (`canvasWidth` / `canvasHeight`, or `width` / `height` with `landmarks`) into RigIR. */
export declare function parseLangCoreOrReturn7(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string, kind: 'langcore' | 'return7'): Promise<RigIR>;
