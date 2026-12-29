import type { LayerImages } from './load.js';
import type { LayerDef, ModelDef } from './model.js';
/** The long hair's swing below the shoulders. Below the jaw, long hair follows the torso and its springs take only the head's speed,
 *  so its tips moved less than the hair at the shoulders. A pendulum hung between the hair's root and the neck, thrown by that point's
 *  acceleration (head and torso), swings the hair sideways from `top` head half-heights below the neck, rising to the hair's own
 *  bottom by the power `curve`; `freq` Hz and damping ratio `damp` (it settles by itself); `drive` how hard it is thrown at tuning 1;
 *  `limit` how far it may swing, in face widths at the tips (times the strength above 1). Over the body (its alpha blurred `bodyBlur`
 *  face widths) it is taken down by `body`, so a lock between an arm and the torso does not slide behind the arm in pieces. Only hair
 *  that hangs from the head swings: hair-layer pixels apart from it by more than 2 x `bridge` face widths (a scrap of a cape left in a
 *  hair layer) keep to the body as before. Strength = tuning.hairBack (or hair) x tuning.hairSway; at 0 every frame is as before */
export declare const SWAY: {
    top: number;
    curve: number;
    freq: number;
    damp: number;
    drive: number;
    limit: number;
    body: number;
    bodyBlur: number;
    bridge: number;
};
export interface SwayState {
    x: number;
    vx: number;
    px: number;
    pvx: number;
    ax: number;
    started: boolean;
}
export declare const swayState: () => SwayState;
/** a coverage map of the canvas: cells `g` model px wide, `w` x `h` of them, values 0-1 */
export interface Field {
    g: number;
    w: number;
    h: number;
    a: Float32Array;
}
/** lattice cells (the meshes' one lattice) of the hair that hangs from the head: `w` x `h` from lattice cell (`ox`, `oy`), 1 = hangs */
export interface Hang {
    ox: number;
    oy: number;
    w: number;
    h: number;
    r: Uint8Array;
}
/** one step of the swing: the pivot's x this step (model px), the strength (0 holds it still at 0), the face width (its limit). The
 *  pivot's acceleration is low-passed (~40 ms) so a tracked face's jitter does not shake it */
export declare function stepSway(sw: SwayState, px: number, dt: number, strength: number, fw: number): void;
/** how much of the swing a hair vertex at height `y` takes: none at `top` and above, rising to all of it `len` below; none in the
 *  bangs (`f`); less over the body (`cover`, 0-1). One function of position for every hair layer, so no seam can open */
export declare function swayWeight(y: number, top: number, len: number, f: number, cover: number): number;
/** which of the hair layers' lattice cells (`cells`, 1 = some hair layer draws there; `w` x `h`) hang from the head: flood-filled
 *  from those in the first `seed` rows (above the neck), across gaps of up to 2 x `bridge` cells (a hair tie, a ribbon the cut took
 *  out of a twin tail). What stays apart is a scrap of the clothes or the body that the cut left in a hair layer */
export declare function hangingCells(cells: Uint8Array, w: number, h: number, seed: number, bridge: number): Uint8Array<ArrayBuffer>;
/** whether the lattice point (gx, gy) borders a cell of the hair that hangs from the head; all of it does without a map */
export declare function hangsAt(H: Hang | undefined, gx: number, gy: number): boolean;
/** a box blur of radius r cells, rows then columns, twice (close to a Gaussian); values stay within those given */
export declare function blurField(a: Float32Array, w: number, h: number, r: number): Float32Array<ArrayBuffer>;
/** the field at model point (x, y), bilinear; 0 without one */
export declare function fieldAt(F: Field | undefined, x: number, y: number): number;
/** the body's coverage, coarse (a cell a sixteenth of the face wide) and blurred SWAY.bodyBlur face widths: from its texture's
 *  alpha, or with `alpha` undefined (a texture the page may not read) from its box */
export declare function coverField(L: {
    x: number;
    y: number;
    w: number;
    h: number;
}, canvas: [number, number], fw: number, alpha?: (w: number, h: number, g: number) => Float32Array): Field;
/** the body's coverage field (coverField) from its texture's alpha; from its box when the page may not read the texture (another
 *  site's, without CORS: getImageData throws on a tainted canvas) */
export declare function bodyCoverOf(img: HTMLImageElement, L: LayerDef, canvas: [number, number], fw: number): Field;
/** Puppet.hairHang: the hair layers' cells (alphaGrid's, as their meshes have them) joined on the lattice, and which hang from the head.
 *  None (all of the hair swings) where a texture cannot be read */
export declare function hairHangOf(model: ModelDef, imgs: LayerImages[], fw: number): Hang | undefined;
/** per vertex of a layer (`img` at box L), how much of what it draws within one lattice cell of the vertex lies over
 *  `under` (another layer's image at its box U): under's alpha, weighted by the layer's own; under's plain mean near a
 *  vertex where the layer draws nothing */
export declare function coverAt(img: HTMLImageElement, L: LayerDef, under: HTMLImageElement, U: LayerDef, pts: Float32Array, cell: number): Float32Array<ArrayBuffer>;
/** which cells of a cols x rows grid the images (drawn at ox, oy, w x h cells) cover, and the cells next to them */
export declare function alphaGrid(imgs: HTMLImageElement[], cols: number, rows: number, ox?: number, oy?: number, w?: number, h?: number): Uint8Array<ArrayBuffer>;
