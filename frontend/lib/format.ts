const BYTES_PER_MB = 1_048_576;

/**
 * The upload limit in MB for display: the binary convention (AD-14), at most one decimal, a
 * Norwegian decimal comma (UX-DR-7). Rounded down, so the shown limit is never higher than the
 * real one (Story 2.4, D6).
 */
export function formatUploadLimitMb(bytes: number): string {
  return formatTenths(Math.floor((bytes * 10) / BYTES_PER_MB));
}

/**
 * A chosen file's size in MB for display, in the same convention but rounded up, so a file that
 * is not empty never shows 0 (Story 2.5, D5). Display only: checks use the exact bytes.
 */
export function formatFileSizeMb(bytes: number): string {
  return formatTenths(Math.ceil((bytes * 10) / BYTES_PER_MB));
}

function formatTenths(tenths: number): string {
  return String(tenths / 10).replace(".", ",");
}
