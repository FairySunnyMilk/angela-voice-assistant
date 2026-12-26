/** a layer's images, as they came in */
export interface LayerImages {
    main: HTMLImageElement;
    frames: HTMLImageElement[];
    mask?: HTMLImageElement;
    talk?: HTMLImageElement;
    brows?: HTMLImageElement;
}
/** where load() finds a model: its model.json, the folder its images are read from, and the query every file carries
 *  (a token, where there is no login) */
export declare function locate(baseUrl: string): {
    file: string;
    base: string;
    query: string;
};
/** textures.bin of the model at baseUrl at its images' version (tex), as load() asks for it: a page that knows the
 *  version beforehand can start fetching it before the player loads */
export declare function packUrl(baseUrl: string, tag: string): string;
/** textures.bin: the header's length (4 bytes, little-endian), the header (JSON {path: [offset,
 *  length]}, and tex: the images' version), the files. null when it is not there or unreadable: the files are then
 *  fetched one by one */
export declare function loadPack(url: string, signal?: AbortSignal): Promise<Map<string, Blob> | null>;
/** an image from the pack (or a file the user picked), decoded like any other (the same Image path, so the textures come
 *  out the same) */
export declare function loadBlob(b: Blob): Promise<HTMLImageElement>;
/** an image that can be called off: fetched, then decoded like any other */
export declare function fetchImage(src: string, signal: AbortSignal): Promise<HTMLImageElement>;
export declare function loadImage(src: string): Promise<HTMLImageElement>;
