"use client";

import { useCallback, useRef, useState } from "react";
import type { ChangeEvent } from "react";
import type { DetailLevel, OutputLanguage, StatusResponse } from "../lib/contracts";
import { fileProblemText } from "../lib/file-check";
import { registerStartupFocusTarget } from "../lib/focus-target";
import { GENERATE_ERROR_ACTION_ID } from "../lib/generate";
import { canRetry, realErrorView } from "../lib/real-errors";
import { useAppStatus } from "./AppStatusProvider";
import FileChip, { FILE_PROBLEM_ID } from "./FileChip";
import LockIcon from "./LockIcon";
import { useRealFlow } from "./RealProvider";
import { announce } from "./StatusRegion";
import UploadIcon from "./UploadIcon";

/*
 * The real-mode upload bar (Story 2.4, D3, D4, D7; Story 2.5, D1, D2, D6–D8;
 * Story 2.6, D1, D3; Story 2.8, D4; Story 2.9, D4; Story 2.10, D6), inside the `Opplasting og
 * innstillinger` section; real mode only.
 *
 * - `Last opp` opens the browser's file picker through a hidden native input for one file. It
 *   is the focus target after a successful startup retry (G-2); choosing a file moves no focus.
 * - A chosen file, valid or not, replaces the previous one; a cancelled picker changes nothing.
 *   The input's value is cleared, so the same file can be chosen again. The file is checked by
 *   name and size only and is not read.
 * - Every accepted choice is announced: the problem, or `Fil valgt: <filnavn>` (D-3). While
 *   the bar is locked a choice is refused.
 * - The settings come from `/api/status` (values, order and defaults) and have visible labels.
 *   Their values are local state; they are sent only with the file.
 * - `Generer` is never natively disabled: without a valid file, and in S3–S5, it is aria-disabled, stays
 *   focusable, is described by the guidance or the problem, and `start()` does nothing
 *   (UX-DR-18). After a failure it is described by the action text, or by a file problem.
 *   It keeps its DOM node in every state, and focus after a start.
 * - S5 after a file rejection: the chip is the problem variant with the headline as hidden text;
 *   the settings keep their values, and a setting alone changes nothing (D-4).
 * - S5 after a Temporary error: `Generer` is available for one explicit press (a retry with the
 *   current file and settings). After a Hard-stop or Reload-required error it stays aria-disabled.
 * - Locked bar (S3, S4): `Låst`, the chip with a padlock, and the submitted settings as a
 *   `<dl>`; the file name stays in the chip (Q4). `Last opp` and the file input are disabled.
 * - After `Ny fil` → `Fortsett` (the provider's `session` grows) the settings return to the
 *   `/api/status` defaults in the same render, so no old value can reach the next request; the
 *   controls keep their DOM nodes (Story 2.10, D6).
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

export default function RealControls() {
  const { phase, status } = useAppStatus();
  if (phase !== "ready" || status?.mode !== "real") return null;
  return <RealUploadBar status={status} />;
}

function RealUploadBar({ status }: { status: StatusResponse }) {
  const { output_language: languages, detail_level: levels } = status.options;
  const { max_upload_bytes: maxBytes } = status.limits;
  const { file, state, chooseFile, start, session } = useRealFlow();
  const submitted = state.phase === "loading" || state.phase === "success" ? state.settings : null;
  const locked = submitted !== null;
  const fileInput = useRef<HTMLInputElement>(null);
  const [language, setLanguage] = useState(languages.default);
  const [level, setLevel] = useState(levels.default);
  const [courseCode, setCourseCode] = useState("");
  const [settingsSession, setSettingsSession] = useState(session);
  if (settingsSession !== session) {
    setSettingsSession(session);
    setLanguage(languages.default);
    setLevel(levels.default);
    setCourseCode("");
  }
  const registerFocusTarget = useCallback(
    (element: HTMLButtonElement | null) =>
      element === null ? undefined : registerStartupFocusTarget(element),
    [],
  );

  const problem = file === null ? null : fileProblemText(file, maxBytes);
  const rejection = state.phase === "error" ? realErrorView(state.failure, status.limits) : null;
  const hiddenProblem = rejection?.group === "file" ? rejection.headline : null;
  const startable = state.phase === "ready" || (state.phase === "error" && canRetry(state.failure));
  const available = file !== null && problem === null && startable;

  let generateDescription: string | undefined;
  if (problem !== null) generateDescription = FILE_PROBLEM_ID;
  else if (file === null) generateDescription = "real-guidance";
  else if (state.phase === "error") generateDescription = GENERATE_ERROR_ACTION_ID;

  function onFileChange(event: ChangeEvent<HTMLInputElement>) {
    const chosen = event.target.files?.[0];
    event.target.value = "";
    if (chosen === undefined || !chooseFile(chosen)) return;
    announce(fileProblemText(chosen, maxBytes) ?? `Fil valgt: ${chosen.name}`);
  }

  return (
    <div className={locked ? "upload-bar upload-bar-locked" : "upload-bar"}>
      {locked && (
        <p className="upload-bar__lock">
          <LockIcon className="upload-bar__lock-icon" />Låst
        </p>
      )}
      <button
        type="button"
        className="button-primary"
        ref={registerFocusTarget}
        disabled={locked}
        aria-describedby={problem === null ? undefined : FILE_PROBLEM_ID}
        onClick={() => fileInput.current?.click()}
      >
        <UploadIcon />
        Last opp
      </button>
      <input
        ref={fileInput}
        type="file"
        className="sr-only"
        tabIndex={-1}
        aria-hidden="true"
        disabled={locked}
        accept={[".pdf", ".txt", ...status.accepted_types].join(",")}
        onChange={onFileChange}
      />
      {file !== null && (
        <FileChip name={file.name} size={file.size} problem={problem} hiddenProblem={hiddenProblem} locked={locked} />
      )}
      {submitted !== null ? (
        <dl className="locked-settings">
          <div>
            <dt>Språk på resultatene</dt>
            <dd>{LANGUAGE_LABELS[submitted.language]}</dd>
          </div>
          <div>
            <dt>Detaljnivå</dt>
            <dd>{DETAIL_LABELS[submitted.level]}</dd>
          </div>
          {submitted.courseCode !== "" && (
            <div>
              <dt>Emnekode (valgfritt)</dt>
              <dd>
                <bdi>{submitted.courseCode}</bdi>
              </dd>
            </div>
          )}
        </dl>
      ) : (
        <>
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
        </>
      )}
      <button
        type="button"
        className="button-primary"
        aria-disabled={available ? undefined : "true"}
        aria-describedby={generateDescription}
        onClick={(event) => {
          if (start({ language, level, courseCode: courseCode.trim() })) event.currentTarget.focus();
        }}
      >
        Generer
      </button>
    </div>
  );
}
