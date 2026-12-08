import { act, fireEvent, render, screen, within } from "@testing-library/react";
import { createElement } from "react";
import { describe, expect, test, vi } from "vitest";
import Home from "../app/page";
import { DemoProvider, useDemoFlow } from "../components/DemoProvider";
import StatusRegion, { announce } from "../components/StatusRegion";
import {
  RECORDED_TEXT,
  advance,
  currentFake,
  demoRequests,
  region,
  renderHome,
  replyDemo,
  resultsSection,
  setupDemoTest,
  showExample,
  uploadSection,
  watchRegion,
} from "./demo-fixtures";

/*
 * Story 1.21: Tilbake til start (matrix rows BS1–BS14). Page rows render <Home /> with the
 * recorded demo reply through demo-fixtures.ts; BS13 uses its own minimal harness. jsdom
 * applies no CSS and performs no Tab navigation, so layout, wrapping, visible focus and real
 * keyboard use are the manual checks MB1–MB10.
 */

setupDemoTest();

const RESULTS_HEADING = "Eksempelresultater (ikke generert nå)";
const GUIDANCE =
  "Prøv appen med en ferdig eksempelforelesning om lagerstyring og logistikk. Trykk «Vis eksempel» for å se resultatene.";
const BACK = "Tilbake til start";
const IN_PROGRESS = JSON.stringify({
  error_code: "generation_in_progress",
  message: "En annen generering kjører allerede.",
});
const INVALID_REQUEST = JSON.stringify({
  error_code: "invalid_request",
  message: "Forespørselen hadde feil format.",
});

type RecordedEntry = { pages: number[] };
type RecordedResults = {
  summary: RecordedEntry;
  flashcards: RecordedEntry[];
  quiz: RecordedEntry[];
  key_concepts: RecordedEntry[];
};
/** The recorded envelope (Story 3.2 FI1): the counts below are derived from it. */
const RECORDED = JSON.parse(RECORDED_TEXT) as { results: RecordedResults };
const CARDS = RECORDED.results.flashcards.length;
const QUIZ = RECORDED.results.quiz.length;

/** Data guards on the recorded envelope (Story 3.2 ST24): derived expectations need these. */
const TEXT_PAGES = [1, 2, 3, 5, 6];

function expectRecordedGuards(results: RecordedResults): void {
  for (const list of [results.flashcards, results.quiz, results.key_concepts]) {
    expect(list.length).toBeGreaterThanOrEqual(5);
  }
  for (const entry of [results.summary, ...results.flashcards, ...results.quiz, ...results.key_concepts]) {
    expect(entry.pages.length).toBeGreaterThan(0);
    entry.pages.forEach((page, index) => {
      expect(TEXT_PAGES).toContain(page);
      if (index > 0) expect(page).toBeGreaterThan(entry.pages[index - 1]);
    });
  }
}

/** Demo S4 on the page: S1, `Vis eksempel` focused and clicked, the recorded reply applied. */
async function showResults(strict = false): Promise<HTMLElement> {
  await renderHome("demo", strict);
  const button = showExample();
  button.focus();
  fireEvent.click(button);
  await replyDemo(RECORDED_TEXT);
  return button;
}

function backButton(): HTMLElement {
  return within(resultsSection()).getByRole("button", { name: BACK });
}

/** The upload bar: the root element inside `Opplasting og innstillinger`. */
function bar(): HTMLElement {
  return uploadSection().firstElementChild as HTMLElement;
}

function noBackButton(): void {
  expect(screen.queryByText(BACK)).toBeNull();
  expect(document.querySelector(".demo-results-header")).toBeNull();
}

/** `Vis eksempel` again from S1, with the recorded reply. */
async function showAgain(): Promise<void> {
  fireEvent.click(showExample());
  await replyDemo(RECORDED_TEXT);
}

function panel(key: string): HTMLElement {
  return document.getElementById(`result-panel-${key}`) as HTMLElement;
}

