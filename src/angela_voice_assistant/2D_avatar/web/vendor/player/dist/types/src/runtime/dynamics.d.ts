import { type Params, type Tuning } from './params.js';
import type { BodyAnchors, FullBody } from './fullbody.js';
/** How strong each effect is in a frame, from the tuning key it is named after: 0 unless the model or the page turns
 *  it on, at most 1.5 (1 is the designed strength).
 *  - `relief` is the face's depth and the glasses standing off it, none on a model with keyforms (they draw the turn
 *    themselves); `twist` the shoulders' twist, from the same key
 *  - `hem` and `waist` are full_body_wave's: the hem's wave and flare, the waist's lean into a turn
 *  - `shine` is a switch: 1 or 0 */
export interface Effects {
    lash: number;
    shading: number;
    shadow: number;
    relief: number;
    twist: number;
    hem: number;
    waist: number;
    hairWave: number;
    talk: number;
    jelly: number;
    shine: number;
}
export declare const NO_EFFECTS: Readonly<Effects>;
/** the effects a frame draws: none on a mascot, none at physicsScale 0 */
export declare function effectsOf(t: Tuning, mascot: boolean, keyforms: boolean, physicsScale: number): Readonly<Effects>;
/** a hair spring: one segment's offset from rest and its velocity (model px, px/s) */
export interface Spring2 {
    x: number;
    y: number;
    vx: number;
    vy: number;
}
export declare const makeSpring2: () => Spring2;
/** how a two-segment hair spring takes the head's motion: how hard the head's velocity throws its root (x, y), and how
 *  far its tip goes for the root's offset (x, y) */
export interface Throw {
    vx: number;
    vy: number;
    tipX: number;
    tipY: number;
}
/** the group chains (rig.hair) */
export declare const CHAIN_THROW: Throw;
export interface HairFieldState {
    frontL: [Spring2, Spring2];
    frontR: [Spring2, Spring2];
    sideL: [Spring2, Spring2];
    sideR: [Spring2, Spring2];
    backL: [Spring2, Spring2];
    backR: [Spring2, Spring2];
}
export interface EyeJelly {
    gx: number;
    gy: number;
    open: number;
    started: boolean;
    ix: number;
    ivx: number;
    iy: number;
    ivy: number;
    sq: number;
    vsq: number;
    sx: number;
    svx: number;
    sy: number;
    svy: number;
    sp: number;
    vsp: number;
    lo: number;
    vlo: number;
}
export declare const createEyeJelly: () => EyeJelly;
export declare const createHairField: () => HairFieldState;
export declare function cloneHairField(hf: HairFieldState): HairFieldState;
/** One step of a two-segment hair spring (`pair`: root, tip), springs [k1, c1] and [k2, c2]: the root pulled toward `wind` +
 *  `grav` (x) and thrown by the head's velocity (`vx`, `vy`) times `g` and `t`'s, and by its acceleration (`ax`, `ay`)
 *  times `drive`; the tip pulled toward the root's offset times `t`'s. `s` scales the throw; both are kept within `lim`
 *  (y: 0.6 `lim`) */
export declare function stepSpring2(pair: [Spring2, Spring2], dt: number, k1: number, c1: number, g: number, k2: number, c2: number, t: Throw, vx: number, vy: number, ax: number, ay: number, drive: number, wind: number, grav: number, s: number, lim: number): void;
/** Advance L/R independent dual-phase hair springs one physics substep. */
export declare function stepHairField(hf: HairFieldState, dt: number, time: number, P: Params, tuning: Tuning, hairRig: {
    front: number[];
    back: number[];
    side?: number[];
}, drive: number[] | undefined, windScale: number, lim: number, physicsScale: number, hairWave: number, vx: number, vy: number, dvAx: number, dvAy: number, fullBody?: boolean): void;
/** Sample L/R blended hair spring displacements into `out` [f0x,f0y,f1x,f1y, s0x,s0y,s1x,s1y, b0x,b0y,b1x,b1y].
 *  Single continuous C∞ function of `u = (x - head.cx) / head.rx` so `front_hair`, `side_hair`, `back_hair`,
 *  and `brows` stay pixel-locked across every seam. */
