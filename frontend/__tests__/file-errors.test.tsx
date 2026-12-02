import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { Activity, StrictMode } from "react";
import type { ReactElement } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import Home from "../app/page";
import { AppStatusProvider } from "../components/AppStatusProvider";
import RealControls from "../components/RealControls";
import RealOutcome from "../components/RealOutcome";
import { RealProvider, useRealFlow } from "../components/RealProvider";
import type { RealFlow } from "../components/RealProvider";
import type { StatusResponse } from "../lib/contracts";
import { RECORDED_TEXT } from "./demo-fixtures";
import { validStatus } from "./status-fixtures";

/*
 * Story 2.8: problems with my file (rows FE1, FE3–FE14, FE16–FE21). The real <Home /> with a
 * faked `fetch`, real `Response` objects and dummy files. No backend, provider, key or real
 * document. FE2's texts and FE15 are in `real-errors.test.ts`; layout and real keys are FE22's.
 */

const LIMIT = 10_485_760;
const RECORDED = JSON.parse(RECORDED_TEXT);
const ACTION_ID = "real-error-action";
const PROBLEM_ID = "real-file-problem";

/** The six file codes and their approved texts (EXPERIENCE.md lines 116-121). */
const FILE_CODES: [string, Record<string, string>, string, string][] = [
  ["unsupported_file_type", {}, "Filtypen støttes ikke", "Velg en PDF- eller TXT-fil."],
  ["bad_text_encoding", {}, "Tekstfilen kan ikke leses", "Lagre filen som UTF-8, eller velg en annen fil."],
  ["unreadable_file", {}, "Filen kan ikke åpnes", "PDF-en kan være skadet eller passordbeskyttet. Velg en annen fil."],
  [
    "no_extractable_text",
    {},
    "Fant ingen lesbar tekst",
    "Skannede PDF-er og sider med bare bilder støttes ikke. Velg en PDF med tekst du kan markere.",
  ],
  [
    "file_too_large",
    { limit: "pages" },
    "Dokumentet er for stort",
    "PDF-en har mer enn 80 sider. Prøv med én forelesning om gangen.",
  ],
  [
    "insufficient_content",
    {},
    "For lite innhold",
    "Dokumentet har for lite fagstoff til et fullt studiesett. Velg et dokument med mer innhold.",
  ],
];

/** Every other code: spec 2.6 D12 until Story 2.9. */
const OTHER_CODES = [
  "invalid_request",
  "demo_mode_no_uploads",
  "demo_not_enabled",
  "not_found",
  "method_not_allowed",
  "generation_in_progress",
  "ai_rate_limited",
  "ai_unavailable",
  "ai_output_invalid",
  "ai_credits_exhausted",
  "session_call_limit_reached",
];

interface Sent {
  url: string;
  init: RequestInit;
  resolve: (response: Response) => void;
  reject: (error: unknown) => void;
}

let sent: Sent[];
let status: StatusResponse;
let urls: { kind: "create" | "revoke"; url: string }[];
const posts = () => sent.filter(({ init }) => init.method === "POST");
const body = (index = 0) => posts()[index].init.body as FormData;

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  sent = [];
  urls = [];
  status = { ...validStatus(), mode: "real" };
  vi.stubGlobal(
    "fetch",
    vi.fn(
      (url: string, init: RequestInit) =>
        new Promise<Response>((resolve, reject) => {
          sent.push({ url, init, resolve, reject });
          init.signal!.addEventListener("abort", () => reject(new DOMException("MARKER", "AbortError")));
          if (url.endsWith("/api/status")) resolve(new Response(JSON.stringify(status)));
        }),
    ),
  );
  let next = 0;
  vi.spyOn(URL, "createObjectURL").mockImplementation(() => {
    next += 1;
    const url = `blob:http://localhost:3000/${next}`;
    urls.push({ kind: "create", url });
    return url;
  });
  vi.spyOn(URL, "revokeObjectURL").mockImplementation((url) => void urls.push({ kind: "revoke", url }));
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

async function flush(): Promise<void> {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(0);
    for (let i = 0; i < 40; i += 1) await Promise.resolve();
    await vi.advanceTimersByTimeAsync(0);
  });
}

