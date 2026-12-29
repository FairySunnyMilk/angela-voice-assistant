import type { LoadOptions } from './base.js';
import type { ModelInfo, Player } from './index.js';
import { dirOf } from './import/detect.js';
import type { DecodedImage, ExternalFormatId, FormatDetection, ImageOps, ImportDiagnostic, ImportedModel, ImportOptions, ImportReport, ImportSource, RigIR } from './import/types.js';
export { detectFormat, isK2d, isPsd } from './import/detect.js';
export { packLivLiv } from './import/pack.js';
export { compileRigIR } from './import/compile.js';
export { browserImageOps } from './import/browser-ops.js';
export { classifySemanticRole } from './import/semantics.js';
export type { DecodedImage, ExternalFormatId, FormatDetection, ImageOps, ImportDiagnostic, ImportedModel, ImportOptions, ImportReport, ImportSource, RigIR, };
/**
 * Import and compile any supported layered part package (or native `.livliv`) into a validated LivLiv v4.3
 * package (`ImportedModel`) with its file map ready for `player.load(imported.files)` or `packLivLiv(imported)`.
 */
export declare function importModel(source: ImportSource, options?: ImportOptions): Promise<ImportedModel>;
/**
 * Drop-in loader for any `Player` instance: plays native `.livliv` models directly and compiles any supported layered
 * part package (part-list manifests, `model.js` descriptors, `.k2d`, `.mbtk`, layered `.psd`, or loose RGBA folders).
 */
export declare function loadAny(player: Player, source: ImportSource, options?: ImportOptions & LoadOptions): Promise<{
    info: ModelInfo;
    imported: ImportedModel;
    report: ImportReport;
}>;
export { dirOf };
