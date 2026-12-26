import type { LayerDef, ModelDef } from './model.js';
/** an iris's room toward the nose (model px, nasalRoom): how far its eye's whites go on past its inner visible edge,
 *  the side the nose is on (+1: +x), that edge at rest, and the iris's visible width */
export interface Nasal {
    room: number;
    sign: number;
    inner: number;
    w: number;
}
/** lidCurve's models: front-view anime and painterly characters, whose closed eye is a drawn row of lashes. Not chibi or
 *  mascot (the closed eye is an arc or a bead: the fitted line came out tilted and the eye closed into a lemon or a half
 *  moon), not glasses (the frame may sit in the lid layer), not turned builds: those were not checked */
export declare function lidCurveFits(m: ModelDef): boolean;
/** the closed lash a lid layer draws, as model y by model x (lidCurve): in each column the darkest opaque pixel, if it is
 *  dark enough to be lash, then one smooth arc through them (a parabola fitted twice, the second time without the
 *  columns far off the first: lash tips, the tail at the outer corner, a strand crossing). Column by column the line
 *  jumps between the top and the bottom of a thick lash and the squashed lash came out as a zigzag. Beyond the lash the
 *  ends hold. null when fewer than a fifth of the columns have lash. The idea comes from Mesh Avatar Studio's eyelid line;
 *  the code is ours */
/** an iris's room toward the nose (sign: the side it is on), from its texture and its eye's whites mask: at the iris's
 *  widest visible rows (alpha 200 inside the whites), how far the whites go on past its inner edge (median) and its
 *  width there; null when no iris shows in the whites */
export declare function nasalRoom(iris: HTMLImageElement, I: LayerDef, mask: HTMLImageElement, E: LayerDef, sign: number): Nasal | null;
export declare function closedLashLine(img: HTMLImageElement, L: LayerDef): ((x: number) => number) | null;
