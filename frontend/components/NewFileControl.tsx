"use client";

import { useEffect, useRef } from "react";
import { flushSync } from "react-dom";
import { focusAfterStartupRecovery } from "../lib/focus-target";
import { useRealFlow } from "./RealProvider";

/*
 * `Ny fil` and the leave warning in real S4 (Story 2.10, D1–D5, D7; UX-DR-12, UX-DR-29, UX-DR-31).
 *
 * - The not-saved note (plain muted text, Q1) and `Ny fil` share one row. This component is
 *   rendered only in real S4, so the leave warning lives exactly as long as it is mounted and
 *   shown: one `beforeunload` listener, added by the effect and removed by its cleanup (leaving
 *   S4, unmounting, `<Activity>` hiding). Its text and whether it appears are the browser's.
 * - `Ny fil` opens a native modal dialog (`showModal()`, Q3), named by the question (Q2); focus
 *   goes to `Avbryt`. The page behind it is inert. Opening changes nothing.
 * - `Avbryt` and `Esc` (the `cancel` event closes the dialog) keep everything; focus returns to
 *   `Ny fil`.
 * - `Fortsett`, in this order: remove the leave warning; close the dialog; `reset()` through the
 *   provider, rendered at once (its `update()` revokes the PDF's object URL); focus `Last opp`,
 *   the registered focus target, now available again. Nothing is sent.
 */
const NOTE = "Resultatene lagres ikke. De forsvinner hvis du lukker eller laster inn siden på nytt.";
const QUESTION = "Resultatene blir ikke lagret og vil forsvinne. Vil du fortsette?";
const QUESTION_ID = "new-file-question";

/** Asks the browser for its leave/reload warning. */
function warn(event: BeforeUnloadEvent): void {
  event.preventDefault();
  // Older browsers need a value; its text is never shown.
  event.returnValue = "";
}

export default function NewFileControl() {
  const { reset } = useRealFlow();
  const dialog = useRef<HTMLDialogElement>(null);
  const opener = useRef<HTMLButtonElement>(null);
  const cancelButton = useRef<HTMLButtonElement>(null);
  const confirming = useRef(false);

  useEffect(() => {
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, []);

  function open() {
    const element = dialog.current;
    if (element === null || element.open) return;
    element.showModal();
    cancelButton.current?.focus();
  }

  function closed() {
    if (!confirming.current) opener.current?.focus();
  }

  function confirm() {
    if (confirming.current) return;
    confirming.current = true;
    window.removeEventListener("beforeunload", warn);
    dialog.current?.close();
    flushSync(() => {
      reset();
    });
    focusAfterStartupRecovery();
  }

  return (
    <div className="real-results-row">
      <p className="not-saved-note">{NOTE}</p>
      <button ref={opener} type="button" className="button-secondary" onClick={open}>
        Ny fil
      </button>
      <dialog ref={dialog} className="dialog" aria-labelledby={QUESTION_ID} onClose={closed}>
        <p id={QUESTION_ID} className="dialog__question">
          {QUESTION}
        </p>
        <div className="dialog__actions">
          <button ref={cancelButton} type="button" className="button-secondary" onClick={() => dialog.current?.close()}>
            Avbryt
          </button>
          <button type="button" className="button-primary" onClick={confirm}>
            Fortsett
          </button>
        </div>
      </dialog>
    </div>
  );
}
