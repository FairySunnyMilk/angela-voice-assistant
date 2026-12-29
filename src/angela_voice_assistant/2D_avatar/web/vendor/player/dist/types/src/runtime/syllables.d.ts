/** a: a; ə: Chinese e, en, er (open, neither round nor spread); o, u: round lips; i, e, ü: spread lips */
export type Vowel = 'a' | 'ə' | 'o' | 'u' | 'i' | 'e' | 'ü';
export interface Syllable {
    /** its vowel */
    v: Vowel;
    /** the lips shut before it (b, p, m: 'lips'), or the lower lip touches the teeth (f, v: 'teeth') */
    close?: 'lips' | 'teeth';
    /** how it starts: with its vowel (also y, w), a soft consonant (m, n, l, r), or another consonant (the default) */
    onset?: 'vowel' | 'soft' | 'consonant';
    /** a pause comes before it (a comma, a full stop) */
    pause?: boolean;
    /** how long it is against the others (default 1) */
    w?: number;
}
type Table = {
    FIRST: number;
    TABLE: string;
};
/** the syllables of a line of Chinese (lang 'zh' or 'zh-…'; without lang, a line with Chinese characters and no kana is
 *  taken as Chinese), or null: another language, a word in Latin letters, nothing to say. Loads the table the first time */
export declare function syllablesOf(text: string, lang?: string): Promise<Syllable[] | null>;
/** lang says Chinese, or there is none and the line looks Chinese */
export declare function isChinese(text: string, lang?: string): boolean;
/** syllablesOf with the table at hand; null for a line with a word in Latin letters (no reading for it yet) */
export declare function zhSyllables(text: string, t: Table): Syllable[] | null;
export {};
