import { describe, expect, test } from "vitest";
import type { ErrorCode, LimitKind, StatusLimits } from "../lib/contracts";
import { classifyGenerateReply } from "../lib/generate";
import { canRetry, clearsOnNewFile, failureGroup, isFileFailure, realErrorView } from "../lib/real-errors";
import type { RealFailure } from "../lib/real-errors";

/*
 * Story 2.8: the error texts and the outcome (rows FE2, FE13–FE15). Pure; synthetic values.
 */

const LIMITS: StatusLimits = { max_upload_bytes: 10_485_760, max_pdf_pages: 80, max_text_chars: 200_000 };
const ODD: StatusLimits = { max_upload_bytes: 11_010_048, max_pdf_pages: 3, max_text_chars: 5 };
const ONE = " Prøv med én forelesning om gangen.";
const INTERIM = ["Noe gikk galt", "Last inn siden på nytt, og prøv igjen."];
// Story 2.9, CC-29: the expected texts and group of every code that is not a file code.
const RELOAD = "Last inn siden på nytt, og prøv igjen.";
const OTHER: Record<string, [string, string, string]> = {
  invalid_request: ["Forespørselen var ugyldig", RELOAD, "reload"],
  demo_mode_no_uploads: [...INTERIM, "reload"] as [string, string, string],
  demo_not_enabled: [...INTERIM, "reload"] as [string, string, string],
  not_found: [...INTERIM, "reload"] as [string, string, string],
  method_not_allowed: [...INTERIM, "reload"] as [string, string, string],
  generation_in_progress: ["En generering pågår allerede", "Vent til den er ferdig – den kan være startet i en annen fane – og prøv igjen.", "temporary"],
  ai_rate_limited: ["For mange forespørsler", "Du har sendt for mange forespørsler på kort tid. Vent litt før du prøver igjen.", "temporary"],
  // Without its reference, `internal_error` is not trusted (Story 2.9, D1).
  internal_error: [...INTERIM, "reload"] as [string, string, string],
  ai_unavailable: ["KI-tjenesten svarte ikke", "Tjenesten kan være treg eller utilgjengelig akkurat nå. Vent litt, og prøv igjen.", "temporary"],
  ai_output_invalid: [
    "Svaret besto ikke kvalitetskontrollen",
    "KI-svaret var ufullstendig eller manglet gyldige sidehenvisninger, så det vises ikke. Du kan prøve igjen.",
    "temporary",
  ],
  ai_credits_exhausted: [
    "KI-kreditten er brukt opp",
    "Det må fylles på kreditt i Anthropic-kontoen. Last deretter inn siden på nytt. Demoen fungerer fortsatt.",
    "hardstop",
  ],
  session_call_limit_reached: [
    "Grensen for KI-kall er nådd",
    "Appen har en grense for antall KI-kall per oppstart for å beskytte budsjettet. Start serveren på nytt, og last inn siden på nytt.",
    "hardstop",
  ],
};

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
    const [headline, action, group] = OTHER[code];
    expect(view(error(code))).toEqual([headline, action, "Melding.", group]);
    expect(view(error(code, ""))).toEqual([headline, action, null, group]);
    expect(isFileFailure(error(code))).toBe(false);
  });

  test.each([
    [{ kind: "network" }, ["Mistet kontakten med serveren", "Sjekk at serveren kjører, og prøv igjen.", null, "temporary"]],
    [{ kind: "invalid" }, [...INTERIM, null, "reload"]],
    [{ kind: "interrupted" }, [...INTERIM, null, "reload"]],
  ] as const)("%j: interim, no detail", (failure, expected) => {
    expect(view(failure)).toEqual(expected);
    expect(isFileFailure(failure)).toBe(false);
  });

  test("file_too_large without a limit is not a file failure", () => {
    expect(isFileFailure(error("file_too_large"))).toBe(false);
    expect(view(error("file_too_large"))).toEqual([...INTERIM, "Melding.", "reload"]);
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

describe("groups, retry and the new-file rule for every failure (SE14)", () => {
  const CODES: [ErrorCode, string][] = [
    ["unsupported_file_type", "file"],
    ["bad_text_encoding", "file"],
    ["unreadable_file", "file"],
    ["no_extractable_text", "file"],
    ["insufficient_content", "file"],
    ["generation_in_progress", "temporary"],
    ["ai_unavailable", "temporary"],
    ["ai_rate_limited", "temporary"],
    ["ai_output_invalid", "temporary"],
    ["ai_credits_exhausted", "hardstop"],
    ["session_call_limit_reached", "hardstop"],
    ["invalid_request", "reload"],
    ["demo_mode_no_uploads", "reload"],
    ["demo_not_enabled", "reload"],
    ["not_found", "reload"],
    ["method_not_allowed", "reload"],
  ];
  const rules = (failure: RealFailure) => [failureGroup(failure), canRetry(failure), clearsOnNewFile(failure), isFileFailure(failure)];
  const expected = (group: string) => [group, group === "temporary", group === "file" || group === "temporary", group === "file"];

  test.each(CODES)("%s is %s", (code, group) => {
    expect(rules(error(code))).toEqual(expected(group));
  });

  test.each(["bytes", "pages", "characters", "tokens"] as const)("file_too_large with %s is file", (limit) => {
    expect(rules(error("file_too_large", "M", limit))).toEqual(expected("file"));
  });

  test("internal_error with its reference is Temporary, with the reference in the action", () => {
    const failure: RealFailure = { kind: "error", code: "internal_error", message: "", referenceId: "0123abcd" };
    expect(rules(failure)).toEqual(expected("temporary"));
    expect(view(failure)).toEqual([
      "Noe gikk uventet galt",
      "Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: 0123abcd.",
      null,
      "temporary",
    ]);
  });

  test.each([
    [{ kind: "network" }, "temporary"],
    [{ kind: "invalid" }, "reload"],
    [{ kind: "interrupted" }, "reload"],
    [error("file_too_large"), "reload"],
    [error("internal_error"), "reload"],
    [{ kind: "error", code: "toString" as ErrorCode, message: "x" }, "reload"],
  ] as const)("%j is %s", (failure, group) => {
    expect(rules(failure as RealFailure)).toEqual(expected(group));
  });

  test("Hard-stop texts show no number", () => {
    for (const code of ["ai_credits_exhausted", "session_call_limit_reached"] as const) {
      const [headline, action] = view(error(code));
      expect(`${headline} ${action}`).not.toMatch(/\d/);
    }
  });
});
