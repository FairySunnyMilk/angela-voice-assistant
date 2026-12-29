import type { ExternalFormatId, RigIR } from '../types.js';
/** Parse a `komarig/v1` / `komarig-history/v1`, `mixel.<kind>.rig.v1` or `zero-sdk-<kind>-rig/v1` part rig. */
export declare function parseKomaMixelOrZeroSdk(raw: Record<string, unknown>, files: Map<string, Blob>, baseDir: string, nameHint: string, format: Extract<ExternalFormatId, 'komarig' | 'mixel' | 'zerosdk'>): Promise<RigIR>;
