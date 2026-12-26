import type { PixelBudget } from './budget.js';
import type { AffinePlacement, DecodedImage, RectPx, RigIR, RigIRLayer } from './types.js';
export interface AlphaMetrics {
    bbox: RectPx | null;
    cx: number;
    cy: number;
    opaquePixels: number;
}
/** Measure tight non-transparent bounding box and alpha-weighted centroid of an RGBA image. */
export declare function measureAlpha(img: DecodedImage, pad?: number, alphaMin?: number): AlphaMetrics;
/** Crop a sub-rectangle from `img` (filling out-of-bounds pixels with transparent zero). */
export declare function cropImage(img: DecodedImage, rect: RectPx, px: PixelBudget): DecodedImage;
/** Premultiplied-alpha bilinear resize into `dstW x dstH` (avoids dark fringes on semi-transparent edges). */
export declare function resizeImage(img: DecodedImage, dstW: number, dstH: number, px: PixelBudget): DecodedImage;
/** Bake an affine placement (`canvas = pos + rot(r) * s * (src - anchor)`) onto canvas coordinates and tight-crop. */
export declare function bakeAffinePlacement(img: DecodedImage, af: AffinePlacement, canvasW: number, canvasH: number, px: PixelBudget): {
    image: DecodedImage;
    rect: RectPx;
} | null;
/** Alpha-composite multiple positioned RGBA images (back-to-front) onto a single target canvas rectangle. */
export declare function compositeIntoRect(items: {
    image: DecodedImage;
    rect: RectPx;
    opacity?: number;
}[], target: RectPx, px: PixelBudget): DecodedImage;
/** Split an image horizontally at canvas coordinate `splitX` into left and right tight-cropped halves. */
export declare function splitImageAtX(img: DecodedImage, rect: RectPx, splitX: number, px: PixelBudget): {
    left: {
        image: DecodedImage;
        rect: RectPx;
    } | null;
    right: {
        image: DecodedImage;
        rect: RectPx;
    } | null;
};
export interface NormalizedLayer {
    layer: RigIRLayer;
    image: DecodedImage;
    rect: RectPx;
    cx: number;
    cy: number;
    opaquePixels: number;
}
/** Decode, crop, align, and measure every layer of a RigIR into canvas-clamped tight RGBA buffers. Pixels are spent
 *  from `px` (readModel only sees the result); the canvas is held to LIMITS.canvas. When `px` supports resized decode
 *  and a high-res multi-layer package would exceed the decode budget at native resolution, layers are uniformly scaled
 *  on decode so they fit comfortably in memory. */
export declare function normalizeLayers(ir: RigIR, px: PixelBudget, signal?: AbortSignal): Promise<{
    canvas: [number, number];
    layers: NormalizedLayer[];
    fixes: string[];
}>;
/** Where a layer that holds a pair (both eyes' whites, irises or lashes, both brows, both ears) divides, as canvas x:
 *  the middle of the widest band of empty columns (alpha under 24) that has at least a sixth of the layer's alpha on
 *  each side and its middle between `lo` and `hi` (the face's middle). Else `midX` (the face's midline) when each side
 *  of it holds a fifth. null: the layer holds one thing */
export declare function pairSplitX(img: DecodedImage, rect: RectPx, lo: number, hi: number, midX: number): number | null;
/** A closed eye made from an open eye's lashes, for a package that draws none: the upper lash (the rows above
 *  `lineY`, the line the open eye closes onto) laid down so that its lower edge follows a shallow downward arc along
 *  that line, every column shifted as a whole so the lash keeps its thickness and its tips. null when under a fifth
 *  of the columns have lash */
export declare function lidFromLashes(img: DecodedImage, rect: RectPx, lineY: number, px: PixelBudget): {
    image: DecodedImage;
    rect: RectPx;
} | null;
/** An open mouth pressed toward its top edge: `k` of its height, the lips' upper line where it was (a half-open frame) */
export declare function squashTowardTop(img: DecodedImage, k: number, px: PixelBudget): DecodedImage;
/** An open mouth closed: in each column only its upper edge, `t` px of it from the first opaque row down (where the
 *  lips meet when it shuts), and the soft edge above */
export declare function upperLipLine(img: DecodedImage, t: number, px: PixelBudget): DecodedImage;
/** A closed mouth opened, for a package that draws it shut only: under the drawn line (`img`, its rows at the top of
 *  the frame), across the middle three quarters of it, a rounded opening `depth` px deep at its middle, dark inside
 *  with the tongue's lighter pink low in it; the drawn line stays on top as the upper lip. The frame is `img`'s width
 *  and `h` tall */
export declare function openFromLine(img: DecodedImage, h: number, depth: number, px: PixelBudget): DecodedImage;
/** The textures of one layer (its frames share its box) with a clear 2 px ring round them, within the canvas. The
 *  player samples past a layer's box (the rest of a mesh cell) from its texture's edge and smaller mip levels, so a
 *  texture cut tight against its content, as a PSD layer's bounds are, had that edge stretched into a pale block
 *  beside a nose or under an eye. Unchanged when every edge is clear already */
export declare function withClearRing(images: DecodedImage[], rect: RectPx, cw: number, ch: number, px: PixelBudget): {
    images: DecodedImage[];
    rect: RectPx;
};
