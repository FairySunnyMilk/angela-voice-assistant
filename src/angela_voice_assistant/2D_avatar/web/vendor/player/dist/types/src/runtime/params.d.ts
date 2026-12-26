export type Params = {
    angleX: number;
    angleY: number;
    angleZ: number;
    eyeLOpen: number;
    eyeROpen: number;
    eyeBallX: number;
    eyeBallY: number;
    browLY: number;
    browRY: number;
    mouthOpen: number;
    smile: number;
    /** the voice's vowel (vowel.ts): -1 round (o, u) .. +1 wide (i, e), 0 neither */
    vowel: number;
    bodyX: number;
    bodyZ: number;
    breath: number;
};
export declare const defaultParams: () => Params;
export declare const PARAM_RANGES: Record<keyof Params, [number, number]>;
export declare const smooth: (a: number, b: number, x: number) => number;
/** how opaque a 2D expression patch is drawn at its weight: hidden up to 0.3, whole from 0.7 */
export declare const patchAlpha: (w: number) => number;
/** the open eye's opacity (its patch, iris and highlights) at eye-open `open`. With the blink hand-over
 *  (Puppet.blinkHandover) it is drawn whole until it is squashed to a thin slit and goes between 0.06 and 0.03; without,
 *  it fades from 0.2 to 0.02 while the closed eye comes in under it, and the two half there showed the iris as a
 *  see-through grey smear for a few frames of every blink. The closed eye's own fade is the same either way */
export declare const eyeFade: (open: number, handover: boolean) => number;
/** how long a blink holds the eyes shut with the hand-over (s). The close takes 75 ms and its bottom is an instant: a
 *  frame (17 ms at 60 fps, 33 ms in a 30 fps recording) often missed it, and that blink never showed the closed eye.
 *  35 ms: every blink has a shut frame at 30 fps too */
export declare const BLINK_HOLD = 0.035;
/** a blink's eye-open value `t` s after it began: shut in 75 ms, held shut for `hold` s, open again in 120 ms */
export declare const blinkOpen: (t: number, hold?: number) => number;
/** profile.eyelids "open_shut" (FORMAT §5): a drawing with an open eye and a shut one only, whose half-closed lid would
 *  uncover skin it does not have. Each eye is drawn shut below this openness (after every squint), else wide open. A
 *  blink stays shut about 90 ms (5 frames at 60 fps); a narrowed look (look squint, a smile) stays open */
export declare const OPEN_SHUT_BELOW = 0.3;
/** whether a blink that began `t` s ago is over */
export declare const blinkOver: (t: number, hold?: number) => boolean;
/** user-facing "feel" settings (livliv.ai's feel sliders); 1 = default. nod scales up / down on top of turn. hair is how
 *  freely the hair swings; hairFront (the bangs' springs) and hairBack (long hair's, and the swinging pieces': chains)
 *  each take its place when set, so a model saved with hair alone moves both as before.
 *  blink, expr, mouth: how often the idle motion blinks, how readily face tracking reads a smile, how far face tracking
 *  and live lip sync open the mouth (the player reads these, not the renderer).
 *  gaze: the share of the iris's travel it uses, 0-1. Less shows less of what a far look uncovers in the whites and fixes
 *  none of it; above 1 only shows more, so it stops at 1.
 *  fringe: how far the bangs stand off the face, their depth times this (fringeScale): 0 lies on the face, more only up
 *  to FRINGE_MAX */
export type Tuning = {
    turn: number;
    nod: number;
    hair: number;
    blink: number;
    expr: number;
    mouth: number;
    breath: number;
    hairFront?: number;
    hairBack?: number;
    gaze: number;
    fringe?: number;
    /** the long hair's swing below the shoulders (SWAY), times hairBack: 0 is off (as before 0.6.0), 1 the default */
    hairSway?: number;
    /** long hair resting on the body (hairRestOf): the share of the head's motion that hair lying on the body below the neck
     *  gives up to the body's. 0 is as before 0.6.0; unset, the default */
    hairRest?: number;
    /** the soft parts' motion (rig.parts), a factor up to 2 (partsGain): 0 is off, a frame as without them */
    parts?: number;
    /** each kind's on top of it (partsGains: times parts, at most 2): the ears' swing and twitches, the cheeks' give, the
     *  masses' sway */
    partsEar?: number;
    partsCheek?: number;
    partsMass?: number;
    /** The effects below are off unless the model (its tuning) or the page (setTuning) turns them on: unset is 0, so a
     *  model that names none of them plays as before. 1 is the designed strength, 1.5 the most; none plays on a mascot
     *  (profile "mascot"). */
    /** the eyelashes' small bounce at the end of a blink, on a model with lid curves */
    lashBounce?: number;
    /** light and shade as the head and body turn: a gloss gliding over the bangs, shade on the far cheek and the far side
     *  of the body, and a little depth in the eye sockets */
    shading?: number;
    /** the bangs' soft shadow on the forehead */
    bangsShadow?: number;
    /** depth as the head turns: the face's (nose, cheeks, eye sockets, the far eye kept in shape; glasses stand off it), and
     *  the shoulders' twist. The face's is off on a model with keyforms, which draw the turn themselves */
    relief?: number;
    /** a full-body model's hem waves and flares (a skirt layer of its own drapes), and the waist leans into a turn */
    fullBodyWave?: number;
    /** the hair's left and right sides move on their own, with a wave along the strands */
    hairWave?: number;
    /** while talking and smiling, the eyes, brows and cheeks move a little with the mouth */
    talkCoupling?: number;
    /** the eyes' give when the head moves fast */
    eyeJelly?: number;
    /** a switch, 1 on (0 or unset off): the eye highlights (shine_* layers) follow the gaze, twinkle and stay on the iris
     *  through a half-blink, on a model without hair chains too (one with chains has had the first two all along) */
    eyeShine?: number;
};
export declare const defaultTuning: () => Tuning;
