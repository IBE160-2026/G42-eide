import type { ErrorCode, LimitKind, StatusLimits } from "./contracts";
import { formatUploadLimitMb } from "./format";
import type { GenerateOutcome } from "./generate";

/*
 * The real-mode error texts (Story 2.8, D2): the approved strings from EXPERIENCE.md → "Error
 * headline + action per code", character for character. Pure.
 *
 * - Group `file`: the six file codes (Invalid file, Too big, Too little content, UX-DR-34). The
 *   file is marked, and only a new file leaves the error (Story 2.8, D4, D5).
 * - Group `interim`: every other failure keeps Story 2.6's interim texts (spec 2.6 D12) until
 *   Story 2.9 gives the Temporary, Hard-stop and Reload-required groups their own.
 * - The backend `message` is the detail line, plain text, only for a code of the closed list and
 *   only when it is not empty. Numbers come from `/api/status`, never from the text.
 */

/** Every way a pass can fail; `interrupted` is the provider's own (spec 2.6 D11). */
export type RealFailure = Exclude<GenerateOutcome, { kind: "success" }> | { kind: "interrupted" };

export type RealErrorGroup = "file" | "interim";

export interface RealErrorView {
  headline: string;
  action: string;
  /** The backend `message`, shown as the muted detail line; `null` when there is none. */
  detail: string | null;
  group: RealErrorGroup;
}

const ONE_LECTURE = "Prøv med én forelesning om gangen.";

const TOO_LARGE: Readonly<Record<LimitKind, (limits: StatusLimits) => string>> = {
  bytes: (limits) => `Filen er større enn ${formatUploadLimitMb(limits.max_upload_bytes)} MB.`,
  pages: (limits) => `PDF-en har mer enn ${limits.max_pdf_pages} sider.`,
  characters: () => "Dokumentet inneholder for mye tekst.",
  tokens: () => "Dokumentet inneholder for mye tekst.",
};

const FILE_TEXTS: Readonly<Partial<Record<ErrorCode, { headline: string; action: string }>>> = {
  unsupported_file_type: { headline: "Filtypen støttes ikke", action: "Velg en PDF- eller TXT-fil." },
  bad_text_encoding: {
    headline: "Tekstfilen kan ikke leses",
    action: "Lagre filen som UTF-8, eller velg en annen fil.",
  },
  unreadable_file: {
    headline: "Filen kan ikke åpnes",
    action: "PDF-en kan være skadet eller passordbeskyttet. Velg en annen fil.",
  },
  no_extractable_text: {
    headline: "Fant ingen lesbar tekst",
    action: "Skannede PDF-er og sider med bare bilder støttes ikke. Velg en PDF med tekst du kan markere.",
  },
  insufficient_content: {
    headline: "For lite innhold",
    action: "Dokumentet har for lite fagstoff til et fullt studiesett. Velg et dokument med mer innhold.",
  },
};

const INTERIM = { headline: "Noe gikk galt", action: "Last inn siden på nytt, og prøv igjen." };

/** Whether the failure is one of the six file codes, so a new file leaves it (Story 2.8, D5). */
export function isFileFailure(failure: RealFailure): boolean {
  if (failure.kind !== "error") return false;
  if (failure.code === "file_too_large") return failure.limit !== undefined;
  return Object.hasOwn(FILE_TEXTS, failure.code);
}

/** The texts and group of a failure. */
export function realErrorView(failure: RealFailure, limits: StatusLimits): RealErrorView {
  const detail = failure.kind === "error" && failure.message !== "" ? failure.message : null;
  if (failure.kind === "error" && isFileFailure(failure)) {
    if (failure.code === "file_too_large" && failure.limit !== undefined) {
      const action = `${TOO_LARGE[failure.limit](limits)} ${ONE_LECTURE}`;
      return { headline: "Dokumentet er for stort", action, detail, group: "file" };
    }
    const text = FILE_TEXTS[failure.code];
    if (text !== undefined) return { ...text, detail, group: "file" };
  }
  return { ...INTERIM, detail, group: "interim" };
}
