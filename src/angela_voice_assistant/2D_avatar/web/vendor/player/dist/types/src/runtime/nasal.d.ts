/** Frame k is the sound at k / 100 s, which the mouth envelope (leading the sound) shows at its frame k - lead. Feed it the clip's samples as they come
 *  (the same growing array each time); it returns the murmur frames decided since the last call, in order */
export declare class Murmur {
    /** per frame: the energy of 300-2500 Hz (align.ts's Sound reads it rather than work it out again, where their FFTs
     *  are as long) */
    readonly band: number[];
    private low;
    private high;
    private level;
    private top;
    private seen;
    private runFrom;
    private hann?;
    update(x: Float32Array, sr: number, complete: boolean): number[];
    /** a run ending at `end`: out if it is long enough */
    private close;
    private murmur;
    private bands;
}
/** the nasal murmur frames of a whole clip (see Murmur): set the mouth envelope's frame k - lead, and its vowel, to 0 */
export declare function nasalFrames(x: Float32Array, sr: number): number[];
/** a Hann window of `m` samples */
export declare function hann(m: number): Float64Array<ArrayBuffer>;
/** the spectrum of x's `win.length` samples from `from` (0 outside the clip), windowed, in `re` and `im` */
export declare function spectrum(x: Float32Array, from: number, win: Float64Array, re: Float64Array, im: Float64Array): void;
/** the power of the bins from `a` up to `b` Hz of a spectrum whose bins are `hz` apart */
export declare function power(re: Float64Array, im: Float64Array, hz: number, a: number, b: number): number;
/** frame k's level in dB: the energies `e` around it, smoothed over 5 frames (0 past either end) */
export declare function levelAt(e: ArrayLike<number>, k: number): number;
/** the highest normalised autocorrelation at a 75-500 Hz pitch of the 40 ms from `from` (its mean taken out) */
export declare function voicing(x: Float32Array, from: number, sr: number, win: Float64Array, y: Float64Array): number;