export declare function sampleHairLR(hf: HairFieldState, u: number, time: number, hairWave: number, sFront: number, sBack: number, baseFront: [Spring2, Spring2], baseSide: [Spring2, Spring2] | null, baseBack: [Spring2, Spring2], out: Float64Array): void;
/** True 3D facial height relief (in skull-radius z units) added inside `headXform` when turning/nodding.
 *  Includes gentle far-eye shape-preservation cushion (`sy` aware) so 3/4 turns give bold nose/mouth/cheek
 *  3D parallax WITHOUT squishing the far anime eye! Strictly 0 at rest (`sy === 0, sp === 0`). */
export declare function facialReliefZ(u: number, v: number, g: number, sy?: number): number;
/** Bridge-curved 3D eyeglass standoff depth (skull-radius z units): protrudes cleanly over the nose
 *  bridge (`u = 0`) and wraps smoothly back toward the temples (`|u| >= 0.72`) so the far lens rim
 *  never crowds the far eye during ±25 deg turns! */
export declare function glassesReliefZ(u: number, g: number): number;
/** Subtle 3D shoulder vertical twist during half-body torso yaw (near shoulder dips slightly, far rises).
 *  Strictly 0 when `yaw === 0` or `t <= 0`. */
export declare function shoulderTwistDy(u: number, t: number, yaw: number, headRy: number, gain: number): number;
/** Full-body 3D upper-torso turn hierarchy (`Head -> Shoulders/Chest -> Waist`):
 *  Adds true cylindrical chest/shoulder yaw projection (near shoulder opens & drops slightly, far shoulder
 *  foreshortens & rises smoothly) so full-body turns read with clear anatomical depth instead of a flat cutout.
 *  Strictly 0 when `yaw === 0` or `t <= 0`. */
export declare function fullBodyTorsoTwist(u: number, t: number, yaw: number, bw: number, headRy: number, g: number, out: [number, number]): void;
/** Advance Eye Jelly 2.0 damped springs one physics substep (strictly 0 when physicsScale === 0 or eyeJelly === 0). */
export declare function stepEyeJellyPair(jelly: Record<'L' | 'R', EyeJelly>, dt: number, P: Params, fw: number, headVx: number, headVy: number, physicsScale: number, eyeJelly: number): void;
export interface TalkCoupling {
    /** Gentle happy lower-eyelid squint reduction on eyeOpen (0..0.085) when smiling/talking warmly */
    eyeHappySquint: number;
    /** Sympathetic brow micro-lift (normalized brow units) on lively speech peaks */
    browSpeechLift: number;
    /** Subtle iris/pupil micro-dilation scale (1.0 at rest, up to ~1.035 on smile/speech + gentle breath pulse) */
    irisEmotionScale: number;
    /** Gentle cheek-puff upward micro-lift (model px) on the lower cheeks during speech/smile */
    cheekLiftPx: number;
}
/** VBridger-lite expressive coupling: speaking & smiling naturally engage lower eyelids, brows, cheeks & iris life.
 *  Strictly neutral (0 / 1.0) at rest (`mouthOpen=0, smile=0, time=0`) or when `physicsScale === 0`. */
export declare function computeTalkCoupling(P: Params, time: number, fh: number, physicsScale: number, talkCoupling: number): TalkCoupling;
/** Organic full-body skirt/dress/coat hem physics:
 *  - `splitLayer = false` (legacy single-layer `body` where skirt & legs share ONE PNG):
 *      keeps hem motion strictly within the leg-safe envelope (matching stock gentle sway + lateral wrist guard)
 *      so thighs NEVER bend like rubber noodles during animated swings!
 *  - `splitLayer = true` (dedicated separated `skirt` layer above independent `body`/legs layer):
 *      unlocks full 2.5D cloth bell rotation, traveling multi-pleat cloth wave, trailing-edge flare, and
 *      centrifugal hem lift with ZERO distortion to the straight legs underneath!
 *  - Always guarantees 0.000 px foot drift below `ankleY` and 0.000 px outer-wrist distortion outside `hem_x`. */
export declare function fullBodyHemWave(x: number, y: number, fb: FullBody, B: BodyAnchors, hemX: number, hemV: number, breath: number, bodyYaw: number, time: number, physicsScale: number, waveGain: number, out: [number, number], splitLayer?: boolean, skirtTopY?: number): void;