async function boot(element: ReactElement = <Home />) {
  const result = render(element);
  await flush();
  return result;
}

function file(name = "a.pdf", size = 1000): File {
  const made = new File(["dummy"], name);
  Object.defineProperty(made, "size", { value: size });
  return made;
}

const upload = () => screen.getByRole("region", { name: "Opplasting og innstillinger" });
const area = () => screen.getByRole("region", { name: "Resultater" });
const button = (name: string) => within(upload()).getByRole<HTMLButtonElement>("button", { name });
const generate = () => button("Generer");
const lastOpp = () => button("Last opp");
const input = () => document.querySelector<HTMLInputElement>('input[type="file"]')!;
const region = () => screen.getByRole("status");
const chip = () => document.querySelector<HTMLElement>(".file-chip")!;
const headline = () => area().querySelector<HTMLElement>("h2");
const texts = () => [...area().querySelectorAll("h2, p")].map((e) => e.textContent);
const pick = (chosen: File) => fireEvent.change(input(), { target: { files: [chosen] } });
const set = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const values = () =>
  ["Språk på resultatene", "Detaljnivå", "Emnekode (valgfritt)"].map((l) => screen.getByLabelText<HTMLInputElement>(l).value);
const envelope = (code: string, message = "Melding.", extra: Record<string, string> = {}) => ({
  error_code: code,
  message,
  ...extra,
});
const real = () => ({ ...RECORDED, mode: "real" });

async function choose(chosen: File = file()): Promise<void> {
  pick(chosen);
  await flush();
}

async function answer(value: unknown, index = posts().length - 1): Promise<void> {
  posts()[index].resolve(new Response(typeof value === "string" ? value : JSON.stringify(value), { status: 422 }));
  await flush();
}

async function press(): Promise<void> {
  fireEvent.click(generate());
  await flush();
}

/** S2 with the settings `en`, `Detaljert`, `  LOG201 `, the press, and the reply. */
async function fail(value: unknown = envelope("no_extractable_text"), chosen = file(), element?: ReactElement) {
  await boot(element);
  set("Språk på resultatene", "en");
  set("Detaljnivå", "detailed");
  set("Emnekode (valgfritt)", "  LOG201 ");
  await choose(chosen);
  generate().focus();
  await press();
  await answer(value);
}

function expectFileError(head: string, action: string, detail: string | null = "Melding."): void {
  expect(texts()).toEqual([head, action, ...(detail === null ? [] : [detail])]);
  expect(chip().classList.contains("file-chip-problem")).toBe(true);
  expect(chip().querySelector(".sr-only")?.textContent).toBe(head);
  expect(generate().getAttribute("aria-disabled")).toBe("true");
}

// Story 2.9, CC-29: the expected texts and group of every failure that is not a file failure.
const RELOAD = "Last inn siden på nytt, og prøv igjen.";
const UNKNOWN: Expected = ["Noe gikk galt", RELOAD, "reload"];
type Expected = [string, string, "temporary" | "hardstop" | "reload"];
const EXPECTED: Record<string, Expected> = {
  invalid_request: ["Forespørselen var ugyldig", RELOAD, "reload"],
  demo_mode_no_uploads: UNKNOWN,
  demo_not_enabled: UNKNOWN,
  not_found: UNKNOWN,
  method_not_allowed: UNKNOWN,
  generation_in_progress: ["En generering pågår allerede", "Vent til den er ferdig – den kan være startet i en annen fane – og prøv igjen.", "temporary"],
  ai_rate_limited: ["For mange forespørsler", "Du har sendt for mange forespørsler på kort tid. Vent litt før du prøver igjen.", "temporary"],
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
  internal_error: ["Noe gikk uventet galt", "Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: 0123abcd.", "temporary"],
  network: ["Mistet kontakten med serveren", "Sjekk at serveren kjører, og prøv igjen.", "temporary"],
};

function expectOther(detail: string | null, [head, action, group]: Expected = UNKNOWN): void {
  expect(texts()).toEqual([head, action, ...(detail === null ? [] : [detail])]);
  expect(chip().classList.contains("file-chip-problem")).toBe(false);
  expect(generate().getAttribute("aria-disabled")).toBe(group === "temporary" ? null : "true");
}

