import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { Activity, StrictMode } from "react";
import type { ReactElement } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import Home from "../app/page";
import type { StatusResponse } from "../lib/contracts";
import { RECORDED_TEXT } from "./demo-fixtures";
import { validStatus } from "./status-fixtures";

/*
 * Story 2.10: `Ny fil` and the leave warning (rows NF1–NF18). The real <Home /> with a faked
 * `fetch`, real `Response` objects and dummy files. jsdom has no `showModal`, so a small stub opens
 * and closes the dialog and fires `close`; the native behaviour (top layer, inert page, `Esc`) is
 * NF20's, in a real browser.
 */

const NOTE = "Resultatene lagres ikke. De forsvinner hvis du lukker eller laster inn siden på nytt.";
const QUESTION = "Resultatene blir ikke lagret og vil forsvinne. Vil du fortsette?";
const RECORDED = JSON.parse(RECORDED_TEXT);

interface Sent {
  url: string;
  init: RequestInit;
  resolve: (response: Response) => void;
}

let sent: Sent[];
let status: StatusResponse;
/** Object URLs and leave-warning listeners, in the order they happened. */
let events: string[];
let showModal: ReturnType<typeof vi.fn>;
const posts = () => sent.filter(({ init }) => init.method === "POST");
const body = (index: number) => posts()[index].init.body as FormData;
const count = (prefix: string) => events.filter((e) => e.startsWith(prefix)).length;
/** The `beforeunload` listeners registered right now (a removal of an absent one does nothing). */
let listeners: Set<unknown>;
const live = () => listeners.size;

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  sent = [];
  events = [];
  listeners = new Set();
  status = { ...validStatus(), mode: "real" };
  vi.stubGlobal(
    "fetch",
    vi.fn(
      (url: string, init: RequestInit) =>
        new Promise<Response>((resolve, reject) => {
          sent.push({ url, init, resolve });
          init.signal!.addEventListener("abort", () => reject(new DOMException("MARKER", "AbortError")));
          if (url.endsWith("/api/status")) resolve(new Response(JSON.stringify(status)));
        }),
    ),
  );
  let next = 0;
  vi.spyOn(URL, "createObjectURL").mockImplementation(() => {
    next += 1;
    events.push(`create ${next}`);
    return `blob:http://localhost:3000/${next}`;
  });
  vi.spyOn(URL, "revokeObjectURL").mockImplementation((url) => void events.push(`revoke ${url.slice(-1)}`));
  const add = window.addEventListener.bind(window);
  const remove = window.removeEventListener.bind(window);
  vi.spyOn(window, "addEventListener").mockImplementation((type, listener, options) => {
    if (type === "beforeunload") {
      events.push("add beforeunload");
      listeners.add(listener);
    }
    add(type, listener, options);
  });
  vi.spyOn(window, "removeEventListener").mockImplementation((type, listener, options) => {
    if (type === "beforeunload") {
      events.push(`remove beforeunload${document.querySelector('[role="tablist"]') ? " (results shown)" : ""}`);
      listeners.delete(listener);
    }
    remove(type, listener, options);
  });
  // The dialog stub: `showModal` opens, `close` closes and fires `close`, as the browser does.
  showModal = vi.fn(function (this: HTMLDialogElement) {
    this.setAttribute("open", "");
  });
  Object.defineProperty(HTMLDialogElement.prototype, "showModal", { value: showModal, configurable: true });
  Object.defineProperty(HTMLDialogElement.prototype, "open", {
    get(this: HTMLDialogElement) {
      return this.hasAttribute("open");
    },
    configurable: true,
  });
  Object.defineProperty(HTMLDialogElement.prototype, "close", {
    value: function (this: HTMLDialogElement) {
      if (!this.hasAttribute("open")) return;
      this.removeAttribute("open");
      this.dispatchEvent(new Event("close"));
    },
    configurable: true,
  });
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  for (const name of ["showModal", "open", "close"]) Reflect.deleteProperty(HTMLDialogElement.prototype, name);
});

