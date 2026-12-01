import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { StrictMode } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import Home from "../app/page";
import { AppStatusProvider } from "../components/AppStatusProvider";
import RealControls from "../components/RealControls";
import { RealProvider } from "../components/RealProvider";
import type { StatusResponse } from "../lib/contracts";
import { fakeResponse, stubControllableFetch, validStatus } from "./status-fixtures";

/*
 * Story 2.4: the real-mode start screen (rows RS1–RS6, RS8–RS16, RS18). The real <Home /> with
 * a faked `fetch`: no backend, no provider, no key. jsdom applies no CSS and performs no Tab
 * navigation; layout, focus rings and Chrome's names are RS19's.
 */

const NOTICE =
  "Teksten i dokumentet ditt sendes til Anthropic, en ekstern KI-tjeneste, for å lage studiemateriell. " +
  "AI Study Buddy lagrer ikke dokumentet eller resultatene. Les mer om hvordan Anthropic behandler data.";
const LINK_TEXT = "Les mer om hvordan Anthropic behandler data";
const LINK_NAME = `${LINK_TEXT}, åpnes i ny fane`;
const PRIVACY_URL =
  "https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data";

function guidance(limit: string): string {
  return `Last opp en PDF- eller TXT-fil (maks ${limit} MB) for å få sammendrag, nøkkelbegreper, flashkort og quizspørsmål. PDF-filer får også sidehenvisninger.`;
}

let requests: ReturnType<typeof stubControllableFetch>["requests"];
let fetchMock: ReturnType<typeof stubControllableFetch>["fetchMock"];

beforeEach(() => {
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
  ({ requests, fetchMock } = stubControllableFetch());
});

