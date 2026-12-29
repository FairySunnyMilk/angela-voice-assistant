/** tuning.parts above this counts as this: the parts' motion at twice its own is as far as a picture bends cleanly */
export declare const PARTS_GAIN_MAX = 2;
/** tuning.parts as the player reads it: 0 (off) to PARTS_GAIN_MAX, anything not a number from 0 up the default 1 */
export declare function partsGain(v: unknown): number;
