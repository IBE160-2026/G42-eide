"use client";

import { useCallback, useState } from "react";
import type { DetailLevel, OutputLanguage, StatusResponse } from "../lib/contracts";
import { registerStartupFocusTarget } from "../lib/focus-target";
import { useAppStatus } from "./AppStatusProvider";
import UploadIcon from "./UploadIcon";

/*
 * The real-mode upload bar (Story 2.4, D3, D4, D7), inside the `Opplasting og innstillinger`
 * section; real mode only.
 *
 * - `Last opp` is the focus target after a successful startup retry (G-2). Until Story 2.5
 *   gives it a file input it is aria-disabled and does nothing, so it does not look usable.
 * - The settings come from `/api/status` (values, order and defaults) and have visible labels.
 *   Their values are local state; nothing is stored or sent.
 * - `Generer` is never natively disabled: without a file it is aria-disabled, stays focusable,
 *   is described by the guidance, and its handler does nothing (UX-DR-18). The page passes
 *   neither `fileReady` nor `onGenerate` yet, so nothing can be started (Story 2.6).
 * - There is no form, so Enter in a field starts nothing (WCAG 3.2.2).
 */
const LANGUAGE_LABELS: Record<OutputLanguage, string> = {
  nb: "Norsk bokmål",
  en: "Engelsk",
};

const DETAIL_LABELS: Record<DetailLevel, string> = {
  brief: "Kort",
  standard: "Standard",
  detailed: "Detaljert",
};

const MAX_COURSE_CODE_CHARS = 100;

interface RealControlsProps {
  /** Whether a usable file is chosen; `Generer` is unavailable without one. */
  fileReady?: boolean;
  onGenerate?: () => void;
}

export default function RealControls(props: RealControlsProps) {
  const { phase, status } = useAppStatus();
  if (phase !== "ready" || status?.mode !== "real") return null;
  return <RealUploadBar status={status} {...props} />;
}

function RealUploadBar({
  status,
  fileReady = false,
  onGenerate,
}: RealControlsProps & { status: StatusResponse }) {
  const { output_language: languages, detail_level: levels } = status.options;
  const [language, setLanguage] = useState(languages.default);
  const [level, setLevel] = useState(levels.default);
  const [courseCode, setCourseCode] = useState("");
  const registerFocusTarget = useCallback(
    (element: HTMLButtonElement | null) =>
      element === null ? undefined : registerStartupFocusTarget(element),
    [],
  );

  return (
    <div className="upload-bar">
      <button type="button" className="button-primary" ref={registerFocusTarget} aria-disabled="true">
        <UploadIcon />
        Last opp
      </button>
      <div className="settings-field">
        <label htmlFor="real-output-language">Språk på resultatene</label>
        <select
          id="real-output-language"
          value={language}
          onChange={(event) => setLanguage(event.target.value as OutputLanguage)}
        >
          {languages.values.map((value) => (
            <option key={value} value={value}>
              {LANGUAGE_LABELS[value]}
            </option>
          ))}
        </select>
      </div>
      <div className="settings-field">
        <label htmlFor="real-detail-level">Detaljnivå</label>
        <select
          id="real-detail-level"
          value={level}
          onChange={(event) => setLevel(event.target.value as DetailLevel)}
        >
          {levels.values.map((value) => (
            <option key={value} value={value}>
              {DETAIL_LABELS[value]}
            </option>
          ))}
        </select>
      </div>
      <div className="settings-field">
        <label htmlFor="real-course-code">Emnekode (valgfritt)</label>
        <input
          id="real-course-code"
          type="text"
          placeholder="f.eks. LOG201"
          maxLength={MAX_COURSE_CODE_CHARS}
          autoComplete="off"
          value={courseCode}
          onChange={(event) => setCourseCode(event.target.value)}
        />
      </div>
      <button
        type="button"
        className="button-primary"
        aria-disabled={fileReady ? undefined : "true"}
        aria-describedby="real-guidance"
        onClick={() => {
          if (!fileReady) return;
          onGenerate?.();
        }}
      >
        Generer
      </button>
    </div>
  );
}
