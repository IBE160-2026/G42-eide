import type { DetailLevel, ErrorCode, GenerationResponse, LimitKind, OutputLanguage } from "./contracts";
import { isErrorEnvelope } from "./demo";
import { isGenerationResponse } from "./generation";
import { apiBaseUrl } from "./status";

/*
 * The generation request and its reply (Story 2.6, D2, D4, D6; Story 2.8, D1).
 *
 * - One `fetch` per call; no retry and no timer. A pass that has started in the backend goes on
 *   even if the request is aborted.
 * - No headers are set: the browser writes the multipart boundary, and the request needs no
 *   CORS preflight. Redirects are refused, so the document goes nowhere else.
 * - The body decides, never the HTTP status (AD-11), and the whole body is checked before
 *   anything of it is used. Nothing of an exception or of an unrecognised reply is kept.
 * - The outcome keeps what the texts need: an envelope's code, `message`, `limit` and reference;
 *   whether the connection failed (`network`) or the reply was not recognised (`invalid`).
 *
 * KNOWN LIMITATION (D9): the browser itself may send a POST again on a connection that is
 * closed before any reply. Page code can neither see nor prevent that.
 */

/** Shown in S3, and announced once per generation. */
export const GENERATE_LOADING_TEXT = "Lager studiemateriell … Dette kan ta opptil to minutter.";
/** The id of the failure state's action text; `Generer` is described by it. */
export const GENERATE_ERROR_ACTION_ID = "real-error-action";

/** The settings as submitted: a snapshot, kept with the results. */
export interface SubmittedSettings {
  language: OutputLanguage;
  level: DetailLevel;
  courseCode: string;
}

/**
 * `error`: a valid envelope with a code of the closed list; `message` is the backend's own text,
 * possibly empty. `network`: no reply could be read. `invalid`: anything else, including an
 * unknown code.
 */
export type GenerateOutcome =
  | { kind: "success"; response: GenerationResponse }
  | { kind: "error"; code: ErrorCode; message: string; limit?: LimitKind; referenceId?: string }
  | { kind: "network" }
  | { kind: "invalid" };

const INVALID: GenerateOutcome = { kind: "invalid" };
const NETWORK: GenerateOutcome = { kind: "network" };

/** AD-11's closed list: a record, so the type checker refuses a missing or an extra code. */
const KNOWN_CODES: Readonly<Record<ErrorCode, true>> = {
  unsupported_file_type: true,
  bad_text_encoding: true,
  unreadable_file: true,
  no_extractable_text: true,
  invalid_request: true,
  demo_mode_no_uploads: true,
  demo_not_enabled: true,
  not_found: true,
  method_not_allowed: true,
  generation_in_progress: true,
  file_too_large: true,
  insufficient_content: true,
  ai_rate_limited: true,
  internal_error: true,
  ai_unavailable: true,
  ai_output_invalid: true,
  ai_credits_exhausted: true,
  session_call_limit_reached: true,
};

/** Exactly the backend's four parts; an empty course code means unset. */
export function generateForm(file: File, settings: SubmittedSettings): FormData {
  const form = new FormData();
  form.append("file", file);
  form.append("course_code", settings.courseCode);
  form.append("detail_level", settings.level);
  form.append("output_language", settings.language);
  return form;
}

/** Only a complete, valid real-mode reply is a success. Pure. */
export function classifyGenerateReply(text: string): GenerateOutcome {
  let body: unknown;
  try {
    body = JSON.parse(text);
  } catch {
    return INVALID;
  }
  if (isErrorEnvelope(body)) {
    if (!Object.hasOwn(KNOWN_CODES, body.error_code)) return INVALID;
    return {
      kind: "error",
      code: body.error_code as ErrorCode,
      message: body.message,
      ...(body.limit === undefined ? {} : { limit: body.limit }),
      ...(body.reference_id === undefined ? {} : { referenceId: body.reference_id }),
    };
  }
  if (isGenerationResponse(body) && body.mode === "real") return { kind: "success", response: body };
  return INVALID;
}

/** Sends the file and the settings once. Never throws. */
export async function requestGenerate(
  file: File,
  settings: SubmittedSettings,
  signal: AbortSignal,
): Promise<GenerateOutcome> {
  try {
    const response = await fetch(`${apiBaseUrl()}/api/generate`, {
      method: "POST",
      body: generateForm(file, settings),
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
      signal,
    });
    return classifyGenerateReply(await response.text());
  } catch {
    return NETWORK;
  }
}
