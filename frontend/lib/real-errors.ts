import type { ErrorCode, LimitKind, StatusLimits } from "./contracts";
import { formatUploadLimitMb } from "./format";
import type { GenerateOutcome } from "./generate";

/*
 * The error texts and groups (Story 2.8, D2; Story 2.9, D1, D3, D10): the approved strings from
 * EXPERIENCE.md → "Error headline + action per code", character for character, in one table that
 * the demo shares (`lib/demo-errors.ts`). Pure.
 *
 * Groups (UX-DR-34), in real mode:
 * - `file`: the six file codes. The file is marked; only a new file leaves the error.
 * - `temporary`: `generation_in_progress`, `ai_unavailable`, `ai_rate_limited`, `ai_output_invalid`,
 *   `internal_error` and a network failure. `Generer` is available again, for one explicit press,
 *   and a new file leaves the error. A retry may be a new paid call.
 * - `hardstop`: `ai_credits_exhausted`, `session_call_limit_reached`. `reload`: `invalid_request`,
 *   every other code, an unrecognised reply and an interrupted request. In both, the error stays
 *   until the page is reloaded, also after a new file (Story 2.9, Q1).
 * - The backend `message` is the detail line, plain text, only for a code of the closed list and
 *   only when it is not empty. Numbers come from `/api/status`, never from the text.
 */

/** Every way a pass can fail; `interrupted` is the provider's own (spec 2.6 D11). */
export type RealFailure = Exclude<GenerateOutcome, { kind: "success" }> | { kind: "interrupted" };

export type RealErrorGroup = "file" | "temporary" | "hardstop" | "reload";

export interface RealErrorView {
  headline: string;
  action: string;
  /** The backend `message`, shown as the muted detail line; `null` when there is none. */
  detail: string | null;
  group: RealErrorGroup;
}

export interface ErrorText {
  headline: string;
  action: string;
}

/** The fixed texts per code; `file_too_large` and `internal_error` are built below. */
export const ERROR_TEXTS: Readonly<Partial<Record<ErrorCode, ErrorText>>> = {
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
  generation_in_progress: {
    headline: "En generering pågår allerede",
    action: "Vent til den er ferdig – den kan være startet i en annen fane – og prøv igjen.",
  },
  ai_unavailable: {
    headline: "KI-tjenesten svarte ikke",
    action: "Tjenesten kan være treg eller utilgjengelig akkurat nå. Vent litt, og prøv igjen.",
  },
  ai_rate_limited: {
    headline: "For mange forespørsler",
    action: "Du har sendt for mange forespørsler på kort tid. Vent litt før du prøver igjen.",
  },
  ai_output_invalid: {
    headline: "Svaret besto ikke kvalitetskontrollen",
    action:
      "KI-svaret var ufullstendig eller manglet gyldige sidehenvisninger, så det vises ikke. Du kan prøve igjen.",
  },
  ai_credits_exhausted: {
    headline: "KI-kreditten er brukt opp",
    action: "Det må fylles på kreditt i Anthropic-kontoen. Last deretter inn siden på nytt. Demoen fungerer fortsatt.",
  },
  session_call_limit_reached: {
    headline: "Grensen for KI-kall er nådd",
    action:
      "Appen har en grense for antall KI-kall per oppstart for å beskytte budsjettet. Start serveren på nytt, og last inn siden på nytt.",
  },
  invalid_request: { headline: "Forespørselen var ugyldig", action: "Last inn siden på nytt, og prøv igjen." },
};

export const INTERNAL_ERROR_HEADLINE = "Noe gikk uventet galt";

/** `internal_error`'s action with its reference. */
export function internalErrorAction(referenceId: string): string {
  return `Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: ${referenceId}.`;
}

export const NETWORK_TEXT: ErrorText = {
  headline: "Mistet kontakten med serveren",
  action: "Sjekk at serveren kjører, og prøv igjen.",
};

export const UNKNOWN_TEXT: ErrorText = { headline: "Noe gikk galt", action: "Last inn siden på nytt, og prøv igjen." };

const ONE_LECTURE = "Prøv med én forelesning om gangen.";

const TOO_LARGE: Readonly<Record<LimitKind, (limits: StatusLimits) => string>> = {
  bytes: (limits) => `Filen er større enn ${formatUploadLimitMb(limits.max_upload_bytes)} MB.`,
  pages: (limits) => `PDF-en har mer enn ${limits.max_pdf_pages} sider.`,
  characters: () => "Dokumentet inneholder for mye tekst.",
  tokens: () => "Dokumentet inneholder for mye tekst.",
};

/** AD-11's closed list by group: a record, so the type checker refuses a missing code. */
const GROUPS: Readonly<Record<ErrorCode, RealErrorGroup>> = {
  unsupported_file_type: "file",
  bad_text_encoding: "file",
  unreadable_file: "file",
  no_extractable_text: "file",
  file_too_large: "file",
  insufficient_content: "file",
  generation_in_progress: "temporary",
  ai_unavailable: "temporary",
  ai_rate_limited: "temporary",
  ai_output_invalid: "temporary",
  internal_error: "temporary",
  ai_credits_exhausted: "hardstop",
  session_call_limit_reached: "hardstop",
  invalid_request: "reload",
  demo_mode_no_uploads: "reload",
  demo_not_enabled: "reload",
  not_found: "reload",
  method_not_allowed: "reload",
};

/** The group of a failure. A code without the part its texts need is not trusted. */
export function failureGroup(failure: RealFailure): RealErrorGroup {
  if (failure.kind === "network") return "temporary";
  if (failure.kind !== "error" || !Object.hasOwn(GROUPS, failure.code)) return "reload";
  if (failure.code === "file_too_large" && failure.limit === undefined) return "reload";
  if (failure.code === "internal_error" && failure.referenceId === undefined) return "reload";
  return GROUPS[failure.code];
}

/** Whether the failure is one of the six file codes (Story 2.8, D5). */
export function isFileFailure(failure: RealFailure): boolean {
  return failureGroup(failure) === "file";
}

/** Whether one explicit press of `Generer` may start a new pass (Story 2.9, D5): Temporary only. */
export function canRetry(failure: RealFailure): boolean {
  return failureGroup(failure) === "temporary";
}

/** Whether a new file leaves the error for S2 (Story 2.8, D5; Story 2.9, D6). */
export function clearsOnNewFile(failure: RealFailure): boolean {
  const group = failureGroup(failure);
  return group === "file" || group === "temporary";
}

/** The texts and group of a failure. */
export function realErrorView(failure: RealFailure, limits: StatusLimits): RealErrorView {
  const group = failureGroup(failure);
  if (failure.kind === "network") return { ...NETWORK_TEXT, detail: null, group };
  if (failure.kind !== "error") return { ...UNKNOWN_TEXT, detail: null, group };
  const detail = failure.message === "" ? null : failure.message;
  if (failure.code === "file_too_large" && failure.limit !== undefined) {
    const action = `${TOO_LARGE[failure.limit](limits)} ${ONE_LECTURE}`;
    return { headline: "Dokumentet er for stort", action, detail, group };
  }
  if (failure.code === "internal_error" && failure.referenceId !== undefined) {
    return { headline: INTERNAL_ERROR_HEADLINE, action: internalErrorAction(failure.referenceId), detail, group };
  }
  // `file_too_large` without a limit and `internal_error` without a reference have no entry.
  const text = Object.hasOwn(ERROR_TEXTS, failure.code) ? ERROR_TEXTS[failure.code] : undefined;
  return { ...(text ?? UNKNOWN_TEXT), detail, group };
}