/** Exposes the flow, so that `start` and `chooseFile` can be called directly. */
let flow: RealFlow;
function Probe() {
  const current = useRealFlow();
  // The test reads the latest value after render.
  // eslint-disable-next-line react-hooks/globals
  flow = current;
  return null;
}
const withProbe = () => (
  <AppStatusProvider>
    <RealProvider>
      <section aria-label="Opplasting og innstillinger">
        <RealControls />
      </section>
      <section aria-label="Resultater">
        <RealOutcome />
      </section>
      <Probe />
    </RealProvider>
  </AppStatusProvider>
);

describe("the texts and the error state (FE1, FE3)", () => {
  test.each(FILE_CODES)("%s", async (code, extra, head, action) => {
    await fail(envelope(code, "Melding.", extra));
    expectFileError(head, action);
    const h2 = headline()!;
    expect([document.activeElement, h2.tabIndex, area().querySelectorAll("h2").length]).toEqual([h2, -1, 1]);
    expect(document.querySelector('[role="alert"]')).toBeNull();
    expect(region().textContent).toBe("");
    expect(area().querySelector("p.error-state__detail")!.textContent).toBe("Melding.");
  });
});

describe("the bar in S5 (FE4, FE5)", () => {
  test.each(FILE_CODES)("%s: the file, the chip and the settings are kept", async (code, extra, head) => {
    await fail(envelope(code, "Melding.", extra));
    expect(document.querySelector(".upload-bar-locked, .locked-settings, .upload-bar__lock")).toBeNull();
    expect([lastOpp().disabled, input().disabled]).toEqual([false, false]);
    expect(chip().querySelector(".file-chip__name")!.textContent).toBe("a.pdf");
    expect(chip().querySelector(".file-chip__meta")!.textContent).toBe("PDF · 0,1 MB");
    expect(chip().querySelector(".file-chip__icon")!.getAttribute("aria-hidden")).toBe("true");
    expect(chip().querySelector(".sr-only")!.textContent).toBe(head);
    expect(document.getElementById(PROBLEM_ID)).toBeNull();
    expect(values()).toEqual(["en", "detailed", "  LOG201 "]);
  });

  test("`Generer` is aria-disabled, described by the action text, and sends nothing", async () => {
    await fail();
    const node = generate();
    expect([node.getAttribute("aria-disabled"), node.hasAttribute("disabled")]).toEqual(["true", false]);
    expect(node.getAttribute("aria-describedby")).toBe(ACTION_ID);
    expect(document.querySelectorAll(`#${ACTION_ID}`)).toHaveLength(1);
    expect(lastOpp().hasAttribute("aria-describedby")).toBe(false);
    for (const detail of [1, 0]) fireEvent.click(node, { detail });
    fireEvent.keyDown(node, { key: "Enter" });
    fireEvent.keyDown(node, { key: " " });
    await flush();
    expect([posts().length, generate()]).toEqual([1, node]);
    expectFileError("Fant ingen lesbar tekst", FILE_CODES[3][3]);
  });

  test("`start` called directly refuses in S5", async () => {
    await boot(withProbe());
    act(() => void flow.chooseFile(file()));
    fireEvent.click(screen.getByRole("button", { name: "Generer" }));
    await flush();
    await answer(envelope("unreadable_file"));
    for (let i = 0; i < 3; i += 1) {
      act(() => expect(flow.start({ language: "nb", level: "standard", courseCode: "" })).toBe(false));
    }
    await flush();
    expect([flow.state.phase, posts().length]).toEqual(["error", 1]);
  });
});

describe("a setting alone keeps the error (FE6, D-4)", () => {
  test("every field, several times, also back", async () => {
    await fail();
    const h2 = headline()!;
    for (const [label, value] of [
      ["Språk på resultatene", "nb"],
      ["Detaljnivå", "brief"],
      ["Emnekode (valgfritt)", "X"],
      ["Språk på resultatene", "en"],
      ["Detaljnivå", "detailed"],
      ["Emnekode (valgfritt)", "  LOG201 "],
    ]) {
      set(label, value);
      await flush();
      expectFileError("Fant ingen lesbar tekst", FILE_CODES[3][3]);
      expect([document.activeElement, headline(), region().textContent]).toEqual([h2, h2, ""]);
    }
    fireEvent.click(generate());
    await flush();
    expect(posts()).toHaveLength(1);
  });
});