async function flush(): Promise<void> {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(0);
    for (let i = 0; i < 40; i += 1) await Promise.resolve();
    await vi.advanceTimersByTimeAsync(0);
  });
}

function file(name = "a.pdf"): File {
  const made = new File(["dummy"], name);
  Object.defineProperty(made, "size", { value: 1000 });
  return made;
}

const upload = () => screen.getByRole("region", { name: "Opplasting og innstillinger" });
const area = () => screen.getByRole("region", { name: "Resultater" });
const button = (name: string) => within(upload()).getByRole<HTMLButtonElement>("button", { name });
const generate = () => button("Generer");
const lastOpp = () => button("Last opp");
const input = () => document.querySelector<HTMLInputElement>('input[type="file"]')!;
const dialog = () => document.querySelector("dialog")!;
const nyFil = () => screen.getByText("Ny fil", { selector: "button" }) as HTMLButtonElement;
const inDialog = (name: string) => within(dialog()).getByText(name, { selector: "button" }) as HTMLButtonElement;
const values = () =>
  ["Språk på resultatene", "Detaljnivå", "Emnekode (valgfritt)"].map((l) => screen.getByLabelText<HTMLInputElement>(l).value);
const set = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const real = () => ({ ...RECORDED, mode: "real" });

async function boot(element: ReactElement = <Home />) {
  const result = render(element);
  await flush();
  return result;
}

/** S2 with `chosen`, the press and a successful reply: real S4. */
async function results(chosen: File = file()): Promise<void> {
  fireEvent.change(input(), { target: { files: [chosen] } });
  await flush();
  fireEvent.click(generate());
  await flush();
  posts()[posts().length - 1].resolve(new Response(JSON.stringify(real())));
  await flush();
}

async function open(): Promise<void> {
  nyFil().focus();
  fireEvent.click(nyFil());
  await flush();
}

/** A session with another tab, card and a revealed answer. */
function explore(): void {
  fireEvent.click(within(area()).getByRole("tab", { name: /^Flashkort/ }));
  fireEvent.click(within(area()).getByRole("button", { name: "Neste" }));
  fireEvent.click(within(area()).getAllByRole("button", { name: "Vis svar" })[0]);
}

function explored(): unknown[] {
  return [
    within(area()).getByRole("tab", { selected: true }).textContent!.startsWith("Flashkort"),
    area().querySelector(".flashcard__counter")!.textContent!.startsWith("Kort 2 av"),
    area().querySelector(".flashcard__answer")!.hasAttribute("hidden"),
  ];
}

