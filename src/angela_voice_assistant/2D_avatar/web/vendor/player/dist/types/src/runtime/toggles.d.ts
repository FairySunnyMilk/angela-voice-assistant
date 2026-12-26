import type { Labels, ToggleDef } from './model.js';
/** how long a slot takes to fade in or out (s) */
export declare const TOGGLE_FADE = 0.18;
/** what a toggle layer's `show` carries (`{ "x_toggle": 1 }`) so a player before 0.7, which knows no toggles, keeps it
 *  hidden (no expression of that name) instead of drawing every variant at once. This one leaves it out */
export declare const TOGGLE_SENTINEL = "x_toggle";
/** a slot of the loaded model: on at load (defaultOn: the first of a group that says so), its names by language and
 *  the one in the player's (label), its key 1-9. Whether it is on now: player.toggles */
export interface ToggleInfo {
    id: string;
    group: string | null;
    defaultOn: boolean;
    label?: string;
    labels?: Labels;
    hotkey?: string;
}
/** what of a layer its opacity here reads */
export interface ToggleLayerLike {
    toggle?: string;
    toggle_show?: Record<string, number>;
    show?: Record<string, number>;
    hide?: Record<string, number>;
}
/** one model's slots: each one's state and fade. A slot the model does not declare is off */
export declare class ToggleStore {
    private slots;
    private byId;
    private target;
    private shown;
    constructor(decls?: readonly ToggleDef[]);
    get size(): number;
    list(): Omit<ToggleInfo, 'label'>[];
    /** current target state map (id -> on/off), suitable for PlaybackPose and Player.toggles */
    state(): Record<string, boolean>;
    /** current rendered alpha (0..1) of a toggle slot */
    alpha(id: string): number;
    /** switch one slot on or off, enforcing group mutual exclusivity; returns false if unknown */
    set(id: string, on: boolean, immediate?: boolean): boolean;
    /** apply a batch of toggle states deterministically (off first, then on respecting group exclusivity) */
    setMany(patch: Record<string, boolean>, immediate?: boolean): void;
    /** carry active toggle targets from a previous Puppet load while preserving group exclusivity */
    carry(prev: ToggleStore): void;
    /** advance smooth fade alphas by dt seconds */
    step(dt: number): void;
    /** a layer's opacity (0..1): its slot's (`toggle`) times its expressions' (`show`, `toggle_show`, each a weighted sum
     *  up to 1, and 1 less `hide`'s). A toggle layer's `show` leaves out the x_toggle sentinel, and shows whatever its
     *  expressions if that is all it holds */
    layerAlpha(L: ToggleLayerLike, exprOf: (id: string) => number): number;
}
