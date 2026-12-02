import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { ErrorCode } from "../lib/contracts";
import { classifyGenerateReply, generateForm, requestGenerate } from "../lib/generate";
import type { SubmittedSettings } from "../lib/generate";

/*
 * Story 2.6: the generation request and its reply (rows GR1–GR5, GR22–GR26, GR29). Synthetic
 * replies and dummy files; no backend, provider, key or real document.
 */

const SETTINGS: SubmittedSettings = { language: "nb", level: "standard", courseCode: "" };
// Story 2.8, CC-28: the expected outcomes in D1's shapes.
const FAILURE = { kind: "invalid" };
const NETWORK = { kind: "network" };

function reply() {
  return {
    mode: "real" as unknown,
    results: {
      summary: { text: "S", pages: [1, 2] as unknown },
      flashcards: [{ front: "F", back: "B", pages: [] }],
      quiz: [{ question: "Q", answer: "A", pages: [3] }],
      key_concepts: [{ term: "T", explanation: "E", pages: [1] }],
    },
    skipped_pages: [] as unknown,
  };
}

let fetchMock: ReturnType<typeof vi.fn>;

beforeEach(() => {
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  fetchMock = vi.fn(async () => new Response(JSON.stringify(reply())));
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

const send = (file = new File(["abc"], "a.pdf"), settings = SETTINGS) =>
  requestGenerate(file, settings, new AbortController().signal);

describe("the request (GR1–GR5)", () => {
  test.each([
    ["", "http://127.0.0.1:8000/api/generate"],
    ["http://127.0.0.1:8123/", "http://127.0.0.1:8123/api/generate"],
  ])("one POST with exactly these options (base %j) (GR1)", async (base, url) => {
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", base);
    const { signal } = new AbortController();
    await requestGenerate(new File(["abc"], "a.pdf"), SETTINGS, signal);
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [sentUrl, init] = fetchMock.mock.calls[0];
    expect(sentUrl).toBe(url);
    const { body, ...options } = init;
    expect(options).toEqual({ method: "POST", cache: "no-store", credentials: "omit", redirect: "error", signal });
    expect(options.signal).toBe(signal);
    expect(body).toBeInstanceOf(FormData);
  });

  test("the parts: the same file and bytes, and the settings, once each, in order (GR2)", async () => {
    const bytes = new Uint8Array([0, 255, 37, 80, 68, 70, 13, 10]);
    const file = new File([bytes], "a.pdf", { type: "application/pdf" });
    await send(file, { language: "en", level: "brief", courseCode: "LOG201" });
    const entries = [...(fetchMock.mock.calls[0][1].body as FormData).entries()];
    expect(entries.map(([key]) => key)).toEqual(["file", "course_code", "detail_level", "output_language"]);
    const sent = entries[0][1] as File;
    expect([sent.name, sent.size]).toEqual(["a.pdf", 8]);
    expect([...new Uint8Array(await sent.arrayBuffer())]).toEqual([...bytes]);
    expect(entries.slice(1).map(([, value]) => value)).toEqual(["LOG201", "brief", "en"]);
  });

  test.each(["", "LOG201", "x".repeat(100), "æøå 😀", "a‮fdp", "<b>&amp;"])("the course code %j is one part (GR4)", (courseCode) => {
    expect(generateForm(new File([], "a.txt"), { ...SETTINGS, courseCode }).getAll("course_code")).toEqual([courseCode]);
  });

  test.each(["æøå.pdf", "漢字.txt", "😀.pdf", "x‮fdp.txt", 'a"b;c=d.pdf', `${"n".repeat(251)}.txt`])("the name %j is kept (GR5)", (name) => {
    expect((generateForm(new File([], name), SETTINGS).get("file") as File).name).toBe(name);
  });
});

describe("success (GR22, GR29)", () => {
  test.each([200, 201, 500])("the body decides, not status %i (GR22)", async (status) => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify(reply()), { status }));
    expect(await send()).toEqual({ kind: "success", response: reply() });
  });

  test("a byte order mark is removed and bytes that are not UTF-8 become U+FFFD (GR29)", async () => {
    const text = `﻿${JSON.stringify(reply()).replace('"S"', '"S~"')}`;
    const bytes = new TextEncoder().encode(text);
    bytes[bytes.indexOf(126)] = 0xff;
    fetchMock.mockResolvedValue(new Response(bytes));
    const outcome = await send();
    expect(outcome.kind === "success" && outcome.response.results.summary.text).toBe("S�");
  });
});

/** Every object in the reply, by path, so that each of its keys can be broken. */
function objects(value: unknown, path: (string | number)[] = []): (string | number)[][] {
  if (typeof value !== "object" || value === null) return [];
  const here = Array.isArray(value) ? [] : [path];
  return [...here, ...Object.entries(value).flatMap(([key, child]) => objects(child, [...path, key]))];
}

function at(root: unknown, path: (string | number)[]): Record<string, unknown> {
  return path.reduce<unknown>((value, key) => (value as Record<string, unknown>)[key], root) as Record<string, unknown>;
}

function broken(): [string, unknown][] {
  const cases: [string, unknown][] = [];
  for (const path of objects(reply())) {
    for (const key of Object.keys(at(reply(), path))) {
      const label = [...path, key].join(".");
      const missing = reply();
      delete at(missing, path)[key];
      cases.push([`${label} missing`, missing]);
      for (const wrong of [null, 7, { x: 1 }, ["x"], " \t"]) {
        const changed = reply();
        at(changed, path)[key] = wrong;
        cases.push([`${label} = ${JSON.stringify(wrong)}`, changed]);
      }
    }
    const extra = reply();
    at(extra, path).extra = 1;
    cases.push([`${path.join(".")} extra`, extra]);
  }
  return cases;
}

