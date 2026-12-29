import { type PixelBudget } from '../budget.js';
import type { RigIR } from '../types.js';
/** Parse a `.k2d` (`K2D1`) bundle blob into RigIR. */
export declare function parseK2d(blob: Blob, nameHint: string, px: PixelBudget): Promise<RigIR>;
