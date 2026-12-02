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
import { demoErrorView } from "../lib/demo-errors";
import { ERROR_TEXTS, NETWORK_TEXT, UNKNOWN_TEXT } from "../lib/real-errors";
import { RECORDED_TEXT } from "./demo-fixtures";
import { validStatus } from "./status-fixtures";

/*
 * Story 2.9: service, limit and connection problems (rows SE1–SE13, SE15–SE20). The real <Home />
 * with a faked `fetch`, real `Response` objects and dummy files. No backend, provider, key or real
 * document. SE14 is in `real-errors.test.ts`; layout and real keys are SE21's. Request counts here
 * are application-initiated requests only; they say nothing about how often a backend or the AI
 * service did work.
 */

const LIMIT = 10_485_760;
const RECORDED = JSON.parse(RECORDED_TEXT);
const ACTION_ID = "real-error-action";
const PROBLEM_ID = "real-file-problem";
const LOADING = "Lager studiemateriell … Dette kan ta opptil to minutter.";
const RELOAD = "Last inn siden på nytt, og prøv igjen.";

type Group = "temporary" | "hardstop" | "reload";
/** [label, reply, headline, action, detail, group] */
type Case = [string, unknown, string, string, string | null, Group];

const envelope = (code: string, message = "Melding.", extra: Record<string, string> = {}) => ({
  error_code: code,
  message,
  ...extra,
});

const TEMPORARY: Case[] = [
  ["generation_in_progress", envelope("generation_in_progress"), "En generering pågår allerede", "Vent til den er ferdig – den kan være startet i en annen fane – og prøv igjen.", "Melding.", "temporary"],
  ["ai_unavailable", envelope("ai_unavailable"), "KI-tjenesten svarte ikke", "Tjenesten kan være treg eller utilgjengelig akkurat nå. Vent litt, og prøv igjen.", "Melding.", "temporary"],
  ["ai_rate_limited", envelope("ai_rate_limited"), "For mange forespørsler", "Du har sendt for mange forespørsler på kort tid. Vent litt før du prøver igjen.", "Melding.", "temporary"],
  [
    "ai_output_invalid",
    envelope("ai_output_invalid"),
    "Svaret besto ikke kvalitetskontrollen",
    "KI-svaret var ufullstendig eller manglet gyldige sidehenvisninger, så det vises ikke. Du kan prøve igjen.",
    "Melding.",
    "temporary",
  ],
  [
    "internal_error",
    envelope("internal_error", "Melding.", { reference_id: "0123abcd" }),
    "Noe gikk uventet galt",
    "Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: 0123abcd.",
    "Melding.",
    "temporary",
  ],
];

const HARDSTOP: Case[] = [
  [
    "ai_credits_exhausted",
    envelope("ai_credits_exhausted"),
    "KI-kreditten er brukt opp",
    "Det må fylles på kreditt i Anthropic-kontoen. Last deretter inn siden på nytt. Demoen fungerer fortsatt.",
    "Melding.",
    "hardstop",
  ],
  [
    "session_call_limit_reached",
    envelope("session_call_limit_reached"),
    "Grensen for KI-kall er nådd",
    "Appen har en grense for antall KI-kall per oppstart for å beskytte budsjettet. Start serveren på nytt, og last inn siden på nytt.",
    "Melding.",
    "hardstop",
  ],
];

