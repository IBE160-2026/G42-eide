import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";
import ResultTabs from "../components/ResultTabs";
import type { ValidatedResults } from "../lib/contracts";
import {
  RECORDED_TEXT,
  currentFake,
  main,
  renderHome,
  replyDemo,
  resultsSection,
  setupDemoTest,
  showExample,
} from "./demo-fixtures";

/*
 * Story 1.17, Stage B: the summary and its page links in the results (matrix rows SC1–SC2
 * for `ResultTabs`; X5 and PS1–PS8 on the page, <Home /> with the recorded demo reply).
 */

afterEach(() => {
  cleanup();
});

const RECORDED = JSON.parse(RECORDED_TEXT) as { results: ValidatedResults };
const SUMMARY_PAGES = RECORDED.results.summary.pages;

/** Data guards on the recorded envelope (Story 3.2 ST24): derived expectations need these. */
const TEXT_PAGES = [1, 2, 3, 5, 6];

function expectRecordedGuards(results: ValidatedResults): void {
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

function makeResults(): ValidatedResults {
  return {
    summary: { text: "Sammendragstekst.", pages: [1] },
    flashcards: [{ front: "Kort", back: "Svar", pages: [1] }],
    quiz: [{ question: "Spørsmål", answer: "Svar", pages: [1] }],
    key_concepts: [{ term: "Begrep", explanation: "Forklaring", pages: [1] }],
  };
}

function panel(key: string): HTMLElement {
  return document.getElementById(`result-panel-${key}`) as HTMLElement;
}

function shape(element: Element): string[] {
  return Array.from(element.children).map((child) => `${child.tagName}.${child.className}`);
}

/** The joined text of a link's child nodes before its first `<span>`. */
function leadingText(link: Element): string {
  let text = "";
  for (const node of Array.from(link.childNodes)) {
    if (node.nodeType === Node.ELEMENT_NODE && (node as Element).tagName === "SPAN") break;
    text += node.textContent ?? "";
  }
  return text;
}

/**
 * The sequential focus order, computed (jsdom has no Tab-key navigation): focusable elements
 * in DOM order, excluding natively disabled ones, `tabindex="-1"` and anything inside `[hidden]`.
 */
function focusOrder(root: HTMLElement): HTMLElement[] {
  return Array.from(
    root.querySelectorAll<HTMLElement>("button, select, input, textarea, a[href], [tabindex]"),
  ).filter(
    (element) =>
      !(element as HTMLButtonElement).disabled &&
      element.getAttribute("tabindex") !== "-1" &&
      element.closest("[hidden]") === null,
  );
}

function summaryLinks(): HTMLAnchorElement[] {
  return Array.from(panel("summary").querySelectorAll<HTMLAnchorElement>("a.page-link"));
}

// ---- ResultTabs (SC1–SC2) ----------------------------------------------------------------------

describe("ResultTabs with a summary and a source (D2, D3)", () => {
  function renderTabs() {
    return render(
      <section aria-label="Resultater">
        <h2 id="results-heading">Eksempelresultater (ikke generert nå)</h2>
        <ResultTabs results={makeResults()} labelledBy="results-heading" pdfSource="https://example.test/doc.pdf" />
      </section>,
    );
  }

  test("the Sammendrag panel holds its h3, the summary paragraph and the link row as siblings (SC1)", () => {
    renderTabs();
    const summary = panel("summary");
    expect(shape(summary)).toEqual(["H3.sr-only", "P.summary-text", "DIV.page-links"]);
    const row = summary.querySelector("div.page-links") as HTMLElement;
    expect(row.parentElement).toBe(summary);
    expect(summary.querySelector("p.summary-text div")).toBeNull();
    expect(row.querySelector("a")?.getAttribute("href")).toBe("https://example.test/doc.pdf#page=1");
  });

  test("Quiz holds the list; Nøkkelbegreper holds the key concepts and Flashkort the deck (SC2)", () => {
    renderTabs();
    expect(shape(panel("quiz"))).toEqual(["H3.sr-only", "OL.quiz-list"]);
    expect(shape(panel("flashcards"))).toEqual(["H3.sr-only", "DIV.flashcard-deck"]);
    expect(shape(panel("key-concepts"))).toEqual(["H3.sr-only", "UL.key-concepts"]);
  });
});

// ---- the page (X5, PS1–PS8) -------------------------------------------------------------------

/** Demo S4 on the page: S1, `Vis eksempel` focused and clicked, the recorded reply applied. */
async function showResults(): Promise<HTMLElement> {
  await renderHome();
  const button = showExample();
  button.focus();
  fireEvent.click(button);
  await replyDemo(RECORDED_TEXT);
  return button;
}

describe("demo S4 on the page: the summary and its page links", () => {
  setupDemoTest();

  test("the recorded envelope meets the data guards the derived expectations need (ST24)", () => {
    expectRecordedGuards(RECORDED.results);
  });

  test("the fixture's summary text is in p.summary-text in the Sammendrag panel (X5)", async () => {
    await showResults();
    const paragraph = panel("summary").querySelector("p.summary-text");
    expect(paragraph?.textContent).toBe(RECORDED.results.summary.text);
  });

  test("one page link per summary page, in page order (PS1)", async () => {
    await showResults();
    expect(panel("summary").textContent).toContain(RECORDED.results.summary.text);
    expect(summaryLinks().map((link) => leadingText(link))).toEqual(SUMMARY_PAGES.map((page) => `PDF-side ${page}`));
    for (const page of SUMMARY_PAGES) {
      expect(within(panel("summary")).getByRole("link", { name: `PDF-side ${page}, åpnes i ny fane` })).toBeTruthy();
    }
  });

  test("with the base URL empty, the links open the sample PDF on 127.0.0.1:8000 (PS2)", async () => {
    await showResults();
    expect(summaryLinks().map((link) => link.getAttribute("href"))).toEqual(
      SUMMARY_PAGES.map((page) => `http://127.0.0.1:8000/api/demo/sample.pdf#page=${page}`),
    );
    for (const link of summaryLinks()) {
      expect(link.getAttribute("target")).toBe("_blank");
      expect(link.getAttribute("rel")).toBe("noopener");
    }
  });

  test("links in the four panels; only the current flashcard; quiz questions only in the Quiz panel (PS3)", async () => {
    await showResults();
    const links = Array.from(resultsSection().querySelectorAll("a"));
    expect(panel("summary").querySelectorAll("a")).toHaveLength(SUMMARY_PAGES.length);
    const conceptPages = RECORDED.results.key_concepts.flatMap((concept) => concept.pages).length;
    const cardPages = RECORDED.results.flashcards[0].pages.length;
    const quizPages = RECORDED.results.quiz.flatMap((item) => item.pages).length;
    expect(panel("key-concepts").querySelectorAll("a")).toHaveLength(conceptPages);
    // Only card 1 is rendered: its hidden answer holds one link per page of card 1.
    expect(panel("flashcards").querySelectorAll("a")).toHaveLength(cardPages);
    // Story 1.20 (CC-20 item 4): every quiz item's links are inside its hidden answer.
    const quizLinks = Array.from(panel("quiz").querySelectorAll("a"));
    expect(quizLinks).toHaveLength(quizPages);
    for (const link of quizLinks) expect(link.closest(".quiz-item__answer")).not.toBeNull();
    expect(links).toHaveLength(SUMMARY_PAGES.length + conceptPages + cardPages + quizPages);
    expect(
      links.every(
        (link) =>
          link.closest("#result-panel-summary") !== null ||
          link.closest("#result-panel-key-concepts") !== null ||
          link.closest("#result-panel-flashcards") !== null ||
          link.closest("#result-panel-quiz") !== null,
      ),
    ).toBe(true);
    // SR30 (Story 3.2): presence and structure with the recorded envelope, for any fixture size;
    // text absence is checked with sentinel texts (ST27a), where it is meaningful.
    expect(panel("summary").textContent).toContain(RECORDED.results.summary.text);
    for (const concept of RECORDED.results.key_concepts) {
      expect(panel("key-concepts").textContent).toContain(concept.term);
    }
    const section = resultsSection();
    const cardTerms = Array.from(section.querySelectorAll(".flashcard__term"));
    expect(section.querySelectorAll(".flashcard")).toHaveLength(1);
    expect(cardTerms).toHaveLength(1);
    expect(cardTerms[0].textContent).toBe(RECORDED.results.flashcards[0].front);
    expect(cardTerms[0].closest("#result-panel-flashcards")).not.toBeNull();
    for (const item of RECORDED.results.quiz) {
      expect(panel("quiz").textContent).toContain(item.question);
    }
    for (const node of Array.from(section.querySelectorAll(".key-concept"))) {
      expect(node.closest("#result-panel-key-concepts")).not.toBeNull();
    }
    for (const node of Array.from(section.querySelectorAll(".quiz-item"))) {
      expect(node.closest("#result-panel-quiz")).not.toBeNull();
    }
  });

  test("focus order: Vis eksempel, Tilbake til start, the Sammendrag tab, the panel, then its links in page order (PS4)", async () => {
    const button = await showResults();
    expect(focusOrder(main())).toEqual([
      button,
      screen.getByRole("button", { name: "Tilbake til start" }),
      screen.getByRole("tab", { name: "Sammendrag" }),
      panel("summary"),
      ...summaryLinks(),
    ]);
    expect(main().querySelectorAll(".page-links__item[tabindex]")).toHaveLength(0);
  });

  test("with another tab selected, the summary links are hidden and out of the focus order (PS5)", async () => {
    await showResults();
    fireEvent.click(screen.getByRole("tab", { name: "Nøkkelbegreper" }));
    expect(panel("summary").hidden).toBe(true);
    const order = focusOrder(main());
    for (const link of summaryLinks()) {
      expect(link.closest("[hidden]")).toBe(panel("summary"));
      expect(order).not.toContain(link);
    }
  });

  test("the app never fetches the PDF; only /api/status and /api/demo are called (PS6)", async () => {
    await showResults();
    const urls = currentFake().fetchMock.mock.calls.map(([input]) => String(input));
    expect(urls.some((url) => url.includes("sample.pdf"))).toBe(false);
    expect(urls.every((url) => url.endsWith("/api/status") || url.endsWith("/api/demo"))).toBe(true);
  });

  test("real mode: no summary and no page links (PS7)", async () => {
    await renderHome("real");
    expect(document.querySelector("p.summary-text")).toBeNull();
    expect(document.querySelector("div.page-links")).toBeNull();
    expect(document.querySelector("a.page-link")).toBeNull();
  });

  test("with a set base URL, the links use it (PS8)", async () => {
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://localhost:9000");
    await showResults();
    expect(summaryLinks().map((link) => link.getAttribute("href"))).toEqual(
      SUMMARY_PAGES.map((page) => `http://localhost:9000/api/demo/sample.pdf#page=${page}`),
    );
  });
});

/**
 * A synthetic demo envelope (Story 3.2 DS7): sentinel texts, never AI output, independent of the
 * recorded fixture; 8 flashcards, 8 quiz items and 8 key concepts with duplicate citation pages
 * across items and multi-page items.
 */
function syntheticResults(): ValidatedResults {
  const flashcardPages = [[2, 5], [3], [6], [1], [2], [5], [3, 6], [1, 2]];
  const quizPages = [[6], [1], [6], [2, 5, 6], [3], [5], [1, 2], [3]];
  const conceptPages = [[1], [2], [3, 6], [5], [2], [6], [1, 3], [5]];
  return {
    summary: { text: "SENTINEL-SUMMARY", pages: [1, 2, 3, 5, 6] },
    flashcards: flashcardPages.map((pages, index) => ({
      front: `SENTINEL-FRONT-${index + 1}`,
      back: `SENTINEL-BACK-${index + 1}`,
      pages,
    })),
    quiz: quizPages.map((pages, index) => ({
      question: `SENTINEL-QUESTION-${index + 1}`,
      answer: `SENTINEL-ANSWER-${index + 1}`,
      pages,
    })),
    key_concepts: conceptPages.map((pages, index) => ({
      term: `SENTINEL-KC-${index + 1}`,
      explanation: `SENTINEL-EXPLANATION-${index + 1}`,
      pages,
    })),
  };
}

function syntheticEnvelope(results: ValidatedResults = syntheticResults()): string {
  return JSON.stringify({ mode: "demo", results, skipped_pages: [4] });
}

/** Demo S4 on the page with the synthetic envelope applied through the existing reply helper. */
async function showSynthetic(results: ValidatedResults = syntheticResults()): Promise<void> {
  await renderHome();
  fireEvent.click(showExample());
  await replyDemo(syntheticEnvelope(results));
}

// ---- synthetic envelopes (Story 3.2 ST27a) ------------------------------------------------------

const PANEL_KEYS = ["summary", "key-concepts", "flashcards", "quiz"];

describe("demo S4 on the page with a synthetic envelope: panel isolation", () => {
  setupDemoTest();

  test("sentinel terms, fronts and questions are each present in their own panel and absent from every other panel (ST27a)", async () => {
    const results = syntheticResults();
    await showSynthetic(results);
    const others = (own: string) => PANEL_KEYS.filter((key) => key !== own);
    for (const concept of results.key_concepts) {
      expect(panel("key-concepts").textContent).toContain(concept.term);
      for (const key of others("key-concepts")) expect(panel(key).textContent, key).not.toContain(concept.term);
    }
    expect(panel("flashcards").textContent).toContain(results.flashcards[0].front);
    for (const card of results.flashcards) {
      for (const key of others("flashcards")) expect(panel(key).textContent, key).not.toContain(card.front);
    }
    for (const item of results.quiz) {
      expect(panel("quiz").textContent).toContain(item.question);
      for (const key of others("quiz")) expect(panel(key).textContent, key).not.toContain(item.question);
    }
  });
});
