/** optional brow rendering & 3-point curve shaping (format 4.3):
 *  - `over_bangs_alpha`: opacity of neutral `brows` over the bangs (0..1; 1 = opaque default, leaves expr_brows/brow_tex intact)
 *  - `curve`: [inner, mid, outer] signed shaping weights (-1..1; applied only on models with anchors.brow_lines, 0 at rest) */
export interface BrowStyle {
    over_bangs_alpha?: number;
    curve?: [number, number, number];
}
/** sanitize external / JSON BrowStyle; returns null when effectively default (alpha == 1 and curve == [0,0,0]) */
export declare function sanitizeBrowStyle(s: BrowStyle | null | undefined): BrowStyle | null;
/** 3-point quadratic Lagrange shaping delta along normalized brow coordinate u in [0=inner .. 1=outer] */
export declare function browCurveDelta(u: number, curve: readonly [number, number, number], liftUp: number, liftDown: number): number;
/** eyelash end-of-blink damped overshoot spring (strictly 0 at rest and when gain === 0 or lidCurve inactive) */
export declare class LashSpring {
    l: number;
    lv: number;
    prevL: number;
    shutL: boolean;
    r: number;
    rv: number;
    prevR: number;
    shutR: boolean;
    reset(openL?: number, openR?: number): void;
    carry(prev: LashSpring): void;
    /** detect rapid blink-open completion once per frame and impart damped overshoot impulse */
    trigger(dt: number, openL: number, openR: number, active: boolean, gain: number, physicsScale: number): void;
    /** advance damped harmonic oscillator by sub-step dt */
    step(dt: number): void;
}
