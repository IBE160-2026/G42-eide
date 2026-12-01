import { formatUploadLimitMb } from "./format";

/*
 * The browser pre-check of a chosen file (Story 2.5, D3; UX-DR-16): for convenience only
 * (AR-3). It looks at the name and the exact size in bytes, never at the contents or the
 * browser's MIME type; a passed check says nothing about what the file contains. The backend
 * checks everything again.
 */

export type FileKind = "PDF" | "TXT";
export type FileProblem = "type" | "size";

/** The backend's name rule: the text after the last dot, if something precedes the dot. */
export function fileKind(name: string): FileKind | null {
  const dot = name.lastIndexOf(".");
  if (dot <= 0) return null;
  switch (name.slice(dot + 1).toLowerCase()) {
    case "pdf":
      return "PDF";
    case "txt":
      return "TXT";
    default:
      return null;
  }
}

/** The first problem (type before size), or `null`. Exactly the limit is allowed. */
export function checkFile(file: { name: string; size: number }, maxBytes: number): FileProblem | null {
  if (fileKind(file.name) === null) return "type";
  return file.size > maxBytes ? "size" : null;
}

/** The approved text for the file's problem, or `null`. */
export function fileProblemText(file: { name: string; size: number }, maxBytes: number): string | null {
  switch (checkFile(file, maxBytes)) {
    case "type":
      return "Bare PDF- og TXT-filer støttes.";
    case "size":
      return `Filen er større enn ${formatUploadLimitMb(maxBytes)} MB. Velg en mindre fil.`;
    case null:
      return null;
  }
}