afterEach(() => {
  cleanup();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

function realStatus(changes: Partial<StatusResponse> = {}): StatusResponse {
  return { ...validStatus(), mode: "real", ...changes };
}

async function reply(status: StatusResponse): Promise<void> {
  await act(async () => {
    requests[requests.length - 1].resolve(fakeResponse(200, status));
  });
}

async function renderReal(changes: Partial<StatusResponse> = {}) {
  const result = render(<Home />);
  await reply(realStatus(changes));
  return result;
}

const main = () => screen.getByRole("main");
const upload = () => screen.getByRole("region", { name: "Opplasting og innstillinger" });
const results = () => screen.getByRole("region", { name: "Resultater" });
const notice = () => document.querySelector<HTMLElement>(".notice-info");
const link = () => screen.getByRole("link");
const button = (name: string) => within(upload()).getByRole("button", { name });
const language = () => screen.getByLabelText<HTMLSelectElement>("Språk på resultatene");
const level = () => screen.getByLabelText<HTMLSelectElement>("Detaljnivå");
const course = () => screen.getByLabelText<HTMLInputElement>("Emnekode (valgfritt)");

/** The text without the hidden arrow and suffix. */
function visibleText(element: HTMLElement): string {
  const copy = element.cloneNode(true) as HTMLElement;
  copy.querySelectorAll('[aria-hidden="true"], .sr-only').forEach((node) => node.remove());
  return copy.textContent ?? "";
}

function options(select: HTMLSelectElement): [string, string][] {
  return [...select.options].map((option) => [option.value, option.text]);
}

function expectNothingReal(): void {
  expect(notice()).toBeNull();
  expect(screen.queryByRole("link")).toBeNull();
  expect(document.getElementById("real-guidance")).toBeNull();
  expect(document.querySelector('[id^="real-"]')).toBeNull();
  expect(screen.queryByRole("button", { name: "Generer" })).toBeNull();
}

describe("the external-AI notice (RS1–RS3)", () => {
  test("first in main, with the exact text and a decorative icon (RS1)", async () => {
    await renderReal();
    expect(main().firstElementChild).toBe(notice());
    expect(notice()?.getAttribute("role")).toBe("note");
    expect(notice()?.nextElementSibling).toBe(upload());
    expect(visibleText(notice()!)).toBe(NOTICE);
    const icon = notice()!.querySelector("svg");
    expect(icon?.getAttribute("aria-hidden")).toBe("true");
    expect(icon?.getAttribute("focusable")).toBe("false");
    expect(document.querySelectorAll(".notice-info")).toHaveLength(1);
  });

  test("it stays unchanged through every interaction and has no close control (RS2)", async () => {
    await renderReal();
    const before = notice()!.outerHTML;
    fireEvent.change(language(), { target: { value: "en" } });
    fireEvent.change(level(), { target: { value: "brief" } });
    fireEvent.change(course(), { target: { value: "LOG201" } });
    fireEvent.click(button("Last opp"));
    fireEvent.click(button("Generer"));
    expect(notice()!.outerHTML).toBe(before);
    expect(within(notice()!).queryByRole("button")).toBeNull();
    expect(screen.getByRole("status").textContent).toBe("");
  });

  test("the privacy link (RS3)", async () => {
    await renderReal();
    expect(link().getAttribute("href")).toBe(PRIVACY_URL);
    expect(link().getAttribute("target")).toBe("_blank");
    expect(link().getAttribute("rel")).toBe("noopener");
    expect(visibleText(link())).toBe(LINK_TEXT);
    expect(screen.getByRole("link", { name: LINK_NAME })).toBe(link());
    expect(link().getAttribute("aria-label")).toBeNull();
    expect(link().getAttribute("title")).toBeNull();
    const [arrow, suffix] = [...link().children];
    expect([arrow.getAttribute("aria-hidden"), arrow.textContent]).toEqual(["true", " ↗"]);
    expect([suffix.className, suffix.textContent]).toEqual(["sr-only", ", åpnes i ny fane"]);
    expect(link().nextSibling?.textContent).toBe(".");
    expect(link().parentElement?.lastChild).toBe(link().nextSibling);
  });
});

describe("other states and demo mode (RS4, RS5)", () => {
  test("nothing in S0, S0x and while retrying (RS4)", async () => {
    render(<Home />);
    expectNothingReal();
    await act(async () => requests[0].reject(new TypeError("Failed to fetch")));
    expectNothingReal();
    fireEvent.click(screen.getByRole("button", { name: "Prøv igjen" }));
    expectNothingReal();
    expect(upload().children).toHaveLength(0);
  });

  test("nothing in demo S1 (RS5)", async () => {
    render(<Home />);
    await reply(validStatus());
    expectNothingReal();
    expect(main().firstElementChild?.className).toBe("demo-banner");
    expect(main().children).toHaveLength(3);
    expect(upload().children).toHaveLength(1);
    expect(results().children).toHaveLength(1);
  });
});

describe("focus after a successful Prøv igjen (RS6, G-2)", () => {
  async function failThenRetry(strict: boolean): Promise<void> {
    render(strict ? <StrictMode><Home /></StrictMode> : <Home />);
    await act(async () => requests[requests.length - 1].reject(new TypeError("Failed to fetch")));
    const retry = screen.getByRole("button", { name: "Prøv igjen" });
    retry.focus();
    fireEvent.click(retry);
    await reply(realStatus());
  }

  test.each([false, true])("Last opp gets focus (strict mode %s)", async (strict) => {
    await failThenRetry(strict);
    expect(document.activeElement).toBe(button("Last opp"));
  });

  test("the first load moves no focus", async () => {
    await renderReal();
    expect(document.activeElement).toBe(document.body);
  });
});

describe("the guidance (RS8)", () => {
  test.each([
    [10_485_760, "10"],
    [2_621_440, "2,5"],
    [1_572_864, "1,5"],
    [10_485_759, "9,9"],
  ])("a limit of %i bytes is shown as %s", async (bytes, shown) => {
    await renderReal({ limits: { ...validStatus().limits, max_upload_bytes: bytes } });
    expect(results().children).toHaveLength(1);
    const paragraph = results().firstElementChild!;
    expect([paragraph.tagName, paragraph.id, paragraph.className]).toEqual(["P", "real-guidance", "real-guidance"]);
    expect(paragraph.textContent).toBe(guidance(shown));
  });
});

describe("the settings (RS9–RS12)", () => {
  test("labels, order, options and defaults from status (RS9)", async () => {
    await renderReal();
    expect([...upload().querySelectorAll("label")].map((label) => label.textContent)).toEqual([
      "Språk på resultatene",
      "Detaljnivå",
      "Emnekode (valgfritt)",
    ]);
    expect(options(language())).toEqual([["nb", "Norsk bokmål"], ["en", "Engelsk"]]);
    expect(options(level())).toEqual([["brief", "Kort"], ["standard", "Standard"], ["detailed", "Detaljert"]]);
    expect([language().value, level().value, course().value]).toEqual(["nb", "standard", ""]);
    expect([language().disabled, level().disabled, course().disabled]).toEqual([false, false, false]);
  });

  test("other values, order and defaults (RS10)", async () => {
    await renderReal({
      options: {
        output_language: { values: ["en", "nb"], default: "en" },
        detail_level: { values: ["detailed", "brief"], default: "brief" },
      },
    });
    expect(options(language())).toEqual([["en", "Engelsk"], ["nb", "Norsk bokmål"]]);
    expect(options(level())).toEqual([["detailed", "Detaljert"], ["brief", "Kort"]]);
    expect([language().value, level().value]).toEqual(["en", "brief"]);
  });

  test("the course code input, and every field shows what the student chooses (RS11)", async () => {
    await renderReal();
    expect(course().type).toBe("text");
    expect(course().placeholder).toBe("f.eks. LOG201");
    expect(course().maxLength).toBe(100);
    expect(course().getAttribute("autocomplete")).toBe("off");
    fireEvent.change(course(), { target: { value: "LOG201" } });
    fireEvent.change(language(), { target: { value: "en" } });
    fireEvent.change(level(), { target: { value: "detailed" } });
    expect([course().value, language().value, level().value]).toEqual(["LOG201", "en", "detailed"]);
  });

  test("unique ids, one label each, no aria-label anywhere (RS12)", async () => {
    await renderReal();
    const ids = [...document.querySelectorAll("[id]")].map((element) => element.id);
    expect(new Set(ids).size).toBe(ids.length);
    // The hidden file input is opened by its button and needs no label (Story 2.5, CC-25).
    for (const control of upload().querySelectorAll("select, input:not([type=file])")) {
      expect(document.querySelectorAll(`label[for="${control.id}"]`)).toHaveLength(1);
    }
    expect([...main().querySelectorAll("[aria-label]")].map((e) => e.tagName)).toEqual(["SECTION", "SECTION"]);
  });
});

function pressEveryWay(element: HTMLElement): void {
  fireEvent.click(element);
  for (const key of ["Enter", " "]) {
    fireEvent.keyDown(element, { key });
    fireEvent.keyUp(element, { key });
    fireEvent.click(element, { detail: 0 }); // what the browser sends for Enter and Space
  }
}

/** Chooses a file through the hidden input, as the browser's picker does (Story 2.5, CC-25). */
function chooseFile(): void {
  const input = document.querySelector<HTMLInputElement>('input[type="file"]')!;
  fireEvent.change(input, { target: { files: [new File(["x"], "a.pdf")] } });
}

describe("the buttons (RS13–RS15)", () => {
  async function renderControls(props: Parameters<typeof RealControls>[0]) {
    render(<AppStatusProvider><RealProvider><RealControls {...props} /></RealProvider></AppStatusProvider>);
    await reply(realStatus());
    return screen.getByRole("button", { name: "Generer" });
  }

  test("Generer without a file is unavailable, focusable and guarded (RS13)", async () => {
    await renderReal();
    const generate = button("Generer");
    expect(generate.getAttribute("aria-disabled")).toBe("true");
    expect(generate.hasAttribute("disabled")).toBe(false);
    expect([generate.getAttribute("type"), generate.tabIndex]).toEqual(["button", 0]);
    generate.focus();
    const before = document.body.innerHTML;
    pressEveryWay(generate);
    expect(document.activeElement).toBe(generate);
    expect(document.body.innerHTML).toBe(before);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  test("the guard itself: no file, no call (RS13)", async () => {
    const onGenerate = vi.fn();
    pressEveryWay(await renderControls({ onGenerate }));
    expect(onGenerate).not.toHaveBeenCalled();
  });

  test("with a file: available, one call per activation (RS14)", async () => {
    const onGenerate = vi.fn();
    const generate = await renderControls({ onGenerate });
    chooseFile();
    expect(generate.hasAttribute("aria-disabled")).toBe(false);
    fireEvent.click(generate);
    expect(onGenerate).toHaveBeenCalledTimes(1);
    expect(onGenerate).toHaveBeenCalledWith();
  });

  test("with a file but no handler, nothing happens (RS14)", async () => {
    const generate = await renderControls({});
    chooseFile();
    fireEvent.click(generate);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  test("Generer is described by the guidance (RS14)", async () => {
    await renderReal();
    const id = button("Generer").getAttribute("aria-describedby");
    expect(id).toBe("real-guidance");
    expect(document.getElementById(id!)?.textContent).toBe(guidance("10"));
  });

  test("Last opp is available and focusable, and a click only opens the picker (RS15; Story 2.5, SV-25)", async () => {
    await renderReal();
    const uploadButton = button("Last opp");
    expect(uploadButton.hasAttribute("aria-disabled")).toBe(false);
    expect(uploadButton.hasAttribute("disabled")).toBe(false);
    expect([uploadButton.getAttribute("type"), uploadButton.tabIndex]).toEqual(["button", 0]);
    expect(uploadButton.textContent).toBe("Last opp");
    const opened = vi.spyOn(HTMLInputElement.prototype, "click").mockImplementation(() => {});
    uploadButton.focus();
    const before = document.body.innerHTML;
    fireEvent.click(uploadButton);
    expect(opened).toHaveBeenCalledTimes(1);
    expect(opened.mock.instances[0]).toBe(document.querySelector('input[type="file"]'));
    expect(document.activeElement).toBe(uploadButton);
    expect(document.body.innerHTML).toBe(before);
  });
});

describe("the whole page (RS16, RS18)", () => {
  test("tab order, no form, nothing announced (RS16)", async () => {
    await renderReal();
    const focusable = main().querySelectorAll<HTMLElement>(
      "button:not([disabled]), select:not([disabled]), input:not([disabled]):not([tabindex='-1']), textarea, a[href], [tabindex]:not([tabindex='-1'])",
    );
    expect([...focusable].map((element) => element.id || visibleText(element))).toEqual([
      LINK_TEXT,
      "Last opp",
      "real-output-language",
      "real-detail-level",
      "real-course-code",
      "Generer",
    ]);
    expect([...main().querySelectorAll("[tabindex]")]).toEqual([document.querySelector('input[type="file"]')]);
    expect(document.querySelector("form")).toBeNull();
    expect(screen.getByRole("status").textContent).toBe("");
    expect(main().querySelector('[role="alert"], [aria-live], [draggable], dialog')).toBeNull();
  });

  test("Enter in the course code and dropped files do nothing (RS16)", async () => {
    await renderReal();
    const before = document.body.innerHTML;
    fireEvent.keyDown(course(), { key: "Enter" });
    fireEvent.keyPress(course(), { key: "Enter", charCode: 13 });
    for (const target of [main(), upload(), button("Last opp")]) {
      // `true`: no handler called preventDefault, so there is no drop target.
      expect(fireEvent.dragOver(target)).toBe(true);
      expect(fireEvent.drop(target)).toBe(true);
    }
    expect(document.body.innerHTML).toBe(before);
  });

  test("exactly one request, GET /api/status, whatever the student does (RS18)", async () => {
    const opened = vi.spyOn(window, "open").mockImplementation(() => null);
    const store = vi.spyOn(Storage.prototype, "setItem");
    await renderReal();
    fireEvent.change(language(), { target: { value: "en" } });
    fireEvent.change(course(), { target: { value: "LOG201" } });
    for (const name of ["Last opp", "Generer"]) pressEveryWay(button(name));
    fireEvent.focus(link());
    fireEvent.mouseOver(link());
    expect(requests.map((request) => [request.init.method, request.url])).toEqual([
      ["GET", "http://127.0.0.1:8000/api/status"],
    ]);
    expect(opened).not.toHaveBeenCalled();
    expect(store).not.toHaveBeenCalled();
    expect(document.head.querySelector(`link[href^="https://"]`)).toBeNull();
  });

  test("the settings survive a re-render and no demo control exists (RS2, RS5)", async () => {
    const { rerender } = await renderReal();
    fireEvent.change(course(), { target: { value: "LOG201" } });
    rerender(<Home />);
    expect(course().value).toBe("LOG201");
    expect(document.querySelector(".demo-banner, .settings-note, .demo-guidance")).toBeNull();
    expect(screen.queryByRole("button", { name: "Vis eksempel" })).toBeNull();
  });
});
