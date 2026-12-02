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
 * Story 2.6: generate and see the results (rows GR1–GR21, GR24, GR26–GR28, GR30–GR32). The real
 * <Home /> with a faked `fetch`, real `Response` objects and dummy files. No backend, provider,
 * key or real document. Layout, real keys and the network are GR33's.
 */

const LOADING = "Lager studiemateriell … Dette kan ta opptil to minutter.";
const LIMIT = 10_485_760;
const RECORDED = JSON.parse(RECORDED_TEXT);

interface Sent {
  url: string;
  init: RequestInit;
  resolve: (response: Response) => void;
  reject: (error: unknown) => void;
}

let sent: Sent[];
let status: StatusResponse;
let statusFails: boolean;
const posts = () => sent.filter(({ init }) => init.method === "POST");
const body = (index = 0) => posts()[index].init.body as FormData;

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  sent = [];
  status = { ...validStatus(), mode: "real" };
  statusFails = false;
  vi.stubGlobal(
    "fetch",
    vi.fn(
      (url: string, init: RequestInit) =>
        new Promise<Response>((resolve, reject) => {
          sent.push({ url, init, resolve, reject });
          init.signal!.addEventListener("abort", () => reject(new DOMException("MARKER", "AbortError")));
          if (!url.endsWith("/api/status")) return;
          if (statusFails) reject(new TypeError("MARKER"));
          else resolve(new Response(JSON.stringify(status)));
        }),
    ),
  );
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

function file(name = "a.pdf", size = 1000, contents = "dummy"): File {
  const made = new File([contents], name);
  Object.defineProperty(made, "size", { value: size });
  return made;
}

const main = () => screen.getByRole("main");
const upload = () => screen.getByRole("region", { name: "Opplasting og innstillinger" });
const area = () => screen.getByRole("region", { name: "Resultater" });
const button = (name: string) => within(upload()).getByRole<HTMLButtonElement>("button", { name });
const generate = () => button("Generer");
const input = () => document.querySelector<HTMLInputElement>('input[type="file"]')!;
const region = () => screen.getByRole("status");
const chipName = () => document.querySelector(".file-chip__name")?.textContent;
const pick = (chosen: File) => fireEvent.change(input(), { target: { files: [chosen] } });
const set = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const pairs = () =>
  [...document.querySelectorAll(".locked-settings > div")].map((row) => [
    row.querySelector("dt")!.textContent,
    row.querySelector("dd")!.textContent,
  ]);

async function choose(chosen: File = file()): Promise<void> {
  pick(chosen);
  await flush();
}

async function answer(value: unknown, code = 200, index = 0): Promise<void> {
  posts()[index].resolve(new Response(typeof value === "string" ? value : JSON.stringify(value), { status: code }));
  await flush();
}

const real = (changes = {}) => ({ ...RECORDED, mode: "real", ...changes });

/** S2, the press, and (unless `value` is undefined) the reply. */
async function run(value?: unknown, chosen: File = file(), element?: ReactElement): Promise<void> {
  await boot(element);
  await choose(chosen);
  generate().focus();
  fireEvent.click(generate());
  await flush();
  if (value !== undefined) await answer(value);
}

// Story 2.9, CC-29: the expected headline, action and availability per group.
const UNKNOWN = ["Noe gikk galt", "Last inn siden på nytt, og prøv igjen."] as const;
const NETWORK = ["Mistet kontakten med serveren", "Sjekk at serveren kjører, og prøv igjen."] as const;

function expectFailed(message: string | null = null, [headline, action]: readonly [string, string] = UNKNOWN, available = false): void {
  expect([...area().querySelectorAll("h2, p")].map((e) => e.textContent)).toEqual([
    headline,
    action,
    ...(message === null ? [] : [message]),
  ]);
  expect([...area().querySelectorAll("h2, p")].map((e) => e.className)).toEqual([
    "error-state__headline",
    "error-state__action",
    ...(message === null ? [] : ["error-state__detail"]),
  ]);
  const icon = area().querySelector(".error-state > svg.error-state__icon")!;
  expect([icon.getAttribute("aria-hidden"), icon.getAttribute("focusable")]).toEqual(["true", "false"]);
  expect(area().querySelectorAll("h2")).toHaveLength(1);
  expect(generate().getAttribute("aria-disabled")).toBe(available ? null : "true");
  expect(document.querySelector('[role="alert"], .upload-bar-locked, .loading-indicator')).toBeNull();
  expect(document.body.textContent).not.toContain("MARKER");
}

