import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { StrictMode } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import Home from "../app/page";
import { AppStatusProvider } from "../components/AppStatusProvider";
import RealControls from "../components/RealControls";
import { RealProvider, useRealFlow } from "../components/RealProvider";
import type { StatusResponse } from "../lib/contracts";
import { fakeResponse, stubControllableFetch, validStatus } from "./status-fixtures";

/*
 * Story 2.5: choosing a file in real mode (rows FC1–FC7, FC9, FC10, FC13–FC17, FC19–FC22). The
 * real <Home /> with a faked `fetch` and synthetic files. No backend, provider, key or real
 * document. The picker itself, layout and Chrome's descriptions are FC23's.
 */

const LIMIT = 10_485_760;
const TYPE_TEXT = "Bare PDF- og TXT-filer støttes.";
const SIZE_TEXT = "Filen er større enn 10 MB. Velg en mindre fil.";

let requests: ReturnType<typeof stubControllableFetch>["requests"];
let fetchMock: ReturnType<typeof stubControllableFetch>["fetchMock"];

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  ({ requests, fetchMock } = stubControllableFetch());
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

async function reply(changes: Partial<StatusResponse> = {}): Promise<void> {
  await act(async () => {
    requests[requests.length - 1].resolve(fakeResponse(200, { ...validStatus(), mode: "real", ...changes }));
  });
}

async function renderReal(changes: Partial<StatusResponse> = {}, strict = false) {
  const result = render(strict ? <StrictMode><Home /></StrictMode> : <Home />);
  await reply(changes);
  return result;
}

/** A file of `size` bytes whose contents can never be read. */
function file(name: string, size = 1000): File {
  const made = new File([], name);
  Object.defineProperty(made, "size", { value: size });
  for (const method of ["arrayBuffer", "text", "stream", "slice", "bytes"]) {
    Object.defineProperty(made, method, {
      value: () => {
        throw new Error("the file was read");
      },
    });
  }
  return made;
}

const main = () => screen.getByRole("main");
const upload = () => screen.getByRole("region", { name: "Opplasting og innstillinger" });
const results = () => screen.getByRole("region", { name: "Resultater" });
const button = (name: string) => within(upload()).getByRole("button", { name });
const input = () => document.querySelector<HTMLInputElement>('input[type="file"]')!;
const chip = () => document.querySelector<HTMLElement>(".file-chip");
const region = () => screen.getByRole("status");
const texts = () => [...chip()!.querySelectorAll("p")].map((p) => p.textContent);
const descriptions = () => ["Last opp", "Generer"].map((name) => button(name).getAttribute("aria-describedby"));

/** What the browser does when the student chooses `files` (none: an empty selection). */
function change(...files: File[]): void {
  fireEvent.change(input(), { target: { files } });
}

async function tick(): Promise<void> {
  await act(async () => {
    vi.advanceTimersByTime(0);
  });
}

async function choose(chosen: File): Promise<void> {
  change(chosen);
  await tick();
}

const GOOD = () => file("a.pdf");
const BAD_TYPE = () => file("a.docx");
const TOO_BIG = () => file("stor.pdf", LIMIT + 1);

function expectValid(name: string, meta: string): void {
  expect(chip()!.className).toBe("file-chip");
  expect(texts()).toEqual([name, meta]);
  expect(region().textContent).toBe(`Fil valgt: ${name}`);
  expect(descriptions()).toEqual([null, null]);
  expect(button("Generer").hasAttribute("aria-disabled")).toBe(false);
  expect(document.getElementById("real-file-problem")).toBeNull();
}

function expectProblem(name: string, meta: string, text: string): void {
  expect(chip()!.className).toBe("file-chip file-chip-problem");
  expect(texts()).toEqual([name, meta, text]);
  expect(region().textContent).toBe(text);
  expect(descriptions()).toEqual(["real-file-problem", "real-file-problem"]);
  expect(button("Generer").getAttribute("aria-disabled")).toBe("true");
  expect(document.querySelectorAll("#real-file-problem")).toHaveLength(1);
  expect(chip()!.contains(document.getElementById("real-file-problem"))).toBe(true);
  expect(document.getElementById("real-file-problem")!.textContent).toBe(text);
}