describe("the heading row and where Tilbake til start appears (BS1, BS2)", () => {
  test("demo S4: the row holds exactly the heading, then the secondary Tilbake til start button (BS1)", async () => {
    await showResults();
    const row = resultsSection().firstElementChild as HTMLElement;
    expect(row.tagName).toBe("DIV");
    expect(row.className).toBe("demo-results-header");
    const children = Array.from(row.children);
    expect(children.map((child) => child.tagName)).toEqual(["H2", "BUTTON"]);
    const [heading, button] = children as HTMLElement[];
    expect(heading.id).toBe("results-heading");
    expect(heading.className).toBe("demo-results-heading");
    expect(heading.textContent).toBe(RESULTS_HEADING);
    expect(button.getAttribute("type")).toBe("button");
    expect(button.className).toBe("button-secondary");
    expect(button.textContent).toBe(BACK);
    expect(screen.getByRole("button", { name: BACK })).toBe(button);
    expect((button as HTMLButtonElement).disabled).toBe(false);
    // No aria-disabled and no other aria-* attribute; only type and class.
    expect(Array.from(button.attributes).map((attribute) => attribute.name).sort()).toEqual(["class", "type"]);
  });

  test("not in S0 while the status request is pending (BS2)", async () => {
    // S0: the status request is still pending.
    render(createElement(Home));
    expect(resultsSection().textContent).toBe("Starter …");
    noBackButton();
  });

  test("not in demo S1, S3 or S5 (BS2)", async () => {
    await renderHome();
    noBackButton(); // S1
    fireEvent.click(showExample());
    noBackButton(); // S3
    await replyDemo(IN_PROGRESS, 409);
    noBackButton(); // S5, Temporary
    fireEvent.click(showExample());
    await replyDemo(INVALID_REQUEST, 400);
    expect(within(resultsSection()).getByRole("heading", { level: 2 })).not.toBeNull();
    noBackButton(); // S5, Reload-required
  });

  test("not in real mode (BS2)", async () => {
    await renderHome("real");
    noBackButton();
  });
});