function expectLoading(): void {
  expect(area().textContent).toBe(LOADING);
  expect(area().firstElementChild!.className).toBe("demo-loading");
  expect(area().querySelector("svg")!.outerHTML).toBe(
    '<svg class="loading-indicator" viewBox="0 0 28 28" width="28" height="28" aria-hidden="true" focusable="false">' +
      '<circle class="loading-indicator__track" cx="14" cy="14" r="11" fill="none" stroke="currentColor" stroke-width="3"></circle>' +
      '<path class="loading-indicator__arc" d="M14 3a11 11 0 0 1 11 11" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"></path></svg>',
  );
  expect(document.querySelector(".upload-bar")!.className).toBe("upload-bar upload-bar-locked");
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
      <RealControls />
      <section aria-label="Resultater">
        <RealOutcome />
      </section>
      <Probe />
    </RealProvider>
  </AppStatusProvider>
);
const SETTINGS = { language: "nb", level: "standard", courseCode: "" } as const;

describe("the request (GR1–GR5)", () => {
  test("one POST with the file and the default settings (GR1, GR2)", async () => {
    const chosen = file("forelesning.pdf");
    await run(undefined, chosen);
    expect(sent.map(({ url, init }) => [init.method, url])).toEqual([
      ["GET", "http://127.0.0.1:8000/api/status"],
      ["POST", "http://127.0.0.1:8000/api/generate"],
    ]);
    expect([...body().keys()]).toEqual(["file", "course_code", "detail_level", "output_language"]);
    expect((body().get("file") as File).name).toBe("forelesning.pdf");
    expect(posts()[0].init.headers).toBeUndefined();
  });

  const languages = ["nb", "en"] as const;
  const levels = ["brief", "standard", "detailed"] as const;
  test.each(languages.flatMap((language) => levels.map((level) => [language, level] as const)))("%s and %s are sent and shown (GR3, GR13)", async (language, level) => {
    await boot();
    set("Språk på resultatene", language);
    set("Detaljnivå", level);
    await choose();
    fireEvent.click(generate());
    expect([body().get("output_language"), body().get("detail_level")]).toEqual([language, level]);
    expect(pairs()).toEqual([
      ["Språk på resultatene", { nb: "Norsk bokmål", en: "Engelsk" }[language]],
      ["Detaljnivå", { brief: "Kort", standard: "Standard", detailed: "Detaljert" }[level]],
    ]);
  });

  test("other defaults from status (GR3)", async () => {
    status.options = {
      detail_level: { values: ["brief", "detailed"], default: "detailed" },
      output_language: { values: ["en", "nb"], default: "en" },
    };
    await run();
    expect([body().get("output_language"), body().get("detail_level")]).toEqual(["en", "detailed"]);
  });

  test.each([
    ["", ""],
    ["   ", ""],
    ["  LOG201 ", "LOG201"],
    ["x".repeat(100), "x".repeat(100)],
    ["æøå 😀", "æøå 😀"],
    ["a‮fdp", "a‮fdp"],
    ["<b>x</b>&amp;", "<b>x</b>&amp;"],
  ])("the course code %j is sent as %j (GR4, GR13)", async (typed, expected) => {
    await boot();
    set("Emnekode (valgfritt)", typed);
    await choose();
    fireEvent.click(generate());
    expect(body().getAll("course_code")).toEqual([expected]);
    expect(pairs().slice(2)).toEqual(expected === "" ? [] : [["Emnekode (valgfritt)", expected]]);
    expect([...document.querySelectorAll(".locked-settings bdi")].map((e) => e.textContent)).toEqual(expected === "" ? [] : [expected]);
    expect(document.querySelector(".locked-settings b")).toBeNull();
  });

  test.each(["æøå.pdf", "漢字.txt", "😀.pdf", "x‮fdp.txt", 'a"b;c=d.pdf', "<img src=x onerror=alert(1)>.pdf", `${"n".repeat(251)}.txt`])("the name %j (GR5, GR27)", async (name) => {
    await run(real(), file(name));
    expect((body().get("file") as File).name).toBe(name);
    expect(chipName()).toBe(name);
    expect(main().querySelector("img")).toBeNull();
  });
});

