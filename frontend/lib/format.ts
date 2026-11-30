const BYTES_PER_MB = 1_048_576;

/**
 * The upload limit in MB for display: the binary convention (AD-14), at most one decimal, a
 * Norwegian decimal comma (UX-DR-7). Rounded down, so the shown limit is never higher than the
 * real one (Story 2.4, D6).
 */
export function formatUploadLimitMb(bytes: number): string {
  const tenths = Math.floor((bytes * 10) / BYTES_PER_MB);
  return String(tenths / 10).replace(".", ",");
}
