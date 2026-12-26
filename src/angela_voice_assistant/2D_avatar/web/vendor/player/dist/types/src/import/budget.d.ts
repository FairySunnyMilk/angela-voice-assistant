import type { DecodedImage, ImageOps } from './types.js';
export type PixelAccount = 'decode' | 'make' | 'draw';
export declare class PixelBudget {
    readonly ops: ImageOps;
    private readonly limit;
    private readonly spent;
    constructor(ops: ImageOps, limits?: Partial<Record<PixelAccount, number>>);
    /** Spend `n` from an account, or throw `too-large` and spend nothing. */
    charge(account: PixelAccount, n: number): void;
    /** A new transparent `w × h` RGBA buffer, charged to `account` first. */
    rgba(account: 'decode' | 'make', w: number, h: number): Uint8ClampedArray;
    /** Remaining pixels in an account. */
    remaining(account: PixelAccount): number;
    /** Whether the underlying image backend can decode straight to a smaller target size. */
    get canDecodeSized(): boolean;
    /** Read an image's dimensions from its header (PNG, JPEG or WebP) and hold it to LIMITS.texture on a side. */
    peekSize(blob: Blob, name?: string): Promise<{
        width: number;
        height: number;
    }>;
    /** Decode one of the package's images: its size is read from its header (PNG, JPEG or WebP), held to LIMITS.texture
     *  a side, and charged first. When `target` is smaller than the source and `ops.decodeSized` is available, decodes
     *  directly at the smaller size and charges the decoded target pixels. */
    decode(blob: Blob, name?: string, target?: {
        width: number;
        height: number;
    }): Promise<DecodedImage>;
    /** Encode an image the importer made as PNG: the canvas this takes is charged first. */
    encode(img: DecodedImage): Promise<Blob>;
}
/** An image's size from the first bytes of its file: PNG (IHDR), WebP (VP8, VP8L, VP8X) or JPEG (the first frame). */
export declare function imageSize(b: Uint8Array): {
    width: number;
    height: number;
} | null;
/** A package entry's bytes; refused before it is read when larger than `cap`. */
export declare function readBytes(blob: Blob, cap?: number, name?: string): Promise<Uint8Array>;
/** A package entry as text (a part list, a `model.js`); refused before it is read when larger than `cap`. */
export declare function readText(blob: Blob, cap?: number, name?: string): Promise<string>;
/** A package entry parsed as JSON; refused before it is read when larger than `cap`. */
export declare function readJson(blob: Blob, cap?: number, name?: string): Promise<Record<string, unknown>>;