describe("the file input and Last opp (FC1–FC3)", () => {
  test("a hidden native input for one file, out of the tab order (FC1)", async () => {
    await renderReal();
    expect(document.querySelectorAll('input[type="file"]')).toHaveLength(1);
    expect(input().className).toBe("sr-only");
    expect([input().tabIndex, input().getAttribute("aria-hidden")]).toEqual([-1, "true"]);
    expect(input().multiple).toBe(false);
    expect(input().hasAttribute("required") || input().hasAttribute("webkitdirectory")).toBe(false);
    expect(button("Last opp").nextElementSibling).toBe(input());
  });

  test.each([
    [["application/pdf", "text/plain"], ".pdf,.txt,application/pdf,text/plain"],
    [["text/plain"], ".pdf,.txt,text/plain"],
    [[], ".pdf,.txt"],
  ])("accept follows status %j (FC2)", async (accepted_types, accept) => {
    await renderReal({ accepted_types });
    expect(input().accept).toBe(accept);
  });

  test("each activation opens the picker once; focus stays (FC3)", async () => {
    await renderReal();
    const opened = vi.spyOn(HTMLInputElement.prototype, "click").mockImplementation(() => {});
    const last = button("Last opp");
    expect([last.hasAttribute("aria-disabled"), last.hasAttribute("disabled"), last.tabIndex]).toEqual([false, false, 0]);
    last.focus();
    fireEvent.click(last);
    fireEvent.click(last, { detail: 0 });
    expect(opened).toHaveBeenCalledTimes(2);
    expect(opened.mock.instances.every((instance) => (instance as unknown) === input())).toBe(true);
    expect(document.activeElement).toBe(last);
    await choose(GOOD());
    expect(document.activeElement).toBe(last);
    fireEvent.click(last);
    expect(opened).toHaveBeenCalledTimes(3);
  });

  test("Prøv igjen still focuses Last opp (FC3, G-2)", async () => {
    render(<Home />);
    await act(async () => requests[0].reject(new TypeError("Failed to fetch")));
    fireEvent.click(screen.getByRole("button", { name: "Prøv igjen" }));
    await reply();
    expect(document.activeElement).toBe(button("Last opp"));
  });

  test("a label or a drop does not choose a file; Generer does not open the picker (FC1)", async () => {
    await renderReal();
    const opened = vi.spyOn(HTMLInputElement.prototype, "click").mockImplementation(() => {});
    for (const target of [main(), upload(), button("Last opp")]) {
      expect(fireEvent.dragOver(target)).toBe(true);
      expect(fireEvent.drop(target, { dataTransfer: { files: [GOOD()] } })).toBe(true);
    }
    fireEvent.click(button("Generer"));
    expect(opened).not.toHaveBeenCalled();
    expect(chip()).toBeNull();
  });
});

