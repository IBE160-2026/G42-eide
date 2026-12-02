import { fileKind } from "./file-check";
import { apiBaseUrl } from "./status";

/*
 * The PDF sources for page links: in demo mode (Story 1.17, D4) and in real mode (Story 2.7).
 *
 * The bundled sample PDF is served read-only by the backend (`GET /api/demo/sample.pdf`,
 * Story 1.14, AD-13). The base URL comes from `apiBaseUrl()`, so it keeps that helper's
 * behaviour: `NEXT_PUBLIC_API_BASE_URL` trimmed and without one trailing slash, and
 * `http://127.0.0.1:8000` when the variable is missing or empty.
 *
 * Real mode never uses this source (D3): it has the student's own file as an object URL
 * (`createPdfUrl`), or no links.
 */
export function demoPdfSource(): string {
  return `${apiBaseUrl()}/api/demo/sample.pdf`;
}

/**
 * A new object URL for the student's own PDF; `null` (no links) for another kind of file or if
 * the browser cannot make one. The caller owns the URL and must revoke it.
 *
 * The type is forced: a `File`'s own type comes from the operating system's settings, and an
 * object URL with the type `text/html` would run as a page in the app's origin (R353-01). The
 * blob refers to the file; nothing is read, and it is not a copy: if the file changes on disk,
 * the URL stops working.
 */
export function createPdfUrl(file: File): string | null {
  if (fileKind(file.name) !== "PDF") return null;
  try {
    return URL.createObjectURL(new Blob([file], { type: "application/pdf" }));
  } catch {
    return null;
  }
}
