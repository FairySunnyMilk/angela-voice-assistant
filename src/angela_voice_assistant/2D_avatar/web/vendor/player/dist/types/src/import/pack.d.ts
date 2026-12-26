import type { ImportedModel } from './types.js';
/** Pack a `Map<string, Blob>` (or an `ImportedModel`) into a standard `.livliv` ZIP Blob. */
export declare function packLivLiv(source: ImportedModel | Map<string, Blob>): Promise<Blob>;