describe("cancel, replace and repeat (FC4–FC6)", () => {
  async function expectUnchanged(act_: () => void): Promise<void> {
    const before = document.body.innerHTML;
    act_();
    await tick();
    expect(document.body.innerHTML).toBe(before);
  }

  test.each([
    ["before a choice", null],
    ["after a valid choice", GOOD],
    ["after a problem", BAD_TYPE],
  ])("a cancelled picker changes and announces nothing, %s (FC4)", async (_, first) => {
    await renderReal();
    if (first !== null) await choose(first());
    const announced = vi.spyOn(Node.prototype, "textContent", "set");
    await expectUnchanged(() => fireEvent(input(), new Event("cancel", { bubbles: true })));
    await expectUnchanged(() => change());
    await expectUnchanged(() => fireEvent.change(input(), { target: { files: null } }));
    expect(announced).not.toHaveBeenCalled();
  });

  const CASES: Record<string, [() => File, () => void]> = {
    good: [GOOD, () => expectValid("a.pdf", "PDF · 0,1 MB")],
    "good txt": [() => file("b.TXT", 2_516_582), () => expectValid("b.TXT", "TXT · 2,4 MB")],
    type: [BAD_TYPE, () => expectProblem("a.docx", "0,1 MB", TYPE_TEXT)],
    size: [TOO_BIG, () => expectProblem("stor.pdf", "PDF · 10,1 MB", SIZE_TEXT)],
    both: [() => file("x.exe", LIMIT + 1), () => expectProblem("x.exe", "10,1 MB", TYPE_TEXT)],
    limit: [() => file("akkurat.pdf", LIMIT), () => expectValid("akkurat.pdf", "PDF · 10 MB")],
    empty: [() => file("tom.txt", 0), () => expectValid("tom.txt", "TXT · 0 MB")],
  };
  const pairs = Object.keys(CASES).flatMap((first) => Object.keys(CASES).map((second) => [first, second]));

  test.each(pairs)("%s, then %s: only the new file counts (FC5, FC6)", async (first, second) => {
    await renderReal();
    for (const key of [first, second]) {
      const [make, expectIt] = CASES[key];
      await choose(make());
      expectIt();
      expect(document.querySelectorAll(".file-chip")).toHaveLength(1);
      expect(input().value).toBe("");
    }
  });

  test.each([GOOD, BAD_TYPE])("the same file again is announced again (FC6)", async (make) => {
    await renderReal();
    const same = make();
    await choose(same);
    const text = region().textContent;
    change(same);
    expect(region().textContent).toBe("");
    await tick();
    expect(region().textContent).toBe(text);
  });

  test("the input's value is cleared after every choice (FC6)", async () => {
    await renderReal();
    const cleared = vi.fn();
    Object.defineProperty(input(), "value", { get: () => "", set: cleared, configurable: true });
    for (const make of [GOOD, BAD_TYPE, TOO_BIG]) {
      cleared.mockClear();
      await choose(make());
      expect(cleared.mock.calls).toEqual([[""]]);
    }
  });

  test("the same name with another size; the first of several files (FC6, FC2)", async () => {
    await renderReal();
    await choose(file("a.pdf", LIMIT + 1));
    expectProblem("a.pdf", "PDF · 10,1 MB", SIZE_TEXT);
    await choose(file("a.pdf", LIMIT));
    expectValid("a.pdf", "PDF · 10 MB");
    change(file("b.txt"), file("c.pdf"));
    await tick();
    expectValid("b.txt", "TXT · 0,1 MB");
  });

  test("it works in Strict Mode (FC5)", async () => {
    await renderReal({}, true);
    await choose(TOO_BIG());
    expectProblem("stor.pdf", "PDF · 10,1 MB", SIZE_TEXT);
    await choose(GOOD());
    expectValid("a.pdf", "PDF · 0,1 MB");
  });
});

describe("the chip (FC7, FC9, FC10)", () => {
  test.each([[GOOD, 2], [TOO_BIG, 2]])("decorative icon, not interactive, not a live region (FC7)", async (make, paths) => {
    await renderReal();
    expect(chip()).toBeNull();
    await choose(make());
    const icons = chip()!.querySelectorAll("svg");
    expect(icons).toHaveLength(1);
    expect([icons[0].getAttribute("aria-hidden"), icons[0].getAttribute("focusable")]).toEqual(["true", "false"]);
    expect(icons[0].children).toHaveLength(paths);
    expect(chip()!.querySelector("button, a, input, [tabindex], [role], [aria-live], [title], [aria-label]")).toBeNull();
    expect(chip()!.hasAttribute("role") || chip()!.hasAttribute("tabindex")).toBe(false);
    expect(chip()!.previousElementSibling).toBe(input());
  });

  test("the icon differs between a valid file and a problem (FC7)", async () => {
    await renderReal();
    await choose(GOOD());
    expect(chip()!.querySelector("svg circle")).toBeNull();
    await choose(BAD_TYPE());
    expect(chip()!.querySelector("svg circle")).not.toBeNull();
  });

  test.each([
    "<img src=x onerror=alert(1)>.pdf",
    "<script>alert(1)</script>.txt",
    "a&amp;b.txt",
    "æøå ÆØÅ.pdf",
    "講義 ノート.pdf",
    "😀👩‍🎓.txt",
    "x\u202Efdp.txt",
    "\u2066a\u2069.pdf",
    "a  b   c.pdf",
    "a.b.c.d.pdf",
    "{{7*7}} ${1} %00 ' \" `.pdf",
    `${"svært-langt-navn-".repeat(14)}.pdf`,
    `${"W".repeat(251)}.txt`,
  ])("the name %j is plain text (FC9)", async (name) => {
    await renderReal();
    const title = document.title;
    await choose(file(name));
    const shown = chip()!.querySelector(".file-chip__name")!;
    expect(shown.innerHTML.startsWith("<bdi>")).toBe(true);
    const bdi = shown.firstElementChild!;
    expect([shown.childNodes.length, bdi.childNodes.length, bdi.firstChild!.nodeType]).toEqual([1, 1, Node.TEXT_NODE]);
    expect(bdi.textContent).toBe(name);
    expect(region().textContent).toBe(`Fil valgt: ${name}`);
    expect(region().children).toHaveLength(0);
    expect(document.querySelector("img, script, iframe")).toBeNull();
    expect(document.title).toBe(title);
  });

  test.each(["a.docx", "a.html", "uten-endelse", ".pdf"])("an unsupported type is not named: %s (FC10)", async (name) => {
    await renderReal();
    await choose(file(name));
    expectProblem(name, "0,1 MB", TYPE_TEXT);
  });
});