describe("S4: the note, Ny fil and the leave warning (NF1, NF2, NF18)", () => {
  test.each(["a.pdf", "b.txt"])("%s: the row after the notices, before the tabs; one listener", async (name) => {
    await boot();
    expect(count("add beforeunload")).toBe(0);
    await results(file(name));
    const children = [...area().children].map((e) => e.className || e.getAttribute("role") || e.tagName);
    const at = children.indexOf("real-results-row");
    expect(children.slice(0, 2)).toEqual(["demo-results-heading", "notice-warning"]);
    expect([children[at - 1].startsWith("notice-"), children[at + 1], children.filter((c) => c === "real-results-row").length]).toEqual([true, "result-tabs", 1]);
    const row = area().querySelector(".real-results-row")!;
    expect([...row.children].map((e) => e.tagName)).toEqual(["P", "BUTTON", "DIALOG"]);
    expect(row.querySelector("p")!.textContent).toBe(NOTE);
    expect(row.querySelector("p svg, p img")).toBeNull();
    expect([nyFil().type, nyFil().className, nyFil().disabled, nyFil().hasAttribute("aria-disabled")]).toEqual(["button", "button-secondary", false, false]);
    expect([count("add beforeunload"), live(), window.onbeforeunload]).toEqual([1, 1, null]);
    const leaving = new Event("beforeunload", { cancelable: true });
    window.dispatchEvent(leaving);
    expect(leaving.defaultPrevented).toBe(true);
  });

  test("the warning is requested by preventDefault(), not by the legacy returnValue (Story 2.11 RA8)", async () => {
    // A browser's BeforeUnloadEvent has a string returnValue, so assigning "" cancels nothing;
    // jsdom's plain Event has the legacy boolean one, where "" would cancel by itself.
    await boot();
    await results();
    const leaving = new Event("beforeunload", { cancelable: true });
    Object.defineProperty(leaving, "returnValue", { value: "", writable: true, configurable: true });
    window.dispatchEvent(leaving);
    expect([leaving.defaultPrevented, typeof leaving.returnValue]).toEqual([true, "string"]);
  });

  test("the dialog's markup (NF18)", async () => {
    await boot();
    await results();
    const element = dialog();
    expect([element.tagName, element.hasAttribute("open"), element.getAttribute("role"), element.hasAttribute("aria-describedby")]).toEqual(["DIALOG", false, null, false]);
    expect(document.getElementById(element.getAttribute("aria-labelledby")!)!.textContent).toBe(QUESTION);
    expect([...element.querySelectorAll("button")].map((b) => [b.textContent, b.type, b.className])).toEqual([
      ["Avbryt", "button", "button-secondary"],
      ["Fortsett", "button", "button-primary"],
    ]);
    expect(element.querySelector("form")).toBeNull();
  });

  test("absent in S1, S2, S3 and S5 (NF1, NF2, NF17)", async () => {
    await boot();
    const none = () => {
      expect([screen.queryByText("Ny fil"), screen.queryByText(NOTE), document.querySelector("dialog"), live()]).toEqual([null, null, null, 0]);
    };
    none();
    fireEvent.change(input(), { target: { files: [file()] } });
    await flush();
    none();
    fireEvent.click(generate());
    await flush();
    none();
    for (const reply of [
      { error_code: "no_extractable_text", message: "M" },
      { error_code: "ai_unavailable", message: "M" },
      { error_code: "session_call_limit_reached", message: "M" },
    ]) {
      posts()[posts().length - 1].resolve(new Response(JSON.stringify(reply), { status: 503 }));
      await flush();
      none();
      if (reply.error_code === "ai_unavailable") {
        fireEvent.click(generate());
        await flush();
      } else if (reply.error_code === "no_extractable_text") {
        fireEvent.change(input(), { target: { files: [file("b.pdf")] } });
        await flush();
        fireEvent.click(generate());
        await flush();
      }
    }
    expect([count("add beforeunload"), window.onbeforeunload]).toEqual([0, null]);
  });

  test("absent in demo, with Tilbake til start unchanged (NF15)", async () => {
    status = validStatus();
    await boot();
    fireEvent.click(screen.getByRole("button", { name: "Vis eksempel" }));
    await flush();
    posts()[0].resolve(new Response(RECORDED_TEXT));
    await flush();
    expect(screen.getByRole("button", { name: "Tilbake til start" })).toBeTruthy();
    expect([screen.queryByText("Ny fil"), screen.queryByText(NOTE), document.querySelector("dialog"), count("add beforeunload")]).toEqual([null, null, null, 0]);
  });
});