describe("returning to the start screen (BS3–BS7)", () => {
  test("demo S1 again: the guidance, no results, the unlocked bar, Vis eksempel available (BS3)", async () => {
    await showResults();
    fireEvent.click(backButton());
    const section = resultsSection();
    expect(section.textContent).toBe(GUIDANCE);
    expect(section.querySelector("h2")).toBeNull();
    expect(section.querySelector('[role="note"]')).toBeNull();
    expect(section.querySelector('[role="tablist"]')).toBeNull();
    expect(section.querySelector('[role="tabpanel"]')).toBeNull();
    noBackButton();
    expect(bar().className).toBe("upload-bar");
    const language = screen.getByRole("combobox", { name: "Språk på resultatene" }) as HTMLSelectElement;
    const detail = screen.getByRole("combobox", { name: "Detaljnivå" }) as HTMLSelectElement;
    expect(language.disabled).toBe(true);
    expect(detail.disabled).toBe(true);
    expect(bar().querySelector("dl")).toBeNull();
    expect(bar().querySelector(".upload-bar__lock")).toBeNull();
    expect(bar().textContent).not.toContain("Låst");
    expect((within(uploadSection()).getByRole("button", { name: "Last opp" }) as HTMLButtonElement).disabled).toBe(true);
    expect(showExample().hasAttribute("aria-disabled")).toBe(false);
  });

  test("focus reaches the same Vis eksempel node while Tilbake til start is still connected (BS4)", async () => {
    await showResults();
    const show = showExample();
    const barRoot = bar();
    const tilbake = backButton();
    tilbake.focus();
    expect(document.activeElement).toBe(tilbake);
    const recorded: boolean[] = [];
    show.addEventListener("focus", () => recorded.push(tilbake.isConnected));
    fireEvent.click(tilbake);
    // Focus moved in the click handler, before the re-render removed the button.
    expect(recorded).toEqual([true]);
    expect(tilbake.isConnected).toBe(false);
    expect(document.activeElement).toBe(show);
    expect(showExample()).toBe(show);
    expect(bar()).toBe(barRoot);
  });

  test("no request and no pending timer (BS5)", async () => {
    await showResults();
    await advance(0);
    const fetchCalls = currentFake().fetchMock.mock.calls.length;
    const requests = demoRequests().length;
    fireEvent.click(backButton());
    await advance(0);
    expect(currentFake().fetchMock.mock.calls.length).toBe(fetchCalls);
    expect(demoRequests()).toHaveLength(requests);
    expect(vi.getTimerCount()).toBe(0);
  });

  test("the status region is cleared and nothing is announced (BS6)", async () => {
    await showResults();
    await advance(0); // flushes the "Resultatene er klare" announcement
    expect(region().textContent).toBe("Resultatene er klare");
    const watcher = watchRegion();
    try {
      fireEvent.click(backButton());
      expect(region().textContent).toBe("");
      await advance(0);
      expect(region().textContent).toBe("");
      expect(watcher.texts.filter((text) => text !== "")).toEqual([]);
    } finally {
      watcher.stop();
    }
  });

  test("no beforeunload listener, no confirm and no dialog in the whole flow (BS7)", async () => {
    const addListener = vi.spyOn(window, "addEventListener");
    // Records every assignment of the handler property, in any state, also one removed again (R321-01).
    const unloadSetter = vi.spyOn(window, "onbeforeunload", "set");
    const confirm = vi.spyOn(window, "confirm").mockReturnValue(true);
    // jsdom has no native showModal: define a mock for the test and remove it afterwards.
    const showModal = vi.fn();
    Object.defineProperty(HTMLDialogElement.prototype, "showModal", {
      value: showModal,
      configurable: true,
      writable: true,
    });
    try {
      await showResults();
      // Also the handler property, which the addEventListener spy does not see; checked in S4,
      // because a handler removed on leaving S4 would be gone at the end (G3-320-05).
      expect(window.onbeforeunload).toBeNull();
      fireEvent.click(backButton());
      await advance(0);
      expect(resultsSection().textContent).toBe(GUIDANCE);
      expect(window.onbeforeunload).toBeNull();
      expect(addListener.mock.calls.some(([type]) => type === "beforeunload")).toBe(false);
      expect(unloadSetter).not.toHaveBeenCalled();
      expect(confirm).not.toHaveBeenCalled();
      expect(showModal).not.toHaveBeenCalled();
      expect(document.querySelector("dialog")).toBeNull();
    } finally {
      delete (HTMLDialogElement.prototype as unknown as Record<string, unknown>).showModal;
    }
    expect("showModal" in HTMLDialogElement.prototype).toBe(false);
  });
});

