import type { Syllable } from './syllables.js';
/** the syllables of a line of Chinese (lang 'zh' or 'zh-…'; without lang, a line with Chinese characters and no kana is
 *  taken as Chinese), or null: another language, a word in Latin letters, nothing to say */
export declare function syllablesOf(text: string, lang?: string): Promise<Syllable[] | null>;
