/** a keyframed track [[seconds, value], ...]: cubic through the keys, flat at the first and last */
export type Track = [number, number][];
/** a track's value at t seconds */
export declare function sample(k: Track, t: number): number;