describe("guards (GR6–GR11)", () => {
  test("`start` itself refuses without a valid file, and for each kind of problem (GR6, GR8)", async () => {
    await boot(withProbe());
    const started = () => {
      let result: boolean | undefined;
      act(() => {
        result = flow.start(SETTINGS);
      });
      return result;
    };
    expect(started()).toBe(false);
    for (const wrong of [file("a.docx"), file("a.pdf", LIMIT + 1), file(".pdf"), file("a.txt", LIMIT + 1)]) {
      act(() => void flow.chooseFile(wrong));
      expect(started()).toBe(false);
      fireEvent.click(generate0());
    }
    expect([flow.state.phase, posts().length]).toEqual(["ready", 0]);
    act(() => void flow.chooseFile(file("a.pdf", LIMIT)));
    expect(started()).toBe(true);
    expect([flow.state.phase, posts().length]).toEqual(["loading", 1]);
  });
  const startNow = (from = flow) => {
    let result: boolean | undefined;
    act(() => {
      result = from.start(SETTINGS);
    });
    return result;
  };

  test("a `start` kept from a ready page refuses after a failed new startup check, and so does the current one (GR6)", async () => {
    const shown = (mode: "visible" | "hidden") => <Activity mode={mode}>{withProbe()}</Activity>;
    const { rerender } = await boot(shown("visible"));
    pick(file());
    const kept = flow;
    statusFails = true;
    rerender(shown("hidden"));
    rerender(shown("visible"));
    await flush();
    expect(screen.queryByRole("button", { name: "Generer" })).toBeNull();
    expect([startNow(kept), startNow()]).toEqual([false, false]);
    expect(posts()).toHaveLength(0);
  });

  test("a kept `start` refuses after unmounting (GR6)", async () => {
    const { unmount } = await boot(withProbe());
    pick(file());
    const kept = flow;
    unmount();
    expect(startNow(kept)).toBe(false);
    expect(posts()).toHaveLength(0);
  });

  test("a file chosen and started in one tick (GR7)", async () => {
    await boot(withProbe());
    let result: boolean | undefined;
    act(() => {
      flow.chooseFile(file("a.pdf"));
      flow.chooseFile(file("b.txt"));
      result = flow.start(SETTINGS);
    });
    expect(result).toBe(true);
    expect((body().get("file") as File).name).toBe("b.txt");
  });

  test("the state is set before the request: a re-entrant start is refused (GR9)", async () => {
    await boot(withProbe());
    pick(file());
    const original = fetch;
    const nested: boolean[] = [];
    vi.stubGlobal("fetch", (url: string, init: RequestInit) => {
      if (nested.length === 0) nested.push(flow.start(SETTINGS));
      return original(url, init);
    });
    expect(startNow()).toBe(true);
    expect([nested, posts().length]).toEqual([[false], 1]);
  });

  const generate0 = () => screen.getByRole("button", { name: "Generer" });

  test("an empty file is sent; the backend answers it (GR8)", async () => {
    await run(undefined, file("tom.txt", 0));
    expect(posts()).toHaveLength(1);
  });

  test.each(["S0", "S0x", "demo"])("`start` refuses in %s, with a valid file (GR6)", async (where) => {
    if (where === "demo") status = validStatus();
    statusFails = where === "S0x";
    render(withProbe());
    if (where !== "S0") await flush();
    act(() => void flow.chooseFile(file()));
    let result: boolean | undefined;
    act(() => {
      result = flow.start(SETTINGS);
    });
    expect(result).toBe(false);
    expect([flow.state.phase, posts().length]).toEqual(["ready", 0]);
    await flush();
    expect(region0()).toBeNull();
  });
  const region0 = () => document.querySelector(".loading-indicator");

  test("the latest file decides, also before a re-render (GR7)", async () => {
    await boot();
    const button = generate();
    act(() => {
      pick(file("a.pdf"));
      pick(file("a.docx"));
      button.click();
    });
    expect(posts()).toHaveLength(0);
    act(() => {
      pick(file("b.docx"));
      pick(file("c.txt"));
      button.click();
    });
    expect(posts().map((_, index) => (body(index).get("file") as File).name)).toEqual(["c.txt"]);
  });

  test.each([2, 10])("%i activations before a re-render and more in S3: one POST (GR9)", async (times) => {
    await boot();
    await choose();
    const button = generate();
    act(() => {
      for (let i = 0; i < times; i += 1) button.click();
    });
    for (let i = 0; i < times; i += 1) fireEvent.click(button, { detail: 0 });
    await flush();
    for (let i = 0; i < times; i += 1) fireEvent.click(button);
    expect(posts()).toHaveLength(1);
    expectLoading();
  });

  test.each([
    ["S3", undefined],
    ["S4", real()],
    ["S5", "{}"],
  ])("no further POST in %s, from the button or directly (GR10)", async (_state, value) => {
    await boot(withProbe());
    pick(file());
    fireEvent.click(generate0());
    if (value !== undefined) await answer(value);
    const phase = flow.state.phase;
    for (const detail of [1, 0]) fireEvent.click(generate0(), { detail });
    for (let i = 0; i < 2; i += 1) act(() => expect(flow.start(SETTINGS)).toBe(false));
    await flush();
    expect([flow.state.phase, posts().length]).toEqual([phase, 1]);
  });

  test("a `start` kept from an earlier render refuses as well (GR10)", async () => {
    await boot(withProbe());
    pick(file());
    const early = flow.start;
    fireEvent.click(generate0());
    act(() => expect(early(SETTINGS)).toBe(false));
    expect(posts()).toHaveLength(1);
  });

  test("Strict Mode: one POST, and the outcome applies (GR11)", async () => {
    await run(real(), file(), <StrictMode><Home /></StrictMode>);
    expect(posts()).toHaveLength(1);
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
  });
});

