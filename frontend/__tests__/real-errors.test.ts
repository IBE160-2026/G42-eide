import { describe, expect, test } from "vitest";
import type { ErrorCode, LimitKind, StatusLimits } from "../lib/contracts";
import { classifyGenerateReply } from "../lib/generate";
import { isFileFailure, realErrorView } from "../lib/real-errors";
import type { RealFailure } from "../lib/real-errors";

/*
 * Story 2.8: the error texts and the outcome (rows FE2, FE13–FE15). Pure; synthetic values.
 */

const LIMITS: StatusLimits = { max_upload_bytes: 10_485_760, max_pdf_pages: 80, max_text_chars: 200_000 };
const ODD: StatusLimits = { max_upload_bytes: 11_010_048, max_pdf_pages: 3, max_text_chars: 5 };
const ONE = " Prøv med én forelesning om gangen.";
const INTERIM = ["Noe gikk galt", "Last inn siden på nytt, og prøv igjen."];

const error = (code: ErrorCode, message = "Melding.", limit?: LimitKind): RealFailure => ({
  kind: "error",
  code,
  message,
  ...(limit === undefined ? {} : { limit }),
});

const view = (failure: RealFailure, limits = LIMITS) => {
  const { headline, action, detail, group } = realErrorView(failure, limits);
  return [headline, action, detail, group];
};

describe("file_too_large per limit (FE2)", () => {
  test.each([
    ["bytes", LIMITS, `Filen er større enn 10 MB.${ONE}`],
    ["bytes", ODD, `Filen er større enn 10,5 MB.${ONE}`],
    ["pages", LIMITS, `PDF-en har mer enn 80 sider.${ONE}`],
    ["pages", ODD, `PDF-en har mer enn 3 sider.${ONE}`],
    ["characters", LIMITS, `Dokumentet inneholder for mye tekst.${ONE}`],
    ["characters", ODD, `Dokumentet inneholder for mye tekst.${ONE}`],
    ["tokens", LIMITS, `Dokumentet inneholder for mye tekst.${ONE}`],
    ["tokens", ODD, `Dokumentet inneholder for mye tekst.${ONE}`],
  ] as const)("%s with %j", (limit, limits, action) => {
    expect(view(error("file_too_large", "Melding.", limit), limits)).toEqual(["Dokumentet er for stort", action, "Melding.", "file"]);
  });

  test("characters and tokens show no number", () => {
    for (const limit of ["characters", "tokens"] as const) {
      expect(realErrorView(error("file_too_large", "", limit), ODD).action).not.toMatch(/\d/);
    }
  });
});

describe("groups and texts (FE1, FE3, FE14)", () => {
  test.each([
    ["unsupported_file_type", "Filtypen støttes ikke", "Velg en PDF- eller TXT-fil."],
    ["bad_text_encoding", "Tekstfilen kan ikke leses", "Lagre filen som UTF-8, eller velg en annen fil."],
    ["unreadable_file", "Filen kan ikke åpnes", "PDF-en kan være skadet eller passordbeskyttet. Velg en annen fil."],
    [
      "no_extractable_text",
      "Fant ingen lesbar tekst",
      "Skannede PDF-er og sider med bare bilder støttes ikke. Velg en PDF med tekst du kan markere.",
    ],
    [
      "insufficient_content",
      "For lite innhold",
      "Dokumentet har for lite fagstoff til et fullt studiesett. Velg et dokument med mer innhold.",
    ],
  ] as const)("%s", (code, headline, action) => {
    expect(view(error(code))).toEqual([headline, action, "Melding.", "file"]);
    expect(isFileFailure(error(code))).toBe(true);
  });

  test.each([
    "invalid_request",
    "demo_mode_no_uploads",
    "demo_not_enabled",
    "not_found",
    "method_not_allowed",
    "generation_in_progress",
    "ai_rate_limited",
    "internal_error",
    "ai_unavailable",
    "ai_output_invalid",
    "ai_credits_exhausted",
    "session_call_limit_reached",
  ] as const)("%s keeps the interim texts with its message", (code) => {
    expect(view(error(code))).toEqual([...INTERIM, "Melding.", "interim"]);
    expect(view(error(code, ""))).toEqual([...INTERIM, null, "interim"]);
    expect(isFileFailure(error(code))).toBe(false);
  });

  test.each([{ kind: "network" }, { kind: "invalid" }, { kind: "interrupted" }] as const)("%j: interim, no detail", (failure) => {
    expect(view(failure)).toEqual([...INTERIM, null, "interim"]);
    expect(isFileFailure(failure)).toBe(false);
  });

  test("file_too_large without a limit is not a file failure", () => {
    expect(isFileFailure(error("file_too_large"))).toBe(false);
    expect(view(error("file_too_large"))).toEqual([...INTERIM, "Melding.", "interim"]);
  });
});

describe("the message (FE13)", () => {
  test("empty: no detail line (Q5)", () => {
    expect(view(error("unreadable_file", ""))[2]).toBeNull();
    expect(view(error("file_too_large", "", "pages"))[2]).toBeNull();
  });

  test.each(["  To\nlinjer. ", "<b>x</b>", " "])("%j is kept exactly", (message) => {
    expect(view(error("insufficient_content", message))[2]).toBe(message);
  });
});

describe("the outcome feeds the texts (FE15)", () => {
  const reply = (body: unknown) => classifyGenerateReply(JSON.stringify(body));

  test.each(["bytes", "pages", "characters", "tokens"] as const)("file_too_large with %s", (limit) => {
    const outcome = reply({ error_code: "file_too_large", message: "M", limit });
    expect(outcome).toEqual({ kind: "error", code: "file_too_large", message: "M", limit });
    if (outcome.kind === "success") throw new Error("unexpected");
    expect(isFileFailure(outcome)).toBe(true);
  });

  test("internal_error keeps its reference; nothing else is kept", () => {
    expect(reply({ error_code: "internal_error", message: "M", reference_id: "0123abcd" })).toEqual({
      kind: "error",
      code: "internal_error",
      message: "M",
      referenceId: "0123abcd",
    });
    expect(reply({ error_code: "file_too_large", message: "M" })).toEqual({ kind: "invalid" });
    expect(reply({ error_code: "unknown_code", message: "MARKER" })).toEqual({ kind: "invalid" });
    expect(classifyGenerateReply("MARKER")).toEqual({ kind: "invalid" });
  });
});