describe("the reset of tabs, flashcards and quiz answers (BS8–BS11)", () => {
  test("the recorded envelope meets the data guards the derived expectations need (ST24)", () => {
    expectRecordedGuards(RECORDED.results);
    expect(CARDS).toBeGreaterThanOrEqual(3); // BS9 and BS11 navigate to the third card
    expect(QUIZ).toBeGreaterThanOrEqual(5); // BS10 reveals items 2 and 5
  });

  test("Sammendrag is selected again (BS8)", async () => {
    await showResults();
    fireEvent.click(screen.getByRole("tab", { name: `Quiz (${QUIZ})` }));
    expect(panel("quiz").hidden).toBe(false);
    fireEvent.click(backButton());
    await showAgain();
    const tabs = within(resultsSection()).getAllByRole("tab");
    expect(tabs.map((tab) => [tab.getAttribute("aria-selected"), tab.getAttribute("tabindex")])).toEqual([
      ["true", "0"],
      ["false", "-1"],
      ["false", "-1"],
      ["false", "-1"],
    ]);
    expect(["summary", "key-concepts", "flashcards", "quiz"].map((key) => panel(key).hidden)).toEqual([
      false,
      true,
      true,
      true,
    ]);
  });

  test("the deck is on card 1 with the answer hidden (BS9)", async () => {
    await showResults();
    fireEvent.click(screen.getByRole("tab", { name: `Flashkort (${CARDS})` }));
    const deck = panel("flashcards");
    fireEvent.click(within(deck).getByRole("button", { name: "Neste" }));
    fireEvent.click(within(deck).getByRole("button", { name: "Neste" }));
    fireEvent.click(within(deck).getByRole("button", { name: "Vis svar" }));
    expect(deck.querySelector(".flashcard__counter")?.textContent).toBe(`Kort 3 av ${CARDS}`);
    fireEvent.click(backButton());
    await showAgain();
    fireEvent.click(screen.getByRole("tab", { name: `Flashkort (${CARDS})` }));
    const again = panel("flashcards");
    expect(again.querySelector(".flashcard__counter")?.textContent).toBe(`Kort 1 av ${CARDS}`);
    const toggle = again.querySelector(".flashcard__toggle") as HTMLElement;
    expect(toggle.textContent).toBe("Vis svar");
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
    expect((again.querySelector(".flashcard__answer") as HTMLElement).hidden).toBe(true);
    expect(within(again).getByRole("button", { name: "Forrige" }).getAttribute("aria-disabled")).toBe("true");
  });

  test("every quiz answer is hidden (BS10)", async () => {
    await showResults();
    fireEvent.click(screen.getByRole("tab", { name: `Quiz (${QUIZ})` }));
    const toggles = Array.from(panel("quiz").querySelectorAll<HTMLElement>(".quiz-item__toggle"));
    expect(toggles).toHaveLength(QUIZ);
    fireEvent.click(toggles[1]);
    fireEvent.click(toggles[4]);
    expect(toggles[1].getAttribute("aria-expanded")).toBe("true");
    expect(toggles[4].getAttribute("aria-expanded")).toBe("true");
    fireEvent.click(backButton());
    await showAgain();
    fireEvent.click(screen.getByRole("tab", { name: `Quiz (${QUIZ})` }));
    const again = Array.from(panel("quiz").querySelectorAll<HTMLElement>(".quiz-item__toggle"));
    expect(again).toHaveLength(QUIZ);
    for (const toggle of again) {
      expect(toggle.textContent).toBe("Vis svar");
      expect(toggle.getAttribute("aria-expanded")).toBe("false");
    }
    for (const answer of Array.from(panel("quiz").querySelectorAll<HTMLElement>(".quiz-item__answer"))) {
      expect(answer.hidden).toBe(true);
    }
  });

  test("the results components were unmounted and mounted again (BS11)", async () => {
    await showResults();
    fireEvent.click(screen.getByRole("tab", { name: `Flashkort (${CARDS})` }));
    fireEvent.click(within(panel("flashcards")).getByRole("button", { name: "Neste" }));
    fireEvent.click(within(panel("flashcards")).getByRole("button", { name: "Neste" }));
    fireEvent.click(within(panel("flashcards")).getByRole("button", { name: "Vis svar" }));
    const tablist = screen.getByRole("tablist");
    const deck = panel("flashcards").querySelector(".flashcard-deck") as HTMLElement;
    const list = panel("quiz").querySelector("ol.quiz-list") as HTMLElement;
    expect(deck).not.toBeNull();
    expect(list).not.toBeNull();
    fireEvent.click(backButton());
    await showAgain();
    for (const node of [tablist, deck, list]) expect(node.isConnected).toBe(false);
    expect(screen.getByRole("tablist")).not.toBe(tablist);
    expect(panel("flashcards").querySelector(".flashcard-deck")).not.toBe(deck);
    expect(panel("quiz").querySelector("ol.quiz-list")).not.toBe(list);
  });
});

