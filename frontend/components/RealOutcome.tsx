"use client";

import { useEffect, useRef } from "react";
import { formatUploadLimitMb } from "../lib/format";
import { GENERATE_ERROR_ACTION_ID, GENERATE_LOADING_TEXT } from "../lib/generate";
import { useAppStatus } from "./AppStatusProvider";
import ErrorIcon from "./ErrorIcon";
import LoadingIndicator from "./LoadingIndicator";
import { useRealFlow } from "./RealProvider";
import ResultNotices from "./ResultNotices";
import ResultTabs from "./ResultTabs";

/*
 * The real-mode results area (Story 2.4, D5; Story 2.5, D9; Story 2.6, D5, D7, D12), inside the
 * `Resultater` section; real mode only.
 *
 * - S1: the guidance, with the upload limit from `/api/status`; its id is `Generer`'s
 *   description. S2: nothing.
 * - S3: the loading indicator and text. The provider announces; focus stays on `Generer`.
 * - S4: the heading, the notices and the tabs. The page links open the student's own
 *   PDF (`pdfUrl`, Story 2.7); without a URL there are none, and never the demo PDF. English results get
 *   `lang` on the generated text only.
 * - S5: INTERIM until Stories 2.8 and 2.9: one fallback text for every failure, and the
 *   backend's message when there is one (plain text). Focus moves to the headline; a failure is
 *   never announced.
 */
const RESULTS_HEADING_ID = "results-heading";

export default function RealOutcome() {
  const { phase, status } = useAppStatus();
  const { file, state } = useRealFlow();
  const headlineRef = useRef<HTMLHeadingElement>(null);
  const failed = state.phase === "error";

  useEffect(() => {
    if (failed) headlineRef.current?.focus();
  }, [failed]);

  if (phase !== "ready" || status?.mode !== "real") return null;

  switch (state.phase) {
    case "ready": {
      if (file !== null) return null;
      const limit = formatUploadLimitMb(status.limits.max_upload_bytes);
      return (
        <p id="real-guidance" className="real-guidance">
          {`Last opp en PDF- eller TXT-fil (maks ${limit} MB) for å få sammendrag, nøkkelbegreper, flashkort og quizspørsmål. PDF-filer får også sidehenvisninger.`}
        </p>
      );
    }
    case "loading":
      return (
        <div className="demo-loading">
          <LoadingIndicator />
          <p>{GENERATE_LOADING_TEXT}</p>
        </div>
      );
    case "success":
      return (
        <>
          <h2 id={RESULTS_HEADING_ID} className="demo-results-heading">
            Resultater
          </h2>
          <ResultNotices skippedPages={state.response.skipped_pages} />
          <ResultTabs
            results={state.response.results}
            labelledBy={RESULTS_HEADING_ID}
            pdfSource={state.pdfUrl}
            textLang={state.settings.language === "en" ? "en" : undefined}
          />
        </>
      );
    case "error":
      return (
        <div className="error-state">
          <ErrorIcon className="error-state__icon" />
          <div className="error-state__content">
            <h2 ref={headlineRef} tabIndex={-1} className="error-state__headline">
              Noe gikk galt
            </h2>
            <p id={GENERATE_ERROR_ACTION_ID} className="error-state__action">
              Last inn siden på nytt, og prøv igjen.
            </p>
            {state.message !== null && <p className="error-state__detail">{state.message}</p>}
          </div>
        </div>
      );
  }
}
