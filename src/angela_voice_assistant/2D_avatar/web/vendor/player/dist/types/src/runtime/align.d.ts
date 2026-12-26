import type { Syllable } from './syllables.js';
/** the sound per 10 ms frame (audio time): loudness of 300-2500 Hz in dB, smoothed; voicing worked out when asked */
export declare class Sound {
    readonly D: Float64Array;
    readonly n: number;
    private voi;
    private v;
    private x;
    private sr;
    /** `band`: each frame's 300-2500 Hz energy, as nasal.ts's Murmur works it out; used where its FFT is as long as this
     *  one's (1024 at least here: sample rates over 20 kHz) */
    constructor(x: Float32Array, sr: number, band?: ArrayLike<number>);
    /** the normalised autocorrelation at a 75-500 Hz pitch of the 40 ms around frame k (0 outside the clip) */
    voicing(k: number): number;
    /** frame k or one next to it is voiced (within `r` frames) */
    voicedNear(k: number, r: number): boolean;
    /** loudness peaks that look like syllables: voiced, not far under the loudest, a dip between two */
    peaks(): number[];
}
export interface Alignment {
    /** per syllable: the frame (audio time, 100 per second) of its vowel */
    nuclei: number[];
    /** per syllable: its first frame */
    starts: number[];
    /** the cut's mean cost per syllable */
    cost: number;
}
/** cut the sound into the syllables: a Viterbi search over each one's first and last frame */
export declare function segment(s: Sound, syl: Syllable[]): Alignment;
/** how well the cut fits the sound, from the five features (higher is better); the text is used at FIT.threshold and up */
export declare function fitScore(s: Sound, syl: Syllable[], al: Alignment, vowel: ArrayLike<number>): number;
/** cost, peak count error, pause mismatch, vowel agreement (Cohen's kappa), length unevenness */
export declare function fitFeatures(s: Sound, syl: Syllable[], al: Alignment, vowel: ArrayLike<number>): number[];
/** the mouth track from the text: env (the loudness envelope, 100 per second, leading the sound by LEAD frames) and the
 *  sound's vowel as speech.ts makes them, redrawn from the syllables. Null when they do not fit the sound (or there are
 *  none): keep the track from the sound alone */
export declare function textTrack(x: Float32Array, sr: number, syl: Syllable[], env: Float32Array, vowel: Float32Array): {
    env: Float32Array;
    vowel: Float32Array;
} | null;
/** textTrack, given each frame's band energy when it has been worked out already (speech.ts: the clip's Murmur's) */
export declare function trackOf(x: Float32Array, sr: number, syl: Syllable[], env: Float32Array, vowel: Float32Array, band?: ArrayLike<number>): {
    env: Float32Array;
    vowel: Float32Array;
} | null;
/** the track itself: vowel shapes over each syllable's vowel, the spread ones brief, the lips shut before b p m f */
export declare function mouth(syl: Syllable[], nuc: number[], D: ArrayLike<number>, env: Float32Array): {
    env: Float32Array;
    vowel: Float32Array;
};
