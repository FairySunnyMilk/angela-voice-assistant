/** one file entry of a ZIP's central directory: its name as unzip() keys it, its claimed size, where its record is */
export interface ZipListing {
    name: string;
    usize: number;
    rec: [number, number];
}
/** the file entries of a ZIP's central directory, nothing inflated; refused as unzip() would refuse the whole package
 *  (ZIP64, too many entries, a damaged directory, a path outside the package, a name twice) */
export declare function listZip(zip: Blob, signal?: AbortSignal): Promise<{
    entries: ZipListing[];
    cdOff: number;
}>;
/** the same package with a central directory naming only `keep`: the entries' bytes are the original's (Blob slices,
 *  nothing copied), so unzip() reads and checks each one exactly as it would in the whole package */
export declare function zipOf(zip: Blob, listing: {
    entries: ZipListing[];
    cdOff: number;
}, keep: Set<string>): Blob;