describe("opening and cancelling (NF3–NF5, NF7, NF13)", () => {
  test.each([1, 0])("Ny fil (detail %i) opens the dialog with focus on Avbryt; nothing sent", async (detail) => {
    await boot();
    await results();
    const before = sent.length;
    nyFil().focus();
    fireEvent.click(nyFil(), { detail });
    await flush();
    expect([showModal.mock.calls.length, dialog().open, document.activeElement]).toEqual([1, true, inDialog("Avbryt")]);
    expect([sent.length, live()]).toEqual([before, 1]);
  });

  test("Ny fil twice before a re-render: showModal once (NF13)", async () => {
    await boot();
    await results();
    act(() => {
      fireEvent.click(nyFil());
      fireEvent.click(nyFil());
    });
    await flush();
    expect(showModal).toHaveBeenCalledTimes(1);
  });

  test.each(["Avbryt", "Esc"])("%s keeps everything; focus on Ny fil (NF4, NF5)", async (how) => {
    await boot();
    await results();
    explore();
    const kept = [explored(), area().querySelector(".file-chip__name")?.textContent, document.querySelector(".locked-settings")!.textContent];
    const before = [sent.length, events.length];
    await open();
    if (how === "Avbryt") fireEvent.click(inDialog("Avbryt"));
    else {
      const cancelled = new Event("cancel", { cancelable: true });
      dialog().dispatchEvent(cancelled);
      if (!cancelled.defaultPrevented) dialog().close();
    }
    await flush();
    expect([dialog().open, document.activeElement]).toEqual([false, nyFil()]);
    expect([explored(), area().querySelector(".file-chip__name")?.textContent, document.querySelector(".locked-settings")!.textContent]).toEqual(kept);
    expect(document.querySelector(".upload-bar .file-chip__name")!.textContent).toBe("a.pdf");
    expect([sent.length, events.length, live()]).toEqual([...before, 1]);
    expect(area().querySelector<HTMLAnchorElement>("a.page-link")!.href).toContain("blob:http://localhost:3000/1");
  });
});

describe("Fortsett (NF6, NF7, NF9, NF13)", () => {
  test.each(["a.pdf", "b.txt"])("%s: warning removed first, URL revoked once, S1 with the defaults, focus on Last opp", async (name) => {
    status = {
      ...validStatus(),
      mode: "real",
      options: {
        detail_level: { values: ["brief", "standard", "detailed"], default: "detailed" },
        output_language: { values: ["nb", "en"], default: "en" },
      },
    };
    await boot();
    set("Språk på resultatene", "nb");
    set("Detaljnivå", "brief");
    set("Emnekode (valgfritt)", "LOG201");
    await results(file(name));
    const region = screen.getByRole("status").textContent;
    const before = sent.length;
    const at = events.length;
    await open();
    fireEvent.click(inDialog("Fortsett"));
    await flush();
    const after = events.slice(at);
    const pdf = name.endsWith(".pdf");
    expect(after).toEqual(["remove beforeunload (results shown)", ...(pdf ? ["revoke 1"] : []), "remove beforeunload"]);
    expect([document.querySelector("dialog"), screen.queryByText("Ny fil"), area().querySelector('[role="tablist"]')]).toEqual([null, null, null]);
    expect(document.getElementById("real-guidance")).not.toBeNull();
    expect([document.querySelector(".file-chip"), document.querySelector(".locked-settings")]).toEqual([null, null]);
    expect(values()).toEqual(["en", "detailed", ""]);
    expect([generate().getAttribute("aria-disabled"), generate().getAttribute("aria-describedby")]).toEqual(["true", "real-guidance"]);
    expect([lastOpp().disabled, document.activeElement]).toEqual([false, lastOpp()]);
    expect([sent.length, live(), screen.getByRole("status").textContent]).toEqual([before, 0, region]);
  });

  test("Fortsett twice in one tick: one reset, one revocation (NF13)", async () => {
    await boot();
    await results();
    await open();
    const confirm = inDialog("Fortsett");
    act(() => {
      fireEvent.click(confirm);
      fireEvent.click(confirm);
    });
    await flush();
    expect([count("revoke"), count("remove beforeunload (results shown)"), document.activeElement]).toEqual([1, 1, lastOpp()]);
  });
});