describe("no retry and no timer (GR12)", () => {
  test.each([
    ["success", real()],
    ["failure", "{}"],
    ["wait", undefined],
  ])("nothing more happens after: %s", async (_label, value) => {
    await boot();
    await choose();
    const armed = [vi.spyOn(globalThis, "setTimeout"), vi.spyOn(globalThis, "setInterval")];
    fireEvent.click(generate());
    await flush();
    if (value !== undefined) await answer(value);
    // Only ticks (the status region, React's and jsdom's own), and none of them repeats.
    expect(armed.flatMap((spy) => spy.mock.calls).filter(([, delay]) => (delay ?? 0) > 0)).toEqual([]);
    await flush();
    expect(vi.getTimerCount()).toBe(0);
    const before = document.body.innerHTML;
    for (const type of ["online", "focus", "pageshow", "pagehide", "popstate"]) fireEvent(window, new Event(type));
    fireEvent(document, new Event("visibilitychange"));
    await act(async () => void (await vi.advanceTimersByTimeAsync(600_000)));
    expect(sent).toHaveLength(2);
    expect(document.body.innerHTML).toBe(before);
    expect(posts()[0].init.signal!.aborted).toBe(false);
  });

  test("a reply after five minutes is shown", async () => {
    await run();
    await act(async () => void (await vi.advanceTimersByTimeAsync(300_000)));
    expectLoading();
    await answer(real());
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
  });

  test("a rejected request is not sent again", async () => {
    await run();
    posts()[0].reject(new TypeError("MARKER"));
    await flush();
    await act(async () => void (await vi.advanceTimersByTimeAsync(600_000)));
    expect(sent).toHaveLength(2);
  });
});

