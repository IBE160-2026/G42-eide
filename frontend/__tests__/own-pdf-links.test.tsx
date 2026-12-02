import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { Activity, StrictMode } from "react";
import type { ReactElement } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import Home from "../app/page";
import { validStatus } from "./status-fixtures";

/*
 * Story 2.7: page links to the student's own PDF (rows OP1–OP19). The real <Home /> with faked
 * `fetch` and object URL functions, synthetic replies and dummy files. The browser's viewer,
 * real clicks and layout are OP21's.
 */

interface Post {
  signal: AbortSignal;
  resolve: (response: Response) => void;
  reject: (error: unknown) => void;
}

let posts: Post[];
let sent: string[];
let mode: "real" | "demo";
let statusFails: boolean;
/** Every creation and revocation, in order. */
let urls: { kind: "create" | "revoke"; url: string; blob?: Blob }[];

const created = () => urls.filter(({ kind }) => kind === "create").map(({ url }) => url);
const revoked = () => urls.filter(({ kind }) => kind === "revoke").map(({ url }) => url);
const live = () => created().filter((url) => !revoked().includes(url));

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  posts = [];
  sent = [];
  urls = [];
  mode = "real";
  statusFails = false;
  vi.spyOn(URL, "createObjectURL").mockImplementation((blob) => {
    const url = `blob:http://localhost:3000/${created().length + 1}`;
    urls.push({ kind: "create", url, blob: blob as Blob });
    return url;
  });
  vi.spyOn(URL, "revokeObjectURL").mockImplementation((url) => void urls.push({ kind: "revoke", url }));
  vi.stubGlobal("fetch", (url: string, init: RequestInit) => {
    sent.push(`${init.method} ${url}`);
    if (url.endsWith("/api/status")) {
      return statusFails ? Promise.reject(new TypeError("no")) : Promise.resolve(new Response(JSON.stringify({ ...validStatus(), mode })));
    }
    return new Promise<Response>((resolve, reject) => void posts.push({ signal: init.signal!, resolve, reject }));
  });
});