describe("failure (GR23–GR26)", () => {
  test.each(broken())("a wrong shape: %s (GR23)", (_label, body) => {
    expect(classifyGenerateReply(JSON.stringify(body))).toEqual(FAILURE);
  });

  test.each([[[2, 1]], [[1, 1]], [[0]], [[-1]], [[1.5]], [["1"]]])("pages %j (GR23)", (pages) => {
    const summary = reply();
    summary.results.summary.pages = pages;
    expect(classifyGenerateReply(JSON.stringify(summary))).toEqual(FAILURE);
    expect(classifyGenerateReply(JSON.stringify({ ...reply(), skipped_pages: pages }))).toEqual(FAILURE);
  });

  test.each(["demo", "REAL", "", "toString"])("mode %j (GR23)", (mode) => {
    expect(classifyGenerateReply(JSON.stringify({ ...reply(), mode }))).toEqual(FAILURE);
  });

  test.each([
    "", " ", "null", "true", "7", '"real"', "[]", "{}", "<!doctype html><p>real</p>", "Internal Server Error",
    JSON.stringify(reply()).slice(0, -1), `${JSON.stringify(reply())}x`, JSON.stringify([reply()]),
    JSON.stringify({ ...reply(), error_code: "internal_error" }),
    JSON.stringify({ ...reply(), error_code: "ai_unavailable", message: "SECRET" }),
    JSON.stringify(reply()).replace('"S"', '"\\ud800"'), JSON.stringify(reply()).replace('"S"', '"\\udc00x"'),
  ])("no success and no message from %j (GR23)", async (text) => {
    for (const status of [200, 500]) {
      fetchMock.mockResolvedValue(new Response(text, { status }));
      expect(await send()).toEqual(FAILURE);
    }
  });

  const CODES: Record<ErrorCode, true> = {
    unsupported_file_type: true, bad_text_encoding: true, unreadable_file: true, no_extractable_text: true,
    invalid_request: true, demo_mode_no_uploads: true, demo_not_enabled: true, not_found: true,
    method_not_allowed: true, generation_in_progress: true, file_too_large: true, insufficient_content: true,
    ai_rate_limited: true, internal_error: true, ai_unavailable: true, ai_output_invalid: true,
    ai_credits_exhausted: true, session_call_limit_reached: true,
  };
  const envelope = (code: string, message = "Melding.") => ({
    error_code: code,
    message,
    ...(code === "file_too_large" ? { limit: "bytes" } : {}),
    ...(code === "internal_error" ? { reference_id: "0123abcd" } : {}),
  });
  const outcome = (code: string, message = "Melding.") => ({
    kind: "error",
    code,
    message,
    ...(code === "file_too_large" ? { limit: "bytes" } : {}),
    ...(code === "internal_error" ? { referenceId: "0123abcd" } : {}),
  });

  test.each(Object.keys(CODES))("%s gives its message and nothing else (GR24)", async (code) => {
    for (const status of [200, 400, 503]) {
      fetchMock.mockResolvedValue(new Response(JSON.stringify(envelope(code)), { status }));
      expect(await send()).toEqual(outcome(code));
    }
    expect(classifyGenerateReply(JSON.stringify(envelope(code, "")))).toEqual(outcome(code, ""));
  });

  test("the message is kept exactly (GR24)", () => {
    expect(classifyGenerateReply(JSON.stringify(envelope("ai_unavailable", "  To\nlinjer. ")))).toEqual(outcome("ai_unavailable", "  To\nlinjer. "));
  });

  test("there are 18 codes, and every limit is accepted (GR24)", () => {
    expect(Object.keys(CODES)).toHaveLength(18);
    for (const limit of ["bytes", "pages", "characters", "tokens"]) {
      expect(classifyGenerateReply(JSON.stringify({ ...envelope("file_too_large"), limit }))).toEqual({ ...outcome("file_too_large"), limit });
    }
  });

  test.each(["new_code", "toString", "constructor", "hasOwnProperty", "AI_UNAVAILABLE", " "])("the message of the unknown code %j is not used (GR24)", (code) => {
    expect(classifyGenerateReply(JSON.stringify(envelope(code)))).toEqual(FAILURE);
  });

  test("`__proto__` as a code (GR24)", () => {
    expect(classifyGenerateReply('{"error_code":"__proto__","message":"x"}')).toEqual(FAILURE);
  });

  test.each([
    { ...envelope("ai_unavailable"), extra: 1 },
    { ...envelope("ai_unavailable"), limit: "bytes" },
    { ...envelope("file_too_large"), limit: "x" },
    { error_code: "file_too_large", message: "x" },
    { error_code: "internal_error", message: "x" },
    { ...envelope("internal_error"), reference_id: "0123ABCD" },
    { error_code: "ai_unavailable" },
    { error_code: "ai_unavailable", message: null },
    { error_code: null, message: "x" },
    { error_code: "", message: "x" },
    { message: "x" },
  ])("an invalid envelope has no message: %j (GR25)", (body) => {
    expect(classifyGenerateReply(JSON.stringify(body))).toEqual(FAILURE);
  });

  test("fetch rejects, throws, or the body fails (GR26)", async () => {
    fetchMock.mockRejectedValue(new TypeError("MARKER"));
    expect(await send()).toEqual(NETWORK);
    fetchMock.mockImplementation(() => {
      throw new Error("MARKER");
    });
    expect(await send()).toEqual(NETWORK);
    const stream = new ReadableStream({
      start(controller) {
        controller.enqueue(new TextEncoder().encode('{"mode"'));
        controller.error(new Error("MARKER"));
      },
    });
    fetchMock.mockImplementation(async () => new Response(stream));
    expect(await send()).toEqual(NETWORK);
  });
});