describe("the wait (GR13–GR16)", () => {
  test("the locked bar (GR13)", async () => {
    await boot();
    set("Emnekode (valgfritt)", "LOG201");
    set("Språk på resultatene", "en");
    set("Detaljnivå", "detailed");
    await choose(file("forelesning.pdf", 2_516_582));
    const before = generate();
    fireEvent.click(before);
    const bar = document.querySelector<HTMLElement>(".upload-bar")!;
    expect(bar.className).toBe("upload-bar upload-bar-locked");
    expect([...bar.children].map((e) => e.textContent)).toEqual([
      "Låst",
      "Last opp",
      "",
      "forelesning.pdfPDF · 2,4 MB",
      "Språk på resultateneEngelskDetaljnivåDetaljertEmnekode (valgfritt)LOG201",
      "Generer",
    ]);
    expect(bar.querySelector("dl")!.className).toBe("locked-settings");
    expect(bar.querySelectorAll("select, input:not([type=file]), label, [role], [aria-live]")).toHaveLength(0);
    for (const icon of bar.querySelectorAll("svg")) {
      expect([icon.getAttribute("aria-hidden"), icon.getAttribute("focusable")]).toEqual(["true", "false"]);
    }
    expect(bar.querySelectorAll(".file-chip > svg")).toHaveLength(2);
    const name = bar.querySelector(".file-chip__name")!;
    expect(name.closest("[aria-hidden], [hidden], .sr-only")).toBeNull();
    expect(name.compareDocumentPosition(bar.querySelector("dl")!) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect([button("Last opp").disabled, input().disabled]).toEqual([true, true]);
    const submitted = pairs();
    expect(generate()).toBe(before);
    expect(["disabled", "aria-disabled", "aria-describedby", "type"].map((a) => before.getAttribute(a))).toEqual([null, "true", null, "button"]);
    await answer(real());
    expect(document.querySelector(".upload-bar")).toBe(bar);
    expect(bar.className).toBe("upload-bar upload-bar-locked");
    expect(pairs()).toEqual(submitted);
    expect(generate()).toBe(before);
    expect([button("Last opp").disabled, input().disabled, before.getAttribute("aria-disabled")]).toEqual([true, true, "true"]);
  });

  test("the results area (GR14)", async () => {
    await run();
    expectLoading();
    expect(area().querySelector("p")!.textContent).toBe(LOADING);
    const icon = area().querySelector("svg")!;
    expect([icon.getAttribute("class"), icon.getAttribute("aria-hidden")]).toEqual(["loading-indicator", "true"]);
    expect(area().querySelectorAll("button, a, progress, [role], [aria-live], [aria-busy], h2")).toHaveLength(0);
    expect(document.querySelector(".notice-info")).not.toBeNull();
  });

  test("announcements: the whole text once, then the results (GR15)", async () => {
    const said: string[] = [];
    await boot();
    const node = region();
    const watch = new MutationObserver(() => said.push(node.textContent!));
    watch.observe(node, { childList: true, characterData: true, subtree: true });
    pick(file()); // `Fil valgt` is still pending
    fireEvent.click(generate());
    expect(node.textContent).toBe("");
    for (let i = 0; i < 3; i += 1) fireEvent.click(generate());
    await flush();
    await act(async () => void (await vi.advanceTimersByTimeAsync(60_000)));
    expect(said.filter((text) => text !== "")).toEqual([LOADING]);
    said.length = 0;
    await answer(real());
    expect(said.filter((text) => text !== "")).toEqual(["Resultatene er klare"]);
    watch.disconnect();
    expect(document.querySelectorAll('[aria-live], [role="status"]')).toHaveLength(2); // and the card counter
  });

  test("a failure is not announced, and clears the region (GR15)", async () => {
    await run();
    expect(region().textContent).toBe(LOADING);
    await answer("{}");
    expect(region().textContent).toBe("");
  });

  test("focus: on Generer after the press, also when it was elsewhere (GR16)", async () => {
    await boot();
    await choose();
    screen.getByLabelText("Emnekode (valgfritt)").focus();
    fireEvent.click(generate()); // no focus of its own, as a click in Safari
    expect(document.activeElement).toBe(generate());
    await answer(real());
    expect(document.activeElement).toBe(generate());
  });

  test("focus the student moved during the wait stays (GR16)", async () => {
    await run();
    const link = document.querySelector<HTMLElement>(".notice-link")!;
    link.focus();
    await answer(real());
    expect(document.activeElement).toBe(link);
  });

  test("a refused press moves no focus (GR16)", async () => {
    await boot();
    const field = screen.getByLabelText("Emnekode (valgfritt)");
    field.focus();
    fireEvent.click(generate());
    expect(document.activeElement).toBe(field);
  });

  test("a file event while locked changes and announces nothing (GR16)", async () => {
    await boot();
    await choose();
    const hidden = input();
    const press = generate();
    act(() => {
      press.click();
      for (const name of ["b.txt", "b.exe"]) fireEvent.change(hidden, { target: { files: [file(name)] } });
    });
    await flush();
    expect([chipName(), region().textContent]).toEqual(["a.pdf", LOADING]);
    for (const value of [undefined, real()]) {
      if (value !== undefined) await answer(value);
      const text = region().textContent;
      for (const name of ["c.txt", "c.exe"]) await choose(file(name));
      expect([chipName(), region().textContent]).toEqual(["a.pdf", text]);
    }
    expect(text0()).toBe("Resultatene er klare");
    expect((body().get("file") as File).name).toBe("a.pdf");
  });
  const text0 = () => region().textContent;
});

describe("the results (GR17–GR21)", () => {
  test.each([[[]], [[2]], [[2, 7]]])("S4 with skipped pages %j (GR17)", async (skipped_pages) => {
    await run(real({ skipped_pages }));
    const { results } = RECORDED;
    const heading = within(area()).getByRole("heading", { level: 2 });
    expect([heading.textContent, heading.id, heading.className]).toEqual(["Resultater", "results-heading", "demo-results-heading"]);
    const tablist = within(area()).getByRole("tablist", { name: "Resultater" });
    expect(tablist.getAttribute("aria-labelledby")).toBe("results-heading");
    const notes = [...area().querySelectorAll('[role="note"]')].map((e) => e.className);
    expect(notes).toEqual(["notice-warning", ...(skipped_pages.length > 0 ? ["notice-info"] : [])]);
    const tabs = within(tablist).getAllByRole("tab");
    expect(tabs.map((tab) => tab.textContent)).toEqual(["Sammendrag", "Nøkkelbegreper", `Flashkort (${results.flashcards.length})`, `Quiz (${results.quiz.length})`]);
    expect(tabs.map((tab) => tab.getAttribute("aria-selected"))).toEqual(["true", "false", "false", "false"]);
    expect([...area().children].map((e) => e.getAttribute("role") ?? e.tagName)).toEqual(["H2", ...notes.map(() => "note"), "DIV", "tablist", "tabpanel", "tabpanel", "tabpanel", "tabpanel"]);
    expect(area().querySelector(".summary-text")!.textContent).toBe(results.summary.text);
    expect([...area().querySelectorAll(".key-concept__term")].map((e) => e.textContent)).toEqual(results.key_concepts.map((c: { term: string }) => c.term));
    expect(area().querySelector(".flashcard__term")!.textContent).toBe(results.flashcards[0].front);
    expect([...area().querySelectorAll("h4")].map((e) => e.textContent)).toEqual(results.quiz.map((q: { question: string }) => q.question));
    expect([...area().querySelectorAll("h3")].map((e) => [e.className, e.textContent])).toEqual(["Sammendrag", "Nøkkelbegreper", "Flashkort", "Quiz"].map((name) => ["sr-only", name]));
  });

  test("the tabs, cards and quiz work as in Epic 1 (GR18)", async () => {
    const listened = vi.spyOn(window, "addEventListener");
    await run(real());
    const tab = (name: RegExp) => within(area()).getByRole("tab", { name });
    fireEvent.click(tab(/^Flashkort/));
    fireEvent.click(within(area()).getByRole("button", { name: "Neste" }));
    fireEvent.click(within(area()).getAllByRole("button", { name: "Vis svar" })[0]);
    fireEvent.click(tab(/^Quiz/));
    expect(within(area()).getAllByRole("button", { name: "Vis svar" })).toHaveLength(RECORDED.results.quiz.length);
    fireEvent.click(tab(/^Flashkort/));
    expect(area().querySelector(".flashcard__counter")!.textContent).toBe(`Kort 2 av ${RECORDED.results.flashcards.length}`);
    expect(area().querySelector(".flashcard__answer")!.hasAttribute("hidden")).toBe(false);
    expect(main().textContent).not.toMatch(/Eksempelresultater|Tilbake til start/);
    // Story 2.10, CC-30: `Ny fil`, the not-saved note and one leave warning in real S4.
    expect(within(area()).getAllByRole("button", { name: "Ny fil" })).toHaveLength(1);
    expect(area().querySelector(".not-saved-note")!.textContent).toBe("Resultatene lagres ikke. De forsvinner hvis du lukker eller laster inn siden på nytt.");
    expect(listened.mock.calls.filter(([type]) => type === "beforeunload")).toHaveLength(1);
    expect(posts()).toHaveLength(1);
  });

  const GENERATED = ".summary-text, .key-concept__term, .key-concept__explanation, .flashcard__term, .flashcard__answer-text, .quiz-item__question, .quiz-item__answer-text";

  test("English: `lang` on exactly the generated text (GR19)", async () => {
    await boot();
    set("Språk på resultatene", "en");
    await choose();
    fireEvent.click(generate());
    await answer(real());
    const { results } = RECORDED;
    const marked = () => [...document.querySelectorAll("body [lang]")];
    for (let card = 0; card < results.flashcards.length; card += 1) {
      expect(marked()).toEqual([...area().querySelectorAll(GENERATED)]);
      expect(marked()).toHaveLength(1 + 2 * results.key_concepts.length + 2 + 2 * results.quiz.length);
      fireEvent.click([...area().querySelectorAll("button")].find((b) => b.textContent === "Neste")!);
    }
    for (const element of marked()) {
      expect(element.getAttribute("lang")).toBe("en");
      expect(element.children).toHaveLength(0); // only text, so no Norwegian label inside
    }
  });

  test("Norwegian: no `lang` (GR20)", async () => {
    await run(real());
    expect(document.querySelectorAll("body [lang]")).toHaveLength(0);
  });

  test("a kept `start` with English settings decides the language, not the field (GR20)", async () => {
    await boot(withProbe());
    pick(file());
    act(() => void flow.start({ ...SETTINGS, language: "en" }));
    await answer(real());
    expect(document.querySelectorAll("[lang]").length).toBeGreaterThan(0);
  });

  test.each(["a.pdf", "a.txt"])("no demo source for %s (GR21)", async (name) => {
    await run(real(), file(name));
    expect(RECORDED.results.summary.pages.length).toBeGreaterThan(0);
    // A PDF's links are its own object URL's; TXT has none (Story 2.7, CC-27).
    const own = [...area().querySelectorAll("a")].map((a) => a.getAttribute("href")!.split(":")[0]);
    expect(own.length > 0).toBe(name === "a.pdf");
    expect([...new Set(own)]).toEqual(name === "a.pdf" ? ["blob"] : []);
    expect(document.body.innerHTML).not.toContain("/api/demo");
    expect(sent.some(({ url }) => url.includes("/api/demo"))).toBe(false);
  });
});

describe("failures and text safety (GR24, GR26, GR27, GR31)", () => {
  const AI_UNAVAILABLE = [
    "KI-tjenesten svarte ikke",
    "Tjenesten kan være treg eller utilgjengelig akkurat nå. Vent litt, og prøv igjen.",
  ] as const;
  test.each([
    ["a known code", { error_code: "ai_unavailable", message: "Melding." }, "Melding.", AI_UNAVAILABLE, true],
    ["an unknown code", { error_code: "new_code", message: "MARKER" }, null, UNKNOWN, false],
    ["an invalid envelope", { error_code: "ai_unavailable", message: "MARKER", extra: 1 }, null, UNKNOWN, false],
    ["a demo reply", { ...RECORDED }, null, UNKNOWN, false],
    ["HTML", "<h1>MARKER</h1>", null, UNKNOWN, false],
  ] as const)("%s (GR24)", async (_label, value, message, texts, available) => {
    await run(value);
    expectFailed(message, texts, available);
    expect(document.activeElement!.textContent).toBe(texts[0]);
  });

  test("a network error, and one while reading the body (GR26)", async () => {
    await run();
    posts()[0].reject(new TypeError("MARKER"));
    await flush();
    expectFailed(null, NETWORK, true);
    cleanup();
    sent = [];
    await run();
    posts()[0].resolve(new Response(new ReadableStream({ start: (c) => c.error(new Error("MARKER")) })));
    await flush();
    expectFailed(null, NETWORK, true);
  });

  const MARKUP = "<img src=x onerror=alert(1)><b>x</b>&amp;{{7*7}}\n- [a](javascript:alert(1))";

  test("markup in every generated text is inert (GR27)", async () => {
    await run(
      real({
        results: {
          summary: { text: MARKUP, pages: [1] },
          flashcards: [{ front: MARKUP, back: MARKUP, pages: [] }],
          quiz: [{ question: MARKUP, answer: MARKUP, pages: [] }],
          key_concepts: [{ term: MARKUP, explanation: MARKUP, pages: [] }],
        },
      }),
    );
    expect(area().querySelectorAll("img, b, a:not(.page-link), script, ul ul")).toHaveLength(0);
    expect(area().textContent!.split(MARKUP)).toHaveLength(8);
  });

  test("markup in the message is inert (GR27)", async () => {
    await run({ error_code: "invalid_request", message: MARKUP });
    expectFailed(MARKUP, ["Forespørselen var ugyldig", "Last inn siden på nytt, og prøv igjen."]);
    expect(area().querySelector("img, b")).toBeNull();
  });

  test("the failure state: focus, descriptions, the unlocked bar and a new file (GR31)", async () => {
    await boot();
    set("Språk på resultatene", "en");
    set("Detaljnivå", "brief");
    set("Emnekode (valgfritt)", "LOG201");
    await choose();
    fireEvent.click(generate());
    await answer({ error_code: "invalid_request", message: "Melding." });
    const headline = screen.getByRole("heading", { level: 2 });
    expect([document.activeElement, headline.tabIndex]).toEqual([headline, -1]);
    expect(["Språk på resultatene", "Detaljnivå", "Emnekode (valgfritt)"].map((l) => screen.getByLabelText<HTMLInputElement>(l).value)).toEqual(["en", "brief", "LOG201"]);
    expect([chipName(), button("Last opp").disabled, input().disabled]).toEqual(["a.pdf", false, false]);
    expect(document.querySelector(".locked-settings, .upload-bar__lock")).toBeNull();
    const described = () => ["Last opp", "Generer"].map((name) => button(name).getAttribute("aria-describedby"));
    for (const [chosen, expected, said] of [
      [null, [null, "real-error-action"], ""],
      [file("b.docx"), ["real-file-problem", "real-file-problem"], "Bare PDF- og TXT-filer støttes."],
      [file("c.txt"), [null, "real-error-action"], "Fil valgt: c.txt"],
    ] as const) {
      if (chosen !== null) {
        button("Last opp").focus();
        await choose(chosen);
        expect(document.activeElement).toBe(button("Last opp"));
        headline.focus();
      }
      expect(described()).toEqual(expected);
      for (const id of expected) if (id !== null) expect(document.querySelectorAll(`#${id}`)).toHaveLength(1);
      expect(region().textContent).toBe(said);
      expectFailed("Melding.", ["Forespørselen var ugyldig", "Last inn siden på nytt, og prøv igjen."]);
      expect(generate().hasAttribute("disabled")).toBe(false);
      expect(document.activeElement).toBe(headline);
      fireEvent.click(generate());
      expect(posts()).toHaveLength(1);
    }
    expect(document.getElementById("real-error-action")!.textContent).toBe("Last inn siden på nytt, og prøv igjen.");
  });

  test("a student who chose another control keeps it only until the failure (GR31)", async () => {
    await run();
    document.querySelector<HTMLElement>(".notice-link")!.focus();
    await answer("{}");
    expect(document.activeElement!.textContent).toBe("Noe gikk galt");
  });
});

describe("privacy (GR28)", () => {
  test.each([
    ["success", real()],
    ["failure", { error_code: "internal_error", message: "Melding.", reference_id: "0123abcd" }],
  ])("nothing is read, stored, logged or sent elsewhere: %s", async (_label, value) => {
    const forbidden = vi.fn(() => {
      throw new Error("forbidden");
    });
    for (const name of ["FileReader", "XMLHttpRequest", "WebSocket", "EventSource"]) vi.stubGlobal(name, forbidden);
    vi.stubGlobal("indexedDB", { open: forbidden, deleteDatabase: forbidden, databases: forbidden });
    vi.stubGlobal("caches", { open: forbidden, match: forbidden, keys: forbidden });
    localStorage.clear();
    sessionStorage.clear();
    Object.defineProperty(navigator, "sendBeacon", { value: forbidden, configurable: true });
    // The one object URL of a PDF's results (Story 2.7, CC-27).
    const objectUrl = vi.fn((object: Blob) => `blob:test/${object.type}`);
    vi.stubGlobal("URL", Object.assign(URL, { createObjectURL: objectUrl }));
    const spies = [
      forbidden,
      ...(["setItem", "getItem", "removeItem", "clear", "key"] as const).map((name) => vi.spyOn(Storage.prototype, name)),
      vi.spyOn(window, "open").mockImplementation(() => null),
      vi.spyOn(history, "pushState"),
      vi.spyOn(history, "replaceState"),
      ...(["log", "info", "warn", "error", "debug"] as const).map((level) => vi.spyOn(console, level)),
    ];
    const before = [document.title, location.href];
    const chosen = file();
    for (const method of ["arrayBuffer", "text", "stream", "slice", "bytes"]) Object.defineProperty(chosen, method, { value: forbidden });
    const reads = (["arrayBuffer", "text", "slice"] as const).map((name) => vi.spyOn(Blob.prototype, name));
    await run(value, chosen);
    await flush();
    for (const spy of reads) expect(spy).not.toHaveBeenCalled();
    if (value.error_code === undefined) expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
    else expectFailed(value.message, ["Noe gikk uventet galt", "Prøv igjen. Hvis feilen gjentar seg, oppgi referansen: 0123abcd."], true);
    expect([localStorage.length, sessionStorage.length]).toEqual([0, 0]);
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
    expect(objectUrl.mock.calls.map(([object]) => [object.constructor.name, object.type])).toEqual(
      value.error_code === undefined ? [["Blob", "application/pdf"]] : [],
    );
    expect([document.title, location.href]).toEqual(before);
    expect(document.cookie).toBe("");
    expect(sent).toHaveLength(2);
    Reflect.deleteProperty(URL, "createObjectURL");
    Reflect.deleteProperty(navigator, "sendBeacon");
  });
});

describe("stale and unmounted (GR30)", () => {
  const shown = (mode: "visible" | "hidden") => (
    <Activity mode={mode}>
      <Home />
    </Activity>
  );

  test("unmounting aborts once, and a late reply changes nothing", async () => {
    const { unmount } = await boot();
    await choose();
    fireEvent.click(generate());
    const { signal } = posts()[0].init;
    const aborted = vi.fn();
    signal!.addEventListener("abort", aborted);
    unmount();
    expect(aborted).toHaveBeenCalledTimes(1);
    const errors = vi.spyOn(console, "error");
    await answer(real());
    expect([document.body.textContent, errors.mock.calls.length]).toEqual(["", 0]);
  });

  test.each([real(), "{}"])("hidden and shown again during S3: the failure state, and the late reply is dropped", async (value) => {
    const { rerender } = await boot(shown("visible"));
    await choose();
    fireEvent.click(generate());
    await flush();
    // This request does not react to the abort, so its reply really arrives late.
    rerender(shown("hidden"));
    expect(posts()[0].init.signal!.aborted).toBe(true);
    rerender(shown("visible"));
    await flush();
    expectFailed();
    expect(region().textContent).toBe("");
    await answer(value);
    expectFailed();
    expect([region().textContent, posts().length]).toEqual(["", 1]);
  });

  test("a reply that resolves in spite of the abort is dropped", async () => {
    const pending: ((response: Response) => void)[] = [];
    vi.stubGlobal("fetch", (url: string) =>
      url.endsWith("/api/status")
        ? Promise.resolve(new Response(JSON.stringify(status)))
        : new Promise<Response>((resolve) => void pending.push(resolve)),
    );
    const { rerender } = await boot(shown("visible"));
    await choose();
    fireEvent.click(generate());
    rerender(shown("hidden"));
    rerender(shown("visible"));
    await flush();
    pending[0](new Response(JSON.stringify(real())));
    await flush();
    expectFailed();
    expect(pending).toHaveLength(1);
  });

  test("S0x after S4 shows no results and no real-mode bar", async () => {
    const { rerender } = await boot(shown("visible"));
    await choose();
    fireEvent.click(generate());
    await answer(real());
    statusFails = true;
    rerender(shown("hidden"));
    rerender(shown("visible"));
    await flush();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Får ikke kontakt med appens server");
    expect(document.querySelector('[role="tablist"], .upload-bar')).toBeNull();
    expect(posts()).toHaveLength(1);
  });

  test("after a re-show the next file choice is accepted", async () => {
    const { rerender } = await boot(shown("visible"));
    await choose();
    fireEvent.click(generate());
    rerender(shown("hidden"));
    rerender(shown("visible"));
    await flush();
    await choose(file("b.txt"));
    expect([chipName(), region().textContent]).toEqual(["b.txt", "Fil valgt: b.txt"]);
    expectFailed();
  });

  test("hidden in S2 and in S4: the state is kept", async () => {
    const { rerender } = await boot(shown("visible"));
    await choose();
    const cycle = async () => {
      rerender(shown("hidden"));
      rerender(shown("visible"));
      await flush();
    };
    await cycle();
    expect([chipName(), generate().getAttribute("aria-disabled")]).toEqual(["a.pdf", null]);
    fireEvent.click(generate());
    await answer(real());
    await cycle();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
    expect(posts()).toHaveLength(1);
  });
});

describe("demo mode (GR32)", () => {
  test("the demo flow uses only the demo route and has no real-mode element", async () => {
    status = validStatus();
    await boot();
    expect(input()).toBeNull();
    fireEvent.click(button("Vis eksempel"));
    await flush();
    expect(area().textContent).toBe("Henter eksempel …");
    await answer(RECORDED_TEXT);
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Eksempelresultater (ikke generert nå)");
    expect(area().querySelectorAll("a.page-link").length).toBeGreaterThan(0);
    expect(document.querySelectorAll("body [lang], .file-chip, #real-error-action")).toHaveLength(0);
    expect(sent.map(({ init, url }) => `${init.method} ${new URL(url).pathname}`)).toEqual(["GET /api/status", "POST /api/demo"]);
    expect(posts()[0].init.body).toBeUndefined();
  });
});
