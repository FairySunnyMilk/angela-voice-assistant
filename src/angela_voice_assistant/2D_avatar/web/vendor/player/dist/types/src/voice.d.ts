import { type ClipHooks } from './runtime/speech.js';
import { VowelCue } from './runtime/vowel.js';
import type { Syllable, Vowel } from './runtime/syllables.js';
import { syllablesOf } from './runtime/read.js';
import type { Host } from './base.js';
export type { ClipHooks, Syllable, Vowel };
export { syllablesOf };
/** say()'s options: the hooks, and the clip's text */
export interface SayOptions extends ClipHooks {
    /** what the clip says. Chinese for now: the mouth makes each syllable's vowel and shuts before b, p, m, f, where the
     *  text fits the sound (a clip decoded whole, not one that streams in); otherwise, and for other languages, the mouth
     *  follows the sound alone, as without it */
    text?: string;
    /** the text's language (BCP 47, like 'zh-CN'). Without it, text with Chinese characters and no kana counts as Chinese */
    lang?: string;
    /** the clip's syllables, instead of text: for a language the player does not read yet, or a reading of your own */
    syllables?: Syllable[];
}
/** mouthTrack()'s options: the clip's text, as for say(), and the voice's balance so far */
export interface MouthTrackOptions extends Pick<SayOptions, 'text' | 'lang' | 'syllables'> {
    /** the voice's balance so far, for the clips of one voice in order, as say() carries it from one clip to the next: a
     *  `VowelCue` (from `@livliv-dev/player/runtime`) as it stands before this clip. Read, not changed. Without it, the
     *  clip is the voice's first */
    cue?: VowelCue;
}
/** the mouth for a clip, frame by frame from its first sample */
export interface MouthTrack {
    /** frames per second: 100 */
    fps: number;
    /** how open the mouth is, 0..1, per frame: frame i is shown at i / fps seconds into the clip (it leads the sound by
     *  30 ms, as say()'s does). Between two frames, say() eases linearly */
    open: Float32Array;
    /** the vowel's shape per frame: -1 round (o, u) .. 1 wide (i, e), 0 neither */
    vowel: Float32Array;
}
export interface LipSyncOptions {
    /** how much the voice also moves the head, brows and eyes: 0 (off) .. 2, default 1. Not while a face is tracked */
    motion?: number;
    /** hop a little on syllables, like a PNGTuber (default false) */
    bounce?: boolean;
}
export interface LipSync {
    /** the mouth openness the voice gives now, 0..1 */
    readonly level: number;
    /** mouth sensitivity (default 1), times the character's own (its tuning's `mouth`) */
    gain: number;
    /** stops listening (a stream or element you passed in stays yours, and keeps playing) */
    stop(): void;
}
export interface Speech {
    /** queues a clip (a URL, audio bytes, or a fetch Response, which starts playing before it has all come); it plays
     *  right after the ones before it. options: its text (see SayOptions), and hooks told when it starts being heard, then
     *  once when it ends or fails */
    say(clip: string | Blob | ArrayBuffer | Response, options?: SayOptions): void;
    /** playback volume, 0..1 (default 1); 0 still plays on time, so lip sync and hooks go on */
    volume: number;
    /** the mouth openness the voice gives now, 0..1 (a level meter) */
    readonly level: number;
    /** the vowel's shape now: -1 round (o, u) .. 1 wide (i, e), 0 neither */
    readonly vowel: number;
    /** the voice as it plays, after the volume, for a call or a recording: null before unlock(), then the same stream
     *  until dispose(), which ends its tracks. Only this speech's voice */
    readonly stream: MediaStream | null;
    /** silence now: what plays stops, what is still loading is dropped */
    stop(): void;
    /** call inside a user gesture (a click, a key press) before the first say(), or browsers keep the sound blocked */
    unlock(): void;
    /** something is playing or still loading */
    readonly busy: boolean;
    /** called when the last clip has played */
    onIdle?: () => void;
    /** stops, and removes the lip sync from the player */
    dispose(): void;
}
/** Lip sync to live audio: the microphone (no source; asks for permission), a MediaStream, or an <audio> / <video>
 *  element. An element is routed through Web Audio for good once passed here (browsers allow it once per element): it
 *  keeps playing through the speakers after stop() */
export declare function startLipSync(player: Host, source?: MediaStream | HTMLMediaElement, options?: LipSyncOptions): Promise<LipSync>;
/** Speech clips with lip sync (TTS replies): say() queues each one */
export declare function createSpeech(player: Host, options?: LipSyncOptions): Speech;
/** The mouth that say() gives a clip with its text (see SayOptions), worked out ahead of time: for a video made frame by
 *  frame from a voice the page has as samples (one channel at `sampleRate`, as decoded). null where say() would follow
 *  the sound alone: the text is not one it reads, its syllables do not fit the sound, or the clip is silent or longer
 *  than 20 s. From the sound alone the runtime's `envelope` and `vowelTrack` make it (say() also shuts the mouth on the
 *  hum of m, n and ng) */
export declare function mouthTrack(samples: Float32Array, sampleRate: number, options: MouthTrackOptions): Promise<MouthTrack | null>;
