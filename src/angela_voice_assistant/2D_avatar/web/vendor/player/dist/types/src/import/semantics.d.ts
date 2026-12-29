import type { LayerDef } from '../runtime/model.js';
import type { LeftRightConvention, SemanticRole, SideHint } from './types.js';
/** Detect side ('L' | 'R') from English / Japanese / Chinese / Korean tokens. */
export declare function detectSideHint(text: string): SideHint | undefined;
/** Flip L<->R in a semantic role when translating character-left to image-left (or vice versa). */
export declare function flipRoleSide(role: SemanticRole): SemanticRole;
/** Classify a layer's semantic role from its explicit role, id, name, filename, and group across EN/ZH/JA/KO. */
export declare function classifySemanticRole(id: string, name?: string, explicitRole?: string, sourceGroup?: string, convention?: LeftRightConvention): SemanticRole;
/** Default back-to-front Z order when a source package lacks explicit z-indices (e.g., loose PNG folder). */
export declare const DEFAULT_Z_ORDER: Record<SemanticRole, number>;
/** Map semantic role to LivLiv `LayerDef.group` and default parallax `depth`. */
export declare function groupAndDepthFor(role: SemanticRole, sourceGroup?: string): {
    group: LayerDef['group'];
    depth: number;
};
export declare function isSwingingRole(role: SemanticRole): boolean;
export declare function isEyeRole(role: SemanticRole): boolean;
export declare function isMouthRole(role: SemanticRole): boolean;
export declare function isHeadAttachedRole(role: SemanticRole, sourceGroup?: string): boolean;
