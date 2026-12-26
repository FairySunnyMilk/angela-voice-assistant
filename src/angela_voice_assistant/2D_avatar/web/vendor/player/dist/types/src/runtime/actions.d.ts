import { type Params } from './params.js';
import { type Track } from './keys.js';
/** the keyed moves, by the emotion they were made for (a chat's mapping is the page's):
 *  happy: perk (two little bobs, chin up), lean (head tilted, leaning in), wink (one-eye wink, head tilted);
 *  shy: fidget (a small sway, eyes down), turnAway (the face turns aside, the eyes come back at the end);
 *  surprised: startle (head back, brows up), gasp (brows high, small round 'o' mouth), blinks (two quick blinks, then a little bob);
 *  sad: droop (the head sinks slowly with a long breath out), downcast (eyes down and aside);
 *  angry: huff (turns away, chin up, a look back), glare (head down, eyes up from under the brows);
 *  thinking: ponder (eyes up and aside, the head tilts), skeptical (asymmetric brows, half-lidded side glance);
 *  proud/amused: smug (one brow raised, asymmetric half-lid, chin up);
 *  impact: flinch (tight squeeze-shut eyes, crouch recoil, then crisp reopen);
 *  and for any of them: bounce (a small jump: on the ground only its crouches), tremble (a quick small shiver), sigh (a
 *  breath in, the head drops with it out), bow (a shallow bow, eyes shut), laugh (head back, eyes narrowed, a few giggling
 *  bobs), lookAway (the eyes and a little of the head aside), approach (comes a little closer: the picture grows),
 *  stepBack (draws back: the picture shrinks, the head back, brows up), squint (a narrowed, half-lidded look), closeEyes
 *  (eyes shut a moment, the head tilted) */
export type KeyedId = 'perk' | 'lean' | 'fidget' | 'turnAway' | 'startle' | 'blinks' | 'droop' | 'downcast' | 'huff' | 'glare' | 'ponder' | 'bounce' | 'tremble' | 'sigh' | 'bow' | 'laugh' | 'lookAway' | 'approach' | 'stepBack' | 'squint' | 'closeEyes' | 'wink' | 'smug' | 'skeptical' | 'gasp' | 'flinch';
export type ActionId = 'nod' | 'shake' | 'tilt' | 'hop' | 'shy' | KeyedId | 'away';
/** a keyed move: tracks of offsets that start and end at 0. Angles in degrees, as the curves': the head at most 16
 *  (the idle's moves' reach: 2D turns read well within about 15), the body at most 4. brow adds to both brows, browL/browR
 *  to one (swapped on side -1); eye adds to both eyes' opening (-1 shuts them), eyeL/eyeR to one (swapped on side -1);
 *  mouthOpen/vowel play only when the character is not talking; the gaze sideways at most 0.78 (the idle's: further cuts
 *  the iris), y moves the picture (a share of its height, up; on the ground only its dips, which crouch), s scales it
 *  (added to 1, at most 0.06 either way: closer, further). Each plays on a side picked at random: every X and Z track's
 *  sign, and L/R tracks swapped. wholeEye: its eye track is blinks (or eyes shut a moment), which a weaker strength never
 *  makes half-shut. usesFace: briefly ducks 2D overlay expression patches so the live eyes/mouth of this move stay visible */
type Keyed = {
    dur: number;
    wholeEye?: boolean;
    usesFace?: boolean;
    tracks: Partial<Record<'angleX' | 'angleY' | 'angleZ' | 'bodyX' | 'bodyZ' | 'eyeBallX' | 'eyeBallY' | 'brow' | 'browL' | 'browR' | 'eye' | 'eyeL' | 'eyeR' | 'mouthOpen' | 'vowel' | 'breath' | 'y' | 's', Track>>;
};
export declare const KEYED: Record<KeyedId, Keyed>;
/** add a keyed move's gaze (ax, ay: ActionPlayer.gaze) to where the eyes look in P, as far as the idle's ellipse, or as
 *  far as they already look when that is further (a webcam's look, the 'turn' idle's, is not pulled in). Only the
 *  move's share is cut, so with none P is unchanged: added straight, downcast's eyes down on a look down went to 1, and
 *  twice the ellipse with a look aside */
export declare function addGaze(P: Params, ax: number, ay: number): void;
export declare class ActionPlayer {
    /** out: seconds since it was replaced by the same action pressed again (it fades out over 0.15 s), else -1 */
    private playing;
    /** away: on; auto: entered because no face was seen (leaves by itself when one is back) */
    away: boolean;
    auto: boolean;
    /** how far into the away pose (0..1) */
    awayW: number;
    /** how strongly a live-face move (wink, flinch, gasp, smug, skeptical) ducks 2D overlay expressions (0..1) */
    faceW: number;
    /** character is talking this frame: a move's mouthOpen / vowel tracks give way to the lip sync, and come back only
     *  after a moment of quiet (none for 0.15 s, all after 0.3 s), so the closed frames between syllables don't let them in */
    speaking: boolean;
    /** how long it has been quiet, as a share of 0.3 s */
    private quiet;
    private off;
    y: number;
    /** the picture's scale this frame (approach, stepBack): 1 when no move scales it */
    s: number;
    /** the keyed moves' gaze this frame, a share of update()'s eyeBallX / eyeBallY: a player that keeps the gaze in the
     *  idle's ellipse takes it out of those and adds it with addGaze (the five moves of 0.7.2 keep theirs as they were) */
    readonly gaze: {
        x: number;
        y: number;
    };
    /** the character stands on a ground line (a full-body model): the hop lands with a dip */
    grounded: boolean;
    play(id: ActionId, strength?: number): void;
    setAway(on: boolean, auto?: boolean): void;
    get busy(): boolean;
    /** offsets to add this frame; `y` holds the vertical move */
    update(dt: number): Partial<Params>;
    /** the away pose at time t (breathing slower than awake) */
    awayPose(t: number): Partial<Params>;
}
export {};