const RELOADS: Case[] = [
  ["invalid_request", envelope("invalid_request"), "Forespørselen var ugyldig", RELOAD, "Melding.", "reload"],
  ...["demo_mode_no_uploads", "demo_not_enabled", "not_found", "method_not_allowed"].map(
    (code): Case => [code, envelope(code), "Noe gikk galt", RELOAD, "Melding.", "reload"],
  ),
  ["an unknown code", envelope("new_code", "MARKER"), "Noe gikk galt", RELOAD, null, "reload"],
  ["a malformed reference", envelope("internal_error", "MARKER", { reference_id: "0123ABCD" }), "Noe gikk galt", RELOAD, null, "reload"],
  ["an extra key", { ...envelope("ai_unavailable", "MARKER"), extra: 1 }, "Noe gikk galt", RELOAD, null, "reload"],
  ["a demo reply", { ...RECORDED }, "Noe gikk galt", RELOAD, null, "reload"],
  ["HTML", "<h1>MARKER</h1>", "Noe gikk galt", RELOAD, null, "reload"],
  ["an empty body", "", "Noe gikk galt", RELOAD, null, "reload"],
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
const body = (index: number) => posts()[index].init.body as FormData;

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
const chipName = () => chip().querySelector(".file-chip__name")!.textContent;
const headline = () => area().querySelector<HTMLElement>("h2");
const texts = () => [...area().querySelectorAll("h2, p")].map((e) => e.textContent);
const pick = (chosen: File) => fireEvent.change(input(), { target: { files: [chosen] } });
const set = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const real = () => ({ ...RECORDED, mode: "real" });

async function choose(chosen: File = file()): Promise<void> {
  pick(chosen);
  await flush();
}

async function answer(value: unknown): Promise<void> {
  posts()[posts().length - 1].resolve(new Response(typeof value === "string" ? value : JSON.stringify(value), { status: 503 }));
  await flush();
}

async function press(): Promise<void> {
  fireEvent.click(generate());
  await flush();
}

async function fail(value: unknown, element?: ReactElement) {
  await boot(element);
  await choose();
  generate().focus();
  await press();
  await answer(value);
}

function expectError([, , head, action, detail, group]: Case): void {
  expect(texts()).toEqual([head, action, ...(detail === null ? [] : [detail])]);
  expect(area().querySelectorAll("h2")).toHaveLength(1);
  expect(document.querySelector('[role="alert"], .upload-bar-locked')).toBeNull();
  expect(chip().classList.contains("file-chip-problem")).toBe(false);
  expect(generate().getAttribute("aria-disabled")).toBe(group === "temporary" ? null : "true");
  expect([generate().hasAttribute("disabled"), generate().getAttribute("aria-describedby")]).toEqual([false, ACTION_ID]);
}

/** Exposes the flow, so that `start` can be called directly. */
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
const SETTINGS = { language: "nb", level: "standard", courseCode: "" } as const;

describe("texts per group (SE1, SE3, SE4)", () => {
  test.each([...TEMPORARY, ...HARDSTOP, ...RELOADS])("%s", async (...row) => {
    await fail(row[1]);
    expectError(row);
    expect(document.activeElement).toBe(headline());
    expect(headline()!.tabIndex).toBe(-1);
    expect(region().textContent).toBe("");
    expect(document.body.textContent).not.toContain("MARKER");
  });

  test.each(HARDSTOP)("%s shows no number (SE3)", async (...row) => {
    await fail(row[1]);
    expect(`${texts()[0]} ${texts()[1]}`).not.toMatch(/\d/);
  });

  test("the provider's interruption is Reload required (SE4)", async () => {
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
    expectError(["", null, "Noe gikk galt", RELOAD, null, "reload"]);
  });
});

describe("network failures (SE2)", () => {
  const NET: Case = ["network", null, NETWORK_TEXT.headline, NETWORK_TEXT.action, null, "temporary"];

  test.each([
    ["rejected", (s: Sent) => s.reject(new TypeError("MARKER"))],
    ["the body breaks off", (s: Sent) => s.resolve(new Response(new ReadableStream({ start: (c) => c.error(new Error("MARKER")) })))],
  ] as const)("%s", async (_label, fault) => {
    await boot();
    await choose();
    await press();
    fault(posts()[0]);
    await flush();
    expectError(NET);
    expect(document.activeElement).toBe(headline());
    expect(document.body.textContent).not.toContain("MARKER");
  });

  test("`fetch` throws at once", async () => {
    await boot();
    await choose();
    vi.mocked(fetch).mockImplementationOnce(() => {
      throw new Error("MARKER");
    });
    await press();
    expectError(NET);
    expect(posts()).toHaveLength(0);
  });
});

describe("`Generer` per group (SE5, SE9)", () => {
  test.each([...HARDSTOP, ...RELOADS.slice(0, 2)])("%s: no activation sends", async (...row) => {
    await boot(withProbe());
    act(() => void flow.chooseFile(file()));
    fireEvent.click(screen.getByRole("button", { name: "Generer" }));
    await flush();
    await answer(row[1]);
    for (const detail of [1, 0]) fireEvent.click(screen.getByRole("button", { name: "Generer" }), { detail });
    for (let i = 0; i < 3; i += 1) act(() => expect(flow.start(SETTINGS)).toBe(false));
    await flush();
    expect([flow.state.phase, posts().length]).toEqual(["error", 1]);
  });

  test.each(TEMPORARY)("%s: `start` called directly starts exactly one pass", async (...row) => {
    await boot(withProbe());
    act(() => void flow.chooseFile(file()));
    fireEvent.click(screen.getByRole("button", { name: "Generer" }));
    await flush();
    await answer(row[1]);
    act(() => {
      expect(flow.start(SETTINGS)).toBe(true);
      expect(flow.start(SETTINGS)).toBe(false);
    });
    await flush();
    expect([flow.state.phase, posts().length]).toEqual(["loading", 2]);
  });

  test("Temporary, retry, then a Hard stop: no further request (SE9)", async () => {
    await fail(envelope("ai_unavailable"));
    await press();
    await answer(envelope("session_call_limit_reached"));
    expectError(HARDSTOP[1]);
    for (const detail of [1, 0]) fireEvent.click(generate(), { detail });
    await flush();
    expect(posts()).toHaveLength(2);
  });
});

describe("the explicit retry (SE6, SE7)", () => {
  test("one press: one POST with the current file and the changed settings (SE6)", async () => {
    await fail(envelope("ai_rate_limited"));
    set("Språk på resultatene", "en");
    set("Detaljnivå", "detailed");
    set("Emnekode (valgfritt)", "  X1 ");
    await flush();
    expect(posts()).toHaveLength(1);
    generate().focus();
    await press();
    expect(posts()).toHaveLength(2);
    expect((body(1).get("file") as File).name).toBe("a.pdf");
    expect([body(1).get("output_language"), body(1).get("detail_level"), body(1).get("course_code")]).toEqual(["en", "detailed", "X1"]);
    expect([document.querySelector(".upload-bar-locked") !== null, region().textContent, document.activeElement]).toEqual([true, LOADING, generate()]);
    expect(headline()).toBeNull();
  });

  test("many activations in one tick send one POST; none during the new S3 (SE7)", async () => {
    await fail(envelope("ai_unavailable"));
    for (let i = 0; i < 10; i += 1) fireEvent.click(generate(), { detail: i % 2 });
    await flush();
    expect(posts()).toHaveLength(2);
    for (let i = 0; i < 5; i += 1) fireEvent.click(generate());
    await flush();
    expect(posts()).toHaveLength(2);
  });
});

describe("repeated failures and recovery (SE8, SE20)", () => {
  test("Temporary twice, another Temporary, then success with one object URL", async () => {
    await fail(envelope("ai_unavailable"));
    for (const [code, head] of [
      ["ai_unavailable", "KI-tjenesten svarte ikke"],
      ["generation_in_progress", "En generering pågår allerede"],
    ] as const) {
      expect(urls).toEqual([]);
      lastOpp().focus();
      await press();
      await answer(envelope(code));
      expect([headline()!.textContent, document.activeElement]).toEqual([head, headline()]);
    }
    await press();
    await answer(real());
    expect([area().querySelector("h2")!.textContent, region().textContent, posts().length]).toEqual(["Resultater", "Resultatene er klare", 4]);
    expect(urls).toEqual([{ kind: "create", url: "blob:http://localhost:3000/1" }]);
    cleanup();
    expect(urls.map(({ kind }) => kind)).toEqual(["create", "revoke"]);
  });

  test.each([...TEMPORARY, ...HARDSTOP, ...RELOADS])("%s: no object URL in S5", async (...row) => {
    await fail(row[1]);
    expect([urls, area().querySelectorAll("a").length]).toEqual([[], 0]);
  });
});

describe("a new file per group (SE10)", () => {
  test.each(TEMPORARY)("%s: S2, with the pre-check", async (...row) => {
    await fail(row[1]);
    await choose(file("b.txt"));
    expect([headline(), region().textContent, generate().hasAttribute("aria-disabled")]).toEqual([null, "Fil valgt: b.txt", false]);
    await choose(file("c.docx"));
    expect([headline(), document.getElementById(PROBLEM_ID)!.textContent, generate().getAttribute("aria-disabled")]).toEqual([
      null,
      "Bare PDF- og TXT-filer støttes.",
      "true",
    ]);
    expect(posts()).toHaveLength(1);
  });

  test.each([...HARDSTOP, ...RELOADS])("%s: the file is taken, the error stays", async (...row) => {
    await fail(row[1]);
    for (const [chosen, problem] of [
      [file("b.txt"), null],
      [file("c.docx"), "Bare PDF- og TXT-filer støttes."],
      [file("d.pdf", LIMIT + 1), "Filen er større enn 10 MB. Velg en mindre fil."],
      [file("e.pdf"), null],
    ] as const) {
      await choose(chosen);
      expect(texts().slice(0, 2)).toEqual([row[2], row[3]]);
      expect(chipName()).toBe(chosen.name);
      expect(generate().getAttribute("aria-disabled")).toBe("true");
      expect(generate().getAttribute("aria-describedby")).toBe(problem === null ? ACTION_ID : PROBLEM_ID);
      expect(document.getElementById(PROBLEM_ID)?.textContent ?? null).toBe(problem);
      fireEvent.click(generate());
      await flush();
    }
    expect(posts()).toHaveLength(1);
  });
});

describe("settings only (SE11)", () => {
  test.each([TEMPORARY[1], HARDSTOP[0], RELOADS[0], RELOADS[5]])("%s: the error stays", async (...row) => {
    await fail(row[1]);
    const h2 = headline()!;
    for (const [label, value] of [
      ["Språk på resultatene", "en"],
      ["Detaljnivå", "brief"],
      ["Emnekode (valgfritt)", "X"],
    ]) {
      set(label, value);
      await flush();
      expectError(row);
      expect([document.activeElement, headline(), region().textContent]).toEqual([h2, h2, ""]);
    }
    expect(posts()).toHaveLength(1);
  });
});

describe("Story 2.8 and the message (SE12, SE13)", () => {
  test("a file error, a new file, a Temporary error, a retry, results (SE12)", async () => {
    await fail(envelope("no_extractable_text"));
    expect([headline()!.textContent, chip().classList.contains("file-chip-problem"), generate().getAttribute("aria-disabled")]).toEqual([
      "Fant ingen lesbar tekst",
      true,
      "true",
    ]);
    await choose(file("b.pdf"));
    await press();
    await answer(envelope("ai_output_invalid"));
    expect([headline()!.textContent, chip().classList.contains("file-chip-problem"), generate().hasAttribute("aria-disabled")]).toEqual([
      "Svaret besto ikke kvalitetskontrollen",
      false,
      false,
    ]);
    await press();
    await answer(real());
    expect([area().querySelector("h2")!.textContent, posts().length, (body(2).get("file") as File).name]).toEqual(["Resultater", 3, "b.pdf"]);
  });

  test.each([...TEMPORARY, ...HARDSTOP, ...RELOADS.slice(0, 5)])("%s with an empty message: no detail line (SE13)", async (...row) => {
    await fail({ ...(row[1] as object), message: "" });
    expect(texts()).toEqual([row[2], row[3]]);
  });

  test("markup and line breaks in the message are exact text (SE13)", async () => {
    const message = "  <img src=x onerror=alert(1)><b>x</b>\n&amp; to linjer ";
    await fail(envelope("ai_unavailable", message));
    expect(area().querySelector(".error-state__detail")!.textContent).toBe(message);
    expect(document.querySelector("main img, main b")).toBeNull();
  });
});

describe("Strict Mode and re-show (SE15, SE16)", () => {
  test("one POST per press and one focus per error (SE15)", async () => {
    const focus = vi.spyOn(HTMLElement.prototype, "focus");
    const onHeadline = () => focus.mock.contexts.filter((element) => (element as HTMLElement).tagName === "H2").length;
    await fail(envelope("ai_unavailable"), <StrictMode><Home /></StrictMode>);
    expect([posts().length, onHeadline()]).toEqual([1, 1]);
    await press();
    expect(posts()).toHaveLength(2);
    await answer(envelope("ai_unavailable"));
    await press();
    await answer(real());
    expect([posts().length, onHeadline(), urls.filter(({ kind }) => kind === "create").length]).toEqual([3, 2, 1]);
  });

  test("hidden and shown in a Temporary S5: no refocus; a press sends one POST (SE16)", async () => {
    const shown = (visible: boolean) => (
      <Activity mode={visible ? "visible" : "hidden"}>
        <Home />
      </Activity>
    );
    const result = render(shown(true));
    await flush();
    await choose();
    await press();
    await answer(envelope("ai_rate_limited"));
    lastOpp().focus();
    result.rerender(shown(false));
    await flush();
    result.rerender(shown(true));
    await flush();
    expect(headline()!.textContent).toBe("For mange forespørsler");
    expect(document.activeElement).not.toBe(headline());
    await press();
    expect(posts()).toHaveLength(2);
  });
});

describe("privacy and no automatic action (SE17, SE18)", () => {
  test("nothing stored, logged, read or sent elsewhere; the reference only in the action (SE17)", async () => {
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
    await fail(envelope("internal_error", "Melding.", { reference_id: "fedcba98" }));
    expect(document.body.textContent!.split("fedcba98")).toHaveLength(2);
    expect(document.getElementById(ACTION_ID)!.textContent).toContain("fedcba98");
    await press();
    await answer(envelope("ai_unavailable"));
    await press();
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
    expect([localStorage.length, sessionStorage.length, document.cookie]).toEqual([0, 0, ""]);
    expect([document.title, location.href]).toEqual(before);
    expect(sent.map(({ url }) => url)).toEqual([
      "http://127.0.0.1:8000/api/status",
      ...Array(3).fill("http://127.0.0.1:8000/api/generate"),
    ]);
  });

  test.each([TEMPORARY[1], HARDSTOP[1], RELOADS[0], ["network", null, "", "", null, "temporary"] as Case])(
    "%s: no request from time or page events (SE18)",
    async (...row) => {
      await boot();
      await choose();
      await press();
      if (row[0] === "network") posts()[0].reject(new TypeError("x"));
      else posts()[0].resolve(new Response(JSON.stringify(row[1])));
      await flush();
      const interval = vi.spyOn(globalThis, "setInterval");
      for (const name of ["online", "focus", "pageshow"]) window.dispatchEvent(new Event(name));
      document.dispatchEvent(new Event("visibilitychange"));
      await act(async () => {
        await vi.advanceTimersByTimeAsync(10 * 60 * 1000);
      });
      await flush();
      expect([sent.length, interval.mock.calls.length]).toEqual([2, 0]);
    },
  );
});

describe("the demo shares the strings (SE19)", () => {
  test("the demo's texts are the shared table's", () => {
    const view = (code: string, referenceId?: string) =>
      demoErrorView({ kind: "error", code, message: "", ...(referenceId === undefined ? {} : { referenceId }) });
    for (const code of ["generation_in_progress", "ai_output_invalid", "invalid_request"] as const) {
      const { headline: h, action } = view(code);
      expect([h, action]).toEqual([ERROR_TEXTS[code]!.headline, ERROR_TEXTS[code]!.action]);
    }
    expect(view("internal_error", "0123abcd").action).toBe("Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: 0123abcd.");
    expect(demoErrorView({ kind: "network" })).toEqual({ ...NETWORK_TEXT, detail: null, group: "temporary" });
    expect(demoErrorView({ kind: "unknown" })).toEqual({ ...UNKNOWN_TEXT, detail: null, group: "reload" });
    // CF-2 is kept: the demo still falls back for the codes it does not map.
    expect(view("ai_unavailable").headline).toBe("Noe gikk galt");
  });
});