describe("a new file leaves the error (FE7–FE10)", () => {
  test("a valid file: S2, announced, `Generer` available, the current settings sent (FE7)", async () => {
    await fail();
    lastOpp().focus();
    await choose(file("b.txt"));
    expect([headline(), area().textContent]).toEqual([null, ""]);
    expect(chip().classList.contains("file-chip-problem")).toBe(false);
    expect(chip().querySelector(".sr-only")).toBeNull();
    expect(chip().querySelector(".file-chip__name")!.textContent).toBe("b.txt");
    expect(region().textContent).toBe("Fil valgt: b.txt");
    expect([generate().hasAttribute("aria-disabled"), generate().hasAttribute("aria-describedby")]).toEqual([false, false]);
    expect(values()).toEqual(["en", "detailed", "  LOG201 "]);
    expect(document.activeElement).toBe(lastOpp());
    await press();
    expect(posts()).toHaveLength(2);
    expect((body(1).get("file") as File).name).toBe("b.txt");
    expect([body(1).get("output_language"), body(1).get("detail_level"), body(1).get("course_code")]).toEqual([
      "en",
      "detailed",
      "LOG201",
    ]);
  });

  test.each([
    ["the wrong type", file("c.docx"), "Bare PDF- og TXT-filer støttes."],
    ["too large", file("d.pdf", LIMIT + 1), "Filen er større enn 10 MB. Velg en mindre fil."],
  ])("an invalid file, %s: S2 with the pre-check (FE8)", async (_label, chosen, message) => {
    await fail();
    await choose(chosen);
    expect(headline()).toBeNull();
    expect(document.getElementById(PROBLEM_ID)!.textContent).toBe(message);
    expect(chip().classList.contains("file-chip-problem")).toBe(true);
    expect(chip().querySelector(".sr-only")).toBeNull();
    expect(region().textContent).toBe(message);
    expect([generate().getAttribute("aria-disabled"), generate().getAttribute("aria-describedby")]).toEqual(["true", PROBLEM_ID]);
    expect(lastOpp().getAttribute("aria-describedby")).toBe(PROBLEM_ID);
    fireEvent.click(generate());
    await flush();
    expect(posts()).toHaveLength(1);
  });

  test("the same file again counts as a new choice (FE9, Q4)", async () => {
    const same = file("a.pdf");
    await fail(envelope("insufficient_content"), same);
    await choose(same);
    expect([headline(), region().textContent, generate().hasAttribute("aria-disabled")]).toEqual([null, "Fil valgt: a.pdf", false]);
    expect(posts()).toHaveLength(1);
    await press();
    expect([posts().length, body(1).get("file")]).toEqual([2, same]);
  });

  test("a cancelled picker changes nothing (FE10)", async () => {
    await fail();
    fireEvent.change(input(), { target: { files: [] } });
    await flush();
    expectFileError("Fant ingen lesbar tekst", FILE_CODES[3][3]);
    expect(region().textContent).toBe("");
  });
});

describe("focus (FE11, FE12)", () => {
  test("every new error is focused once, also the same code again (FE11)", async () => {
    await fail();
    for (const [code, head, count] of [
      ["no_extractable_text", "Fant ingen lesbar tekst", 2],
      ["unsupported_file_type", "Filtypen støttes ikke", 3],
    ] as const) {
      lastOpp().focus();
      await choose(file("b.pdf"));
      await press();
      expect(document.activeElement).toBe(generate());
      await answer(envelope(code));
      expect([headline()!.textContent, document.activeElement, posts().length]).toEqual([head, headline(), count]);
    }
  });

  test("not again after a re-render, a setting, or the page hidden and shown (FE12, `<Activity>`)", async () => {
    const shown = (visible: boolean) => (
      <Activity mode={visible ? "visible" : "hidden"}>
        <Home />
      </Activity>
    );
    const result = render(shown(true));
    await flush();
    await choose();
    await press();
    await answer(envelope("unreadable_file"));
    const h2 = headline()!;
    expect(document.activeElement).toBe(h2);
    lastOpp().focus();
    result.rerender(shown(true));
    set("Detaljnivå", "brief");
    await flush();
    expect(document.activeElement).toBe(lastOpp());
    result.rerender(shown(false));
    await flush();
    result.rerender(shown(true));
    await flush();
    expect(headline()!.textContent).toBe("Filen kan ikke åpnes");
    expect(document.activeElement).not.toBe(headline());
  });
});