describe("robustness and the reset guard (BS12–BS14)", () => {
  test("two clicks in one act(): one S1, focus on Vis eksempel, no request (BS12)", async () => {
    await showResults();
    const requests = demoRequests().length;
    // The "Resultatene er klare" write is still pending: the reset must cancel it (D4).
    expect(region().textContent).toBe("");
    const button = backButton();
    // Focus starts on the button, so the assertion below proves that the reset moved it.
    button.focus();
    expect(document.activeElement).toBe(button);
    act(() => {
      button.click();
      button.click();
    });
    expect(resultsSection().textContent).toBe(GUIDANCE);
    expect(screen.queryAllByText(GUIDANCE)).toHaveLength(1);
    expect(document.activeElement).toBe(showExample());
    await advance(0);
    expect(demoRequests()).toHaveLength(requests);
    expect(region().textContent).toBe("");
  });

  /** A minimal consumer: the phase, and two buttons that call start() and reset(). */
  function Harness() {
    const { state, start, reset } = useDemoFlow();
    const detail = state.phase === "error" ? `${state.error.headline}#${state.errorId}` : "";
    return createElement(
      "div",
      null,
      createElement("p", { "data-testid": "phase" }, state.phase),
      createElement("p", { "data-testid": "detail" }, detail),
      createElement("button", { type: "button", onClick: start }, "start"),
      createElement("button", { type: "button", onClick: reset }, "reset"),
    );
  }

  function renderHarness() {
    render(
      createElement(
        "div",
        null,
        createElement(StatusRegion),
        createElement(DemoProvider, null, createElement(Harness)),
      ),
    );
  }

  const phase = () => screen.getByTestId("phase").textContent;

  test("reset() in S3 changes nothing: the loading text is still set and the reply still produces S4 (BS13a)", async () => {
    renderHarness();
    await act(async () => {});
    fireEvent.click(screen.getByRole("button", { name: "start" }));
    expect(phase()).toBe("loading");
    // Before the "Henter eksempel …" write has been flushed.
    fireEvent.click(screen.getByRole("button", { name: "reset" }));
    await advance(0);
    expect(region().textContent).toBe("Henter eksempel …");
    expect(phase()).toBe("loading");
    await replyDemo(RECORDED_TEXT);
    expect(phase()).toBe("success");
  });

  test("reset() in S5 changes nothing: the same error, the region unchanged (BS13b)", async () => {
    renderHarness();
    await act(async () => {});
    fireEvent.click(screen.getByRole("button", { name: "start" }));
    await replyDemo(IN_PROGRESS, 409);
    await advance(0);
    expect(phase()).toBe("error");
    const detail = screen.getByTestId("detail").textContent;
    // S5 leaves the region empty, so a marker makes "unchanged" observable.
    announce("marker");
    await advance(0);
    expect(region().textContent).toBe("marker");
    fireEvent.click(screen.getByRole("button", { name: "reset" }));
    await advance(0);
    expect(phase()).toBe("error");
    expect(screen.getByTestId("detail").textContent).toBe(detail);
    expect(region().textContent).toBe("marker");
  });

  test("the whole cycle under React Strict Mode (BS14)", async () => {
    await showResults(true);
    await advance(0);
    expect(demoRequests()).toHaveLength(1);
    backButton().focus();
    expect(document.activeElement).toBe(backButton());
    fireEvent.click(backButton());
    expect(document.activeElement).toBe(showExample());
    const watcher = watchRegion();
    try {
      fireEvent.click(showExample());
      await advance(0);
      await replyDemo(RECORDED_TEXT);
      await advance(0);
      expect(demoRequests()).toHaveLength(2);
      expect(watcher.texts.filter((text) => text === "Henter eksempel …")).toHaveLength(1);
      expect(watcher.texts.filter((text) => text === "Resultatene er klare")).toHaveLength(1);
    } finally {
      watcher.stop();
    }
    expect(document.querySelector(".demo-results-header")).not.toBeNull();
    expect(backButton()).not.toBeNull();
    // The second reset works exactly like the first (AC 6), and sends no third request.
    backButton().focus();
    expect(document.activeElement).toBe(backButton());
    fireEvent.click(backButton());
    expect(document.activeElement).toBe(showExample());
    expect(resultsSection().textContent).toBe(GUIDANCE);
    expect(bar().className).toBe("upload-bar");
    expect(showExample().hasAttribute("aria-disabled")).toBe(false);
    noBackButton();
    await advance(0);
    expect(region().textContent).toBe("");
    expect(demoRequests()).toHaveLength(2);
  });
});