afterEach(() => {
  cleanup();
  // OP13, after every test: pairs, nothing twice, nothing unknown, nothing left.
  expect(new Set(revoked()).size).toBe(revoked().length);
  for (const url of revoked()) expect(created()).toContain(url);
  expect(live()).toEqual([]);
  vi.useRealTimers();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

const item = (pages: number[], n: number) => ({ pages, n });
const ITEMS = [item([1], 1), item([2, 5], 2), item([80], 3), item([3], 4), item([], 5)];
const results = (text = "T") => ({
  summary: { text, pages: [2, 4] },
  flashcards: ITEMS.map(({ pages, n }) => ({ front: `F${n}`, back: `B${n}`, pages })),
  quiz: ITEMS.map(({ pages, n }) => ({ question: `Q${n}`, answer: `A${n}`, pages })),
  key_concepts: ITEMS.map(({ pages, n }) => ({ term: `K${n}`, explanation: `E${n}`, pages })),
});
const success = () => ({ mode: "real", results: results(), skipped_pages: [] });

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

const area = () => screen.getByRole("region", { name: "Resultater" });
const generate = () => screen.getByRole("button", { name: "Generer" });
const input = () => document.querySelector<HTMLInputElement>('input[type="file"]')!;
const links = (root: ParentNode = document) => [...root.querySelectorAll<HTMLAnchorElement>("a.page-link")];
const hrefs = (root?: ParentNode) => links(root).map((a) => a.getAttribute("href"));
const sources = () => [...new Set(hrefs().map((href) => href!.split("#")[0]))];
const panel = (key: string) => document.getElementById(`result-panel-${key}`)!;
const tab = (name: RegExp) => within(area()).getByRole("tab", { name });

const PDF = (name = "a.pdf", contents = "%PDF-dummy", type = "application/pdf") => new File([contents], name, { type });
const pick = (file: File) => fireEvent.change(input(), { target: { files: [file] } });

async function press(file: File = PDF()): Promise<void> {
  pick(file);
  await flush();
  generate().focus();
  fireEvent.click(generate());
  await flush();
}

async function answer(value: unknown = success(), index = 0): Promise<void> {
  posts[index].resolve(new Response(typeof value === "string" ? value : JSON.stringify(value)));
  await flush();
}

/** S4 with a PDF. */
async function run(element?: ReactElement, file?: File) {
  const result = await boot(element);
  await press(file);
  await answer();
  return result;
}

const shown = (visible: boolean) => (
  <Activity mode={visible ? "visible" : "hidden"}>
    <Home />
  </Activity>
);

describe("the links (OP1–OP3, OP16, OP18)", () => {
  const ONE = "blob:http://localhost:3000/1";
  const pages = (list: number[]) => list.map((page) => `${ONE}#page=${page}`);

  test("every page of every panel, in order, on the one URL (OP1)", async () => {
    await run();
    expect(hrefs(panel("summary"))).toEqual(pages([2, 4]));
    expect(hrefs(panel("key-concepts"))).toEqual(pages([1, 2, 5, 80, 3]));
    expect(hrefs(panel("quiz"))).toEqual(pages([1, 2, 5, 80, 3]));
    for (const { pages: own } of ITEMS) {
      expect(hrefs(panel("flashcards"))).toEqual(pages(own));
      fireEvent.click(within(panel("flashcards")).getByText("Neste"));
    }
    expect(created()).toEqual([ONE]);
  });

  test("the approved markup, nothing else (OP2)", async () => {
    await run();
    expect(panel("summary").querySelector(".page-links")!.outerHTML).toBe(
      '<div class="page-links">' +
        `<a class="page-link" href="${ONE}#page=2" target="_blank" rel="noopener">PDF-side 2<span aria-hidden="true"> ↗</span><span class="sr-only">, åpnes i ny fane</span></a>` +
        '<span class="page-links__item"><span class="page-links__separator" aria-hidden="true"> · </span>' +
        `<a class="page-link" href="${ONE}#page=4" target="_blank" rel="noopener">PDF-side 4<span aria-hidden="true"> ↗</span><span class="sr-only">, åpnes i ny fane</span></a></span></div>`,
    );
    for (const link of links()) {
      expect(link.getAttributeNames()).toEqual(["class", "href", "target", "rel"]);
      expect(link.tabIndex).toBe(0);
    }
  });

  test("a click is the browser's own: no handler, no request (OP18)", async () => {
    await run();
    const before = sent.length;
    expect(fireEvent.click(links()[0], { ctrlKey: true })).toBe(true);
    await flush();
    expect([sent.length, created().length, revoked().length]).toEqual([before, 1, 0]);
  });

  test.each(["a.txt", "A.TXT", "a.pdf.txt"])("%s: no links, no URL (OP3)", async (name) => {
    await run(undefined, new File(["x"], name, { type: "application/pdf" }));
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
    expect([links(), document.querySelectorAll(".page-links").length, urls]).toEqual([[], 0, []]);
  });

  test.each(["nb", "en"])("no lang on links, results in %s (OP16)", async (language) => {
    await boot();
    fireEvent.change(screen.getByLabelText("Språk på resultatene"), { target: { value: language } });
    await press();
    await answer();
    expect(document.querySelectorAll("body [lang]").length > 0).toBe(language === "en");
    expect(links().length).toBeGreaterThan(0);
    for (const link of links()) expect(link.closest("[lang]:not(html)")).toBeNull();
  });
});

describe("creation (OP4–OP8, OP15)", () => {
  test("only when the success is applied, once, from the submitted file (OP4)", async () => {
    await boot();
    expect(urls).toEqual([]);
    pick(PDF("forelesning.pdf", "%PDF-contents", "text/html"));
    await flush();
    expect(urls).toEqual([]);
    fireEvent.click(generate());
    await flush();
    expect(urls).toEqual([]);
    await answer();
    expect(urls).toHaveLength(1);
    const { blob } = urls[0];
    expect(blob).not.toBeInstanceOf(File);
    expect([blob!.type, await blob!.text()]).toEqual(["application/pdf", "%PDF-contents"]);
  });

  test("nothing is created while the body is still arriving (OP4)", async () => {
    await boot();
    await press();
    let finish = () => {};
    const body = new ReadableStream({
      start(controller) {
        controller.enqueue(new TextEncoder().encode(JSON.stringify(success())));
        finish = () => controller.close();
      },
    });
    posts[0].resolve(new Response(body));
    await flush();
    expect(urls).toEqual([]);
    finish();
    await flush();
    expect(created()).toHaveLength(1);
  });

  test("the links are there in S4's first render; nothing else is announced and focus stays (OP1, D3)", async () => {
    const seen: number[] = [];
    await boot();
    await press();
    const watch = new MutationObserver(() => {
      if (area().querySelector('[role="tablist"]')) seen.push(links().length);
    });
    watch.observe(area(), { childList: true, subtree: true });
    await answer();
    watch.disconnect();
    expect(seen.length).toBeGreaterThan(0);
    expect(new Set(seen).size).toBe(1);
    expect(seen[0]).toBeGreaterThan(0);
    expect(screen.getByRole("status").textContent).toBe("Resultatene er klare");
    expect(document.activeElement).toBe(generate());
  });

  test("the last file before the press; later changes are refused (OP8)", async () => {
    await boot();
    pick(PDF("old.pdf", "OLD"));
    await press(PDF("new.pdf", "NEW"));
    pick(PDF("late.pdf", "LATE"));
    await answer();
    pick(PDF("later.pdf", "LATER"));
    await flush();
    expect(created()).toHaveLength(1);
    expect(await urls[0].blob!.text()).toBe("NEW");
    expect(sources()).toEqual(created());
  });

  test("a PDF chosen in the same tick as the press (OP8)", async () => {
    await boot();
    pick(PDF("old.txt", "OLD"));
    await flush();
    act(() => {
      pick(PDF("new.pdf", "NEW"));
      generate().click();
      fireEvent.change(input(), { target: { files: [PDF("late.txt", "LATE")] } });
    });
    await answer();
    expect(await urls[0].blob!.text()).toBe("NEW");
  });

  test.each([
    ["an error envelope", { error_code: "ai_unavailable", message: "x" }],
    ["a demo reply", { ...success(), mode: "demo" }],
    ["an extra key", { ...success(), x: 1 }],
    ["wrong pages", { ...success(), results: { ...results(), summary: { text: "x", pages: [2, 1] } } }],
    ["cut-off JSON", JSON.stringify(success()).slice(0, -1)],
    ["HTML", "<p>x</p>"],
    ["empty", ""],
  ])("no URL for %s (OP7)", async (_label, value) => {
    await boot();
    await press();
    await answer(value);
    // Story 2.9, CC-29: `ai_unavailable` has its own headline.
    const heading = _label === "an error envelope" ? "KI-tjenesten svarte ikke" : "Noe gikk galt";
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe(heading);
    expect([urls, links()]).toEqual([[], []]);
  });

  test("no URL after a network error (OP7)", async () => {
    await boot();
    await press();
    posts[0].reject(new TypeError("x"));
    await flush();
    expect(urls).toEqual([]);
  });

  test.each([null, "a.docx", ".pdf", "big.pdf"])("no URL for a rejected press: %j (OP7)", async (name) => {
    await boot();
    if (name !== null) {
      const file = PDF(name);
      if (name === "big.pdf") Object.defineProperty(file, "size", { value: 10_485_761 });
      pick(file);
    }
    fireEvent.click(generate());
    await flush();
    expect([posts.length, urls]).toEqual([0, []]);
  });

  test("if no URL can be made, the results are complete and have no links (OP15)", async () => {
    vi.mocked(URL.createObjectURL).mockImplementation(() => {
      throw new Error("MARKER");
    });
    await run();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
    expect(panel("summary").textContent).toBe("SammendragT");
    expect(within(area()).getAllByRole("tab")).toHaveLength(4);
    expect([links(), area().querySelectorAll("a").length]).toEqual([[], 0]);
    expect(document.body.innerHTML).not.toMatch(/MARKER|api\/demo/);
    expect(screen.getByRole("status").textContent).toBe("Resultatene er klare");
  });

  test("one URL through tabs, cards, answers, re-renders, events and time (OP6)", async () => {
    const { rerender } = await run();
    const before = sent.length;
    for (const name of [/^Nøkkelbegreper/, /^Flashkort/, /^Quiz/, /^Sammendrag/, /^Flashkort/]) fireEvent.click(tab(name));
    for (const name of ["Neste", "Neste", "Forrige"]) fireEvent.click(within(panel("flashcards")).getByText(name));
    for (const button of within(area()).getAllByText("Vis svar")) fireEvent.click(button);
    rerender(<Home />);
    for (const type of ["focus", "blur", "pagehide", "pageshow", "online", "offline", "beforeunload", "popstate"]) fireEvent(window, new Event(type));
    for (const type of ["visibilitychange", "freeze", "resume"]) fireEvent(document, new Event(type));
    await act(async () => void (await vi.advanceTimersByTimeAsync(600_000)));
    expect(sources()).toEqual(created());
    expect([created().length, revoked(), sent.length]).toEqual([1, [], before]);
  });
});

describe("the lifecycle (OP9–OP14)", () => {
  test("unmounting in S4 revokes it, exactly once (OP9)", async () => {
    const { unmount } = await run();
    expect(revoked()).toEqual([]);
    unmount();
    expect(revoked()).toEqual(created());
    expect(created()).toHaveLength(1);
  });

  test.each(["S2", "S3", "S5"])("unmounting in %s creates and revokes nothing (OP9)", async (state) => {
    const { unmount } = await boot();
    if (state === "S2") pick(PDF());
    else await press();
    if (state === "S5") await answer("{}");
    unmount();
    await flush();
    expect(urls).toEqual([]);
  });

  test("a late reply after unmounting creates nothing (OP10)", async () => {
    const { unmount } = await boot();
    await press();
    unmount();
    expect(posts[0].signal.aborted).toBe(true);
    await answer();
    expect(urls).toEqual([]);
  });

  test("a late reply after hide and show during S3 creates nothing (OP10)", async () => {
    const { rerender } = await boot(shown(true));
    await press();
    rerender(shown(false));
    rerender(shown(true));
    await flush();
    await answer();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Noe gikk galt");
    expect(urls).toEqual([]);
  });

  test("hidden and shown twice in S4: revoked, then one new URL; everything else is kept (OP11)", async () => {
    const { rerender } = await run(shown(true));
    fireEvent.click(tab(/^Flashkort/));
    fireEvent.click(within(panel("flashcards")).getByText("Neste"));
    fireEvent.click(within(panel("flashcards")).getByText("Vis svar"));
    const link = document.querySelector<HTMLElement>(".notice-link")!;
    link.focus();
    const text = () => area().textContent;
    const before = text();
    const said = screen.getByRole("status");
    const heard: (string | null)[] = [];
    const watch = new MutationObserver(() => heard.push(said.textContent));
    watch.observe(said, { childList: true, characterData: true, subtree: true });
    for (const round of [1, 2]) {
      rerender(shown(false));
      expect(live()).toEqual([]);
      rerender(shown(true));
      await flush();
      expect([created().length, live().length]).toEqual([round + 1, 1]);
      expect(sources()).toEqual(live());
      expect(text()).toBe(before);
      expect(panel("flashcards").querySelector(".flashcard__counter")!.textContent).toBe("Kort 2 av 5");
      expect(panel("flashcards").querySelector(".flashcard__answer")!.hasAttribute("hidden")).toBe(false);
      expect(await urls[urls.length - 1].blob!.text()).toBe("%PDF-dummy");
    }
    watch.disconnect();
    expect(heard.filter((value) => value !== "")).toEqual([]);
    expect(document.activeElement).not.toBe(screen.getByRole("heading", { level: 2 }));
    expect(posts).toHaveLength(1);
  });

  test("hidden and unmounted: nothing is left (OP11, OP13)", async () => {
    const { rerender, unmount } = await run(shown(true));
    rerender(shown(false));
    unmount();
    expect(revoked()).toEqual(created());
  });

  test("TXT hidden and shown: still no URL (OP11)", async () => {
    const { rerender } = await run(shown(true), new File(["x"], "a.txt"));
    rerender(shown(false));
    rerender(shown(true));
    await flush();
    expect(urls).toEqual([]);
  });

  test("a URL that cannot be made again leaves results without links (OP11, OP15)", async () => {
    const { rerender } = await run(shown(true));
    vi.mocked(URL.createObjectURL).mockImplementation(() => {
      throw new Error("x");
    });
    rerender(shown(false));
    rerender(shown(true));
    await flush();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Resultater");
    expect([links(), live()]).toEqual([[], []]);
  });

  test("Strict Mode: one URL in S4, revoked on unmount (OP12)", async () => {
    const { unmount } = await run(<StrictMode><Home /></StrictMode>);
    expect([created().length, live().length]).toEqual([1, 1]);
    expect(sources()).toEqual(live());
    unmount();
    expect(live()).toEqual([]);
  });

  test("Strict Mode, hidden and shown twice: one live URL, and every link uses it (OP12)", async () => {
    const strict = (visible: boolean) => <StrictMode>{shown(visible)}</StrictMode>;
    const { rerender } = await run(strict(true));
    for (let round = 0; round < 2; round += 1) {
      rerender(strict(false));
      expect(live()).toEqual([]);
      rerender(strict(true));
      await flush();
      expect(live()).toHaveLength(1);
      expect(sources()).toEqual(live());
    }
  });

  test("hidden and shown while the startup check fails, then recovers (OP14)", async () => {
    const { rerender } = await run(shown(true));
    statusFails = true;
    rerender(shown(false));
    rerender(shown(true));
    await flush();
    expect(screen.getByRole("heading", { level: 2 }).textContent).toBe("Får ikke kontakt med appens server");
    expect(links()).toEqual([]);
    expect(live()).toHaveLength(1);
    statusFails = false;
    fireEvent.click(screen.getByRole("button", { name: "Prøv igjen" }));
    await flush();
    expect(sources()).toEqual(live());
  });

  test("hide and show in S2 and S5 touch no URL (OP13)", async () => {
    const { rerender } = await boot(shown(true));
    const cycle = async () => {
      rerender(shown(false));
      rerender(shown(true));
      await flush();
    };
    pick(PDF());
    await cycle();
    await press();
    await answer("{}");
    await cycle();
    expect(urls).toEqual([]);
  });
});

describe("privacy and demo (OP17, OP19)", () => {
  test("nothing is read, stored, logged or sent (OP17)", async () => {
    const forbidden = vi.fn(() => {
      throw new Error("forbidden");
    });
    for (const name of ["FileReader", "XMLHttpRequest", "WebSocket", "EventSource"]) vi.stubGlobal(name, forbidden);
    vi.stubGlobal("indexedDB", { open: forbidden });
    vi.stubGlobal("caches", { open: forbidden });
    Object.defineProperty(navigator, "sendBeacon", { value: forbidden, configurable: true });
    const spies = [
      forbidden,
      ...(["setItem", "getItem", "removeItem"] as const).map((name) => vi.spyOn(Storage.prototype, name)),
      ...(["log", "info", "warn", "error", "debug"] as const).map((level) => vi.spyOn(console, level)),
      ...(["arrayBuffer", "text", "slice"] as const).map((name) => vi.spyOn(Blob.prototype, name)),
      vi.spyOn(window, "open").mockImplementation(() => null),
      vi.spyOn(history, "pushState"),
      vi.spyOn(history, "replaceState"),
    ];
    const file = PDF();
    for (const method of ["arrayBuffer", "text", "stream", "slice", "bytes"]) Object.defineProperty(file, method, { value: forbidden });
    await run(undefined, file);
    fireEvent.click(tab(/^Quiz/));
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
    expect(created()).toHaveLength(1);
    expect(sent).toEqual(["GET http://127.0.0.1:8000/api/status", "POST http://127.0.0.1:8000/api/generate"]);
    Reflect.deleteProperty(navigator, "sendBeacon");
  });

  test("demo mode: its own links, and no object URL at all (OP19)", async () => {
    mode = "demo";
    const { rerender } = await boot(shown(true));
    fireEvent.click(screen.getByRole("button", { name: "Vis eksempel" }));
    await answer({ ...success(), mode: "demo" });
    expect(sources()).toEqual(["http://127.0.0.1:8000/api/demo/sample.pdf"]);
    rerender(shown(false));
    rerender(shown(true));
    await flush();
    fireEvent.click(screen.getByRole("button", { name: "Tilbake til start" }));
    expect(urls).toEqual([]);
  });

  test("real mode never uses the demo source (OP19)", async () => {
    await run();
    expect(document.body.innerHTML).not.toContain("/api/demo");
  });
});