describe("the message (FE13)", () => {
  test("an empty message: the texts without a detail line (Q5)", async () => {
    await fail(envelope("bad_text_encoding", ""));
    expectFileError("Tekstfilen kan ikke leses", FILE_CODES[1][3], null);
    expect(area().querySelector(".error-state__detail")).toBeNull();
  });

  test("markup, line breaks and spaces are exact text", async () => {
    const message = "  <img src=x onerror=alert(1)><b>x</b>\n&amp; to linjer ";
    await fail(envelope("insufficient_content", message));
    expect(area().querySelector(".error-state__detail")!.textContent).toBe(message);
    expect(document.querySelector("main img, main b")).toBeNull();
  });
});

describe("every other failure keeps spec 2.6 D12 (FE14, Q3)", () => {
  const cases: [string, unknown, string | null][] = [
    ...OTHER_CODES.map((code): [string, unknown, string | null] => [code, envelope(code), "Melding."]),
    ["internal_error", envelope("internal_error", "Melding.", { reference_id: "0123abcd" }), "Melding."],
    ["an unknown code", envelope("new_code"), null],
    ["file_too_large without a limit", envelope("file_too_large"), null],
    ["file_too_large with a wrong limit", envelope("file_too_large", "Melding.", { limit: "rows" }), null],
    ["an extra key", { ...envelope("unreadable_file"), extra: 1 }, null],
    ["a demo reply", { ...RECORDED }, null],
    ["HTML", "<h1>MARKER</h1>", null],
  ];

  test.each(cases)("%s", async (label, value, detail) => {
    const expected = EXPECTED[label] ?? UNKNOWN;
    await fail(value);
    expectOther(detail, expected);
    await choose(file("b.txt"));
    if (expected[2] === "temporary") expect([headline(), generate().hasAttribute("aria-disabled")]).toEqual([null, false]);
    else expectOther(detail, expected);
    expect(chip().querySelector(".file-chip__name")!.textContent).toBe("b.txt");
    fireEvent.click(generate());
    await flush();
    expect(posts()).toHaveLength(expected[2] === "temporary" ? 2 : 1);
  });

  test("a network failure", async () => {
    await boot();
    await choose();
    await press();
    posts()[0].reject(new TypeError("MARKER"));
    await flush();
    expectOther(null, EXPECTED.network);
    await choose(file("b.txt"));
    expect([headline(), generate().hasAttribute("aria-disabled")]).toEqual([null, false]);
    expect(document.body.textContent).not.toContain("MARKER");
  });

  test("the provider's interruption", async () => {
    const shown = (visible: boolean) => (
      <Activity mode={visible ? "visible" : "hidden"}>
        <Home />
      </Activity>
    );
    const result = render(shown(true));
    await flush();
    await choose();
    await press();
    result.rerender(shown(false));
    await flush();
    result.rerender(shown(true));
    await flush();
    expectOther(null);
    await choose(file("b.txt"));
    expectOther(null);
    expect(posts()).toHaveLength(1);
  });
});

describe("one request at a time (FE16)", () => {
  test("after S5 → S2: many clicks in one tick send one POST; a choice in S3 is refused", async () => {
    await fail();
    await choose(file("b.pdf"));
    for (let i = 0; i < 10; i += 1) fireEvent.click(generate());
    await flush();
    expect(posts()).toHaveLength(2);
    pick(file("c.pdf"));
    await flush();
    expect(chip().querySelector(".file-chip__name")!.textContent).toBe("b.pdf");
    expect(region().textContent).not.toContain("c.pdf");
  });
});