describe("new sessions (NF8, NF10)", () => {
  test("three sessions, PDF, TXT, PDF; the same file again; defaults sent; a fresh results session", async () => {
    await boot();
    const same = file("a.pdf");
    for (const [index, chosen] of [same, file("b.txt"), same].entries()) {
      if (index === 0) set("Detaljnivå", "detailed");
      await results(chosen);
      expect(input().value).toBe("");
      expect((body(index).get("file") as File).name).toBe(chosen.name);
      expect([body(index).get("output_language"), body(index).get("detail_level")]).toEqual(["nb", index === 0 ? "detailed" : "standard"]);
      if (index > 0) {
        expect([
          within(area()).getByRole("tab", { selected: true }).textContent,
          area().querySelectorAll(".flashcard__answer:not([hidden])").length,
        ]).toEqual(["Sammendrag", 0]);
      }
      explore();
      expect(live()).toBe(1);
      await open();
      fireEvent.click(inDialog("Fortsett"));
      await flush();
      expect(live()).toBe(0);
    }
    expect(posts()).toHaveLength(3);
    expect(events.filter((e) => e.startsWith("create") || e.startsWith("revoke"))).toEqual(["create 1", "revoke 1", "create 2", "revoke 2"]);
    expect(count("add beforeunload")).toBe(3);
  });
});

describe("lifecycle (NF11, NF12, NF14)", () => {
  test("Strict Mode: one listener in S4, one URL, one revocation (NF11)", async () => {
    await boot(
      <StrictMode>
        <Home />
      </StrictMode>,
    );
    await results();
    expect([live(), count("create"), count("revoke")]).toEqual([1, 1, 0]);
    await open();
    expect(showModal).toHaveBeenCalledTimes(1);
    fireEvent.click(inDialog("Fortsett"));
    await flush();
    expect([live(), count("revoke"), document.activeElement]).toEqual([0, 1, lastOpp()]);
  });

  test("hidden and shown in S4: no listener while hidden, one again when shown (NF12)", async () => {
    const shown = (visible: boolean) => (
      <Activity mode={visible ? "visible" : "hidden"}>
        <Home />
      </Activity>
    );
    const result = await boot(shown(true));
    await results();
    expect(live()).toBe(1);
    result.rerender(shown(false));
    await flush();
    expect(live()).toBe(0);
    result.rerender(shown(true));
    await flush();
    expect(live()).toBe(1);
  });

  test("unmount in S4: listener removed, URL revoked once (NF14)", async () => {
    await boot();
    await results();
    cleanup();
    expect([live(), count("revoke")]).toEqual([0, 1]);
  });
});

describe("privacy (NF16)", () => {
  test("nothing stored, logged, read or sent elsewhere across sessions", async () => {
    const forbidden = vi.fn(() => {
      throw new Error("forbidden");
    });
    for (const name of ["FileReader", "XMLHttpRequest", "WebSocket", "EventSource"]) vi.stubGlobal(name, forbidden);
    localStorage.clear();
    sessionStorage.clear();
    const spies = [
      forbidden,
      ...(["setItem", "getItem", "removeItem", "clear", "key"] as const).map((n) => vi.spyOn(Storage.prototype, n)),
      vi.spyOn(window, "open").mockImplementation(() => null),
      vi.spyOn(history, "pushState"),
      vi.spyOn(history, "replaceState"),
      ...(["log", "info", "warn", "error", "debug"] as const).map((level) => vi.spyOn(console, level)),
      ...(["arrayBuffer", "text", "slice"] as const).map((n) => vi.spyOn(Blob.prototype, n)),
    ];
    const before = [document.title, location.href];
    await boot();
    await results();
    await open();
    fireEvent.click(inDialog("Fortsett"));
    await flush();
    await results(file("b.txt"));
    for (const spy of spies) expect(spy).not.toHaveBeenCalled();
    expect([localStorage.length, sessionStorage.length, document.cookie]).toEqual([0, 0, ""]);
    expect([document.title, location.href]).toEqual(before);
    expect(sent.map(({ url }) => url)).toEqual([
      "http://127.0.0.1:8000/api/status",
      "http://127.0.0.1:8000/api/generate",
      "http://127.0.0.1:8000/api/generate",
    ]);
  });
});
