"use client";

import { useEffect, useRef } from "react";
import { useAppStatus } from "./AppStatusProvider";
import { useDemoFlow } from "./DemoProvider";
import ErrorIcon from "./ErrorIcon";
import ResultNotices from "./ResultNotices";
import ResultTabs from "./ResultTabs";
import { focusAfterStartupRecovery } from "../lib/focus-target";
import { demoPdfSource } from "../lib/pdf-source";

/*
 * The demo results area (Story 1.15, D6, D8, D9, D17), inside the `Resultater` section;
 * demo mode only.
 *
 * - S1: the guidance text (shown only in S1).
 * - S3: the loading indicator (decorative, static under reduced motion) and the loading
 *   text. The announcement goes through the page's status region (the provider).
 * - S4 (Story 1.16, D3; Story 1.21, D1): as direct children of the section, the heading row
 *   (`div.demo-results-header`: the demo results heading, `id="results-heading"`, which
 *   names the tab list, then the secondary `Tilbake til start` button), the notices
 *   (`ResultNotices`: the Verification Notice, then the skipped-pages notice when there are
 *   skipped pages) and the tabs with their four panels (`ResultTabs`). The Sammendrag panel
 *   shows the summary and its page links to the bundled sample PDF (`demoPdfSource()`,
 *   Story 1.17); the other panels' content is Stories 1.18–1.20.
 * - `Tilbake til start` (Story 1.21, D3, PD2): its click handler calls `reset()` and then
 *   moves focus to the registered `Vis eksempel` (`focusAfterStartupRecovery()`) at once,
 *   before React re-renders, while the button is still in the document. `Vis eksempel` keeps
 *   its DOM node from S4 to S1, so focus never falls to <body> when the button disappears.
 *   S1 renders no results, so `ResultTabs` unmounts and the next results session starts
 *   fresh. No dialog and no leave warning.
 * - S5: the error state; the backend message is plain text. Focus moves to the headline
 *   on every error outcome, keyed by `errorId`, so a repeated identical error moves focus
 *   again; errors are never announced and never use role="alert".
 */

const GUIDANCE =
  "Prøv appen med en ferdig eksempelforelesning om lagerstyring og logistikk. Trykk «Vis eksempel» for å se resultatene.";
const LOADING = "Henter eksempel …";
const RESULTS_HEADING = "Eksempelresultater (ikke generert nå)";
const RESULTS_HEADING_ID = "results-heading";

export default function DemoOutcome() {
  const { phase, status } = useAppStatus();
  const { state, reset } = useDemoFlow();
  const headlineRef = useRef<HTMLHeadingElement>(null);
  const errorId = state.phase === "error" ? state.errorId : null;

  useEffect(() => {
    if (errorId !== null) headlineRef.current?.focus();
  }, [errorId]);

  if (phase !== "ready" || status?.mode !== "demo") return null;

  switch (state.phase) {
    case "idle":
      return <p className="demo-guidance">{GUIDANCE}</p>;
    case "loading":
      return (
        <div className="demo-loading">
          <svg
            className="loading-indicator"
            viewBox="0 0 28 28"
            width="28"
            height="28"
            aria-hidden="true"
            focusable="false"
          >
            <circle
              className="loading-indicator__track"
              cx="14"
              cy="14"
              r="11"
              fill="none"
              stroke="currentColor"
              strokeWidth="3"
            />
            <path
              className="loading-indicator__arc"
              d="M14 3a11 11 0 0 1 11 11"
              fill="none"
              stroke="currentColor"
              strokeWidth="3"
              strokeLinecap="round"
            />
          </svg>
          <p>{LOADING}</p>
        </div>
      );
    case "success":
      return (
        <>
          <div className="demo-results-header">
            <h2 id={RESULTS_HEADING_ID} className="demo-results-heading">
              {RESULTS_HEADING}
            </h2>
            <button
              type="button"
              className="button-secondary"
              onClick={() => {
                reset();
                focusAfterStartupRecovery();
              }}
            >
              Tilbake til start
            </button>
          </div>
          <ResultNotices skippedPages={state.response.skipped_pages} />
          <ResultTabs
            results={state.response.results}
            labelledBy={RESULTS_HEADING_ID}
            pdfSource={demoPdfSource()}
          />
        </>
      );
    case "error":
      return (
        <div className="error-state">
          <ErrorIcon className="error-state__icon" />
          <div className="error-state__content">
            <h2 ref={headlineRef} tabIndex={-1} className="error-state__headline">
              {state.error.headline}
            </h2>
            <p className="error-state__action">{state.error.action}</p>
            {state.error.detail !== null && <p className="error-state__detail">{state.error.detail}</p>}
          </div>
        </div>
      );
  }
}
