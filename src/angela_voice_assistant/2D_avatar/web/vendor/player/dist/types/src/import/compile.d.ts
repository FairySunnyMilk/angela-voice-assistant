import { PixelBudget } from './budget.js';
import { flipRoleSide } from './semantics.js';
import type { ImportedModel, ImportOptions, RigIR } from './types.js';
/** Compile a parsed RigIR into a full, validated LivLiv Format 4.3 package (`ImportedModel`). */
export declare function compileRigIR(ir: RigIR, options?: ImportOptions): Promise<ImportedModel>;
/** `compileRigIR` spending the pixels of the import that parsed `ir`. */
export declare function compileWithBudget(ir: RigIR, options: ImportOptions, px: PixelBudget): Promise<ImportedModel>;
/** Convenience: flip a side role cleanly (re-exported for test verification). */
export { flipRoleSide };