describe("Story 2.7's object URL (FE17)", () => {
  test("no URL in S5 or S2; one after the next success, revoked once", async () => {
    await fail(envelope("file_too_large", "Melding.", { limit: "characters" }));
    expect([urls, area().querySelectorAll("a").length]).toEqual([[], 0]);
    await choose(file("b.pdf"));
    expect(urls).toEqual([]);
    await press();
    await answer(real());
    expect(urls).toEqual([{ kind: "create", url: "blob:http://localhost:3000/1" }]);
    expect(area().querySelector<HTMLAnchorElement>("a.page-link")!.href).toMatch(/^blob:http:\/\/localhost:3000\/1#page=\d+$/);
    cleanup();
    expect(urls).toEqual([
      { kind: "create", url: "blob:http://localhost:3000/1" },
      { kind: "revoke", url: "blob:http://localhost:3000/1" },
    ]);
  });
});

describe("Strict Mode (FE18)", () => {
  test("one POST per press, one focus per error, and the exit", async () => {
    const focus = vi.spyOn(HTMLElement.prototype, "focus");
    await fail(undefined, undefined, <StrictMode><Home /></StrictMode>);
    const onHeadline = () => focus.mock.contexts.filter((element) => (element as HTMLElement).tagName === "H2").length;
    expect([posts().length, onHeadline(), document.activeElement]).toEqual([1, 1, headline()]);
    await choose(file("b.pdf"));
    await press();
    expect(posts()).toHaveLength(2);
    await answer(envelope("unreadable_file"));
    expect([onHeadline(), document.activeElement?.textContent]).toEqual([2, "Filen kan ikke åpnes"]);
  });
});

describe("ids, privacy and demo (FE19–FE21)", () => {
  const ids = () => [...document.querySelectorAll("[id]")].map((element) => element.id);

  test("one `h2`, no dangling description, no duplicate id (FE19)", async () => {
    await fail();
    for (const step of ["S5", "S2"]) {
      if (step === "S2") await choose(file("b.pdf"));
      expect(area().querySelectorAll("h2")).toHaveLength(step === "S5" ? 1 : 0);
      for (const element of document.querySelectorAll("[aria-describedby]")) {
        for (const id of element.getAttribute("aria-describedby")!.split(" ")) expect(document.getElementById(id)).not.toBeNull();
      }
      expect(new Set(ids()).size).toBe(ids().length);
    }
  });

  test("nothing is stored, logged, read or sent elsewhere (FE20)", async () => {
    const forbidden = vi.fn(() => {
      throw new Error("forbidden");
    });
    for (const name of ["FileReader", "XMLHttpRequest", "WebSocket", "EventSource"]) vi.stubGlobal(name, forbidden);
    localStorage.clear();
    sessionStorage.clear();
    const spies = [
      forbidden,
      ...(["setItem", "getItem", "removeItem", "clear", "key"] as const).map((name) => vi.spyOn(Storage.prototype, name)),
      vi.spyOn(window, "open").mockImplementation(() => null),
      vi.spyOn(history, "pushState"),
      vi.spyOn(history, "replaceState"),
      ...(["log", "info", "warn", "error", "debug"] as const).map((level) => vi.spyOn(console, level)),
      ...(["arrayBuffer", "text", "slice"] as const).map((name) => vi.spyOn(Blob.prototype, name)),
    ];
    const before = [document.title, location.href];
    await fail(envelope("unreadable_file"));
    await choose(file("b.pdf"));
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
    expect([localStorage.length, sessionStorage.length, document.cookie]).toEqual([0, 0, ""]);
    expect([document.title, location.href]).toEqual(before);
    expect(sent.map(({ url }) => url)).toEqual(["http://127.0.0.1:8000/api/status", "http://127.0.0.1:8000/api/generate"]);
    expect(urls).toEqual([]);
  });

  test("demo keeps its own error matrix, CF-2 included (FE21)", async () => {
    status = validStatus();
    await boot();
    fireEvent.click(screen.getByRole("button", { name: "Vis eksempel" }));
    await flush();
    posts()[0].resolve(new Response(JSON.stringify(envelope("insufficient_content")), { status: 422 }));
    await flush();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Noe gikk galt");
    expect(document.querySelector(".file-chip")).toBeNull();
    expect(sent.map(({ url }) => url)).toEqual(["http://127.0.0.1:8000/api/status", "http://127.0.0.1:8000/api/demo"]);
  });
});