describe("problems and Generer (FC13–FC15, FC17)", () => {
  test.each([
    [LIMIT, "10"],
    [2_621_440, "2,5"],
    [10_485_759, "9,9"],
  ])("the size text has the limit %i from status (FC13)", async (max_upload_bytes, shown) => {
    await renderReal({ limits: { ...validStatus().limits, max_upload_bytes } });
    await choose(file("a.pdf", max_upload_bytes + 1));
    const text = `Filen er større enn ${shown} MB. Velg en mindre fil.`;
    expect(document.getElementById("real-file-problem")!.textContent).toBe(text);
    expect(region().textContent).toBe(text);
    expect(main().textContent!.split(text)).toHaveLength(2);
    await choose(file("a.pdf", max_upload_bytes));
    expect(document.getElementById("real-file-problem")).toBeNull();
  });

  test("Generer: unavailable, never natively disabled, and guarded, without a valid file (FC15)", async () => {
    const onGenerate = vi.fn();
    render(<AppStatusProvider><RealProvider><RealControls onGenerate={onGenerate} /></RealProvider></AppStatusProvider>);
    await reply();
    const generate = screen.getByRole("button", { name: "Generer" });
    for (const make of [null, BAD_TYPE, TOO_BIG, GOOD, BAD_TYPE]) {
      if (make !== null) change(make());
      const valid = make === GOOD;
      expect(generate.getAttribute("aria-disabled")).toBe(valid ? null : "true");
      expect(generate.hasAttribute("disabled")).toBe(false);
      onGenerate.mockClear();
      fireEvent.click(generate);
      expect(onGenerate).toHaveBeenCalledTimes(valid ? 1 : 0);
      if (valid) expect(onGenerate).toHaveBeenCalledWith();
    }
  });

  test("interim: with a valid file the page's Generer is available and starts nothing (FC17)", async () => {
    await renderReal();
    await choose(GOOD());
    const generate = button("Generer");
    generate.focus();
    const before = document.body.innerHTML;
    fireEvent.click(generate);
    fireEvent.click(generate, { detail: 0 });
    await tick();
    expect(document.body.innerHTML).toBe(before);
    expect(document.activeElement).toBe(generate);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  test("descriptions: guidance in S1, the problem, nothing when valid (FC14)", async () => {
    await renderReal();
    expect(descriptions()).toEqual([null, "real-guidance"]);
    await choose(TOO_BIG());
    expect(descriptions()).toEqual(["real-file-problem", "real-file-problem"]);
    await choose(GOOD());
    expect(descriptions()).toEqual([null, null]);
    for (const id of descriptions()) expect(id === null || document.getElementById(id) !== null).toBe(true);
  });
});

describe("announcements (FC16)", () => {
  test("nothing on load", async () => {
    await renderReal();
    await tick();
    expect(region().textContent).toBe("");
  });

  test.each([
    [GOOD, "Fil valgt: a.pdf"],
    [BAD_TYPE, TYPE_TEXT],
    [TOO_BIG, SIZE_TEXT],
  ])("cleared, then set once on the next tick", async (make, text) => {
    await renderReal();
    await choose(file("først.pdf"));
    change(make());
    expect(region().textContent).toBe("");
    const set = vi.spyOn(Node.prototype, "textContent", "set");
    await tick();
    expect(region().textContent).toBe(text);
    expect(set.mock.instances.filter((node) => (node as unknown) === region())).toHaveLength(1);
  });

  test("a quick second choice announces only the last", async () => {
    await renderReal();
    change(BAD_TYPE());
    change(GOOD());
    await tick();
    expectValid("a.pdf", "PDF · 0,1 MB");
  });

  test("one live region and no alert", async () => {
    await renderReal();
    for (const make of [GOOD, BAD_TYPE, TOO_BIG]) {
      await choose(make());
      expect(document.querySelectorAll('[aria-live], [role="status"]')).toHaveLength(1);
      expect(document.querySelector('[role="alert"]')).toBeNull();
    }
  });
});

describe("the rest of the page (FC19–FC22)", () => {
  test("settings and notice survive every choice (FC19)", async () => {
    await renderReal();
    const language = screen.getByLabelText<HTMLSelectElement>("Språk på resultatene");
    const level = screen.getByLabelText<HTMLSelectElement>("Detaljnivå");
    const course = screen.getByLabelText<HTMLInputElement>("Emnekode (valgfritt)");
    const notice = document.querySelector(".notice-info")!;
    const before = notice.outerHTML;
    fireEvent.change(language, { target: { value: "en" } });
    fireEvent.change(level, { target: { value: "brief" } });
    fireEvent.change(course, { target: { value: "LOG201" } });
    for (const make of [GOOD, BAD_TYPE, TOO_BIG, GOOD]) {
      await choose(make());
      expect([language.value, level.value, course.value]).toEqual(["en", "brief", "LOG201"]);
      expect([language.isConnected, level.isConnected, course.isConnected]).toEqual([true, true, true]);
      expect(main().firstElementChild).toBe(notice);
      expect(notice.outerHTML).toBe(before);
    }
    fireEvent.change(level, { target: { value: "detailed" } });
    expectValid("a.pdf", "PDF · 0,1 MB");
  });

  test("nothing is read, stored or sent (FC20)", async () => {
    const forbidden = () => {
      throw new Error("forbidden");
    };
    const reader = vi.fn(forbidden);
    vi.stubGlobal("FileReader", reader);
    vi.stubGlobal("XMLHttpRequest", vi.fn(forbidden));
    vi.stubGlobal("indexedDB", { open: forbidden });
    vi.stubGlobal("caches", { open: forbidden });
    Object.defineProperty(navigator, "sendBeacon", { value: forbidden, configurable: true });
    const objectUrl = vi.fn(forbidden);
    vi.stubGlobal("URL", Object.assign(URL, { createObjectURL: objectUrl }));
    const stored = vi.spyOn(Storage.prototype, "setItem");
    const opened = vi.spyOn(window, "open").mockImplementation(() => null);
    const blob = [vi.spyOn(Blob.prototype, "slice"), vi.spyOn(Blob.prototype, "text"), vi.spyOn(Blob.prototype, "arrayBuffer")];
    await renderReal();
    for (const make of [GOOD, BAD_TYPE, TOO_BIG, () => file("b.txt", 0), () => file("akkurat.pdf", LIMIT)]) {
      await choose(make()); // its own read methods throw
      fireEvent.click(button("Generer"));
      await tick();
    }
    await act(async () => {
      vi.advanceTimersByTime(60_000);
    });
    expect(requests.map((request) => [request.init.method, request.url, request.init.body])).toEqual([
      ["GET", "http://127.0.0.1:8000/api/status", undefined],
    ]);
    for (const spy of [reader, objectUrl, stored, opened, ...blob]) expect(spy).not.toHaveBeenCalled();
    expect(document.cookie).toBe("");
    Reflect.deleteProperty(URL, "createObjectURL");
    Reflect.deleteProperty(navigator, "sendBeacon");
  });

  test("the file is kept in memory as the same reference (FC20)", async () => {
    const seen: (File | null)[] = [];
    function Probe() {
      const flow = useRealFlow();
      seen.push(flow.file);
      return null;
    }
    render(<AppStatusProvider><RealProvider><RealControls /><Probe /></RealProvider></AppStatusProvider>);
    await reply();
    const chosen = GOOD();
    change(chosen);
    expect(seen[seen.length - 1]).toBe(chosen);
    expect(() => render(<Probe />)).toThrow("useRealFlow must be used inside <RealProvider>.");
  });

  test("no input and no chip in S0, S0x and demo (FC21)", async () => {
    render(<Home />);
    const none = () => {
      expect(input()).toBeNull();
      expect(chip()).toBeNull();
    };
    none();
    await act(async () => requests[0].reject(new TypeError("Failed to fetch")));
    none();
    fireEvent.click(screen.getByRole("button", { name: "Prøv igjen" }));
    none();
    await act(async () => requests[1].resolve(fakeResponse(200, validStatus())));
    none();
    expect(main().children).toHaveLength(3);
    expect(button("Last opp").hasAttribute("disabled")).toBe(true);
  });

  test("the guidance is shown only until a file is chosen (FC22)", async () => {
    await renderReal();
    expect(results().children).toHaveLength(1);
    for (const make of [BAD_TYPE, GOOD]) {
      await choose(make());
      expect(document.getElementById("real-guidance")).toBeNull();
      expect(results().children).toHaveLength(0);
    }
  });
});
