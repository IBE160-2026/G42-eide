"use client";

import { createContext, useCallback, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import type { GenerationResponse } from "../lib/contracts";
import { fileProblemText } from "../lib/file-check";
import { GENERATE_LOADING_TEXT, requestGenerate } from "../lib/generate";
import type { SubmittedSettings } from "../lib/generate";
import { createPdfUrl } from "../lib/pdf-source";
import { canRetry, clearsOnNewFile } from "../lib/real-errors";
import type { RealFailure } from "../lib/real-errors";
import { useAppStatus } from "./AppStatusProvider";
import { announce } from "./StatusRegion";

/*
 * The real-mode flow state (Story 2.5, D2; Story 2.6, D1, D6, D11; Story 2.7, D1, D3–D5;
 * Story 2.8, D3, D5, D7; Story 2.9, D5, D6; Story 2.10, D5, D6): the chosen file and the
 * generation: S1/S2 `ready` → S3 `loading` → S4 `success` or S5 `error`.
 *
 * - `start()` is the only place a request begins, and only `Generer`'s click handler calls it.
 *   It decides on refs, so several activations before a re-render send one request. It starts
 *   from `ready`, or from an error that `canRetry` allows (Temporary only): that explicit press
 *   is the only retry, and it may be a new paid call. Nothing retries by itself; there is no
 *   timer.
 * - `reset()` (`Ny fil` → `Fortsett`, Story 2.10) is the only way out of `success`: through
 *   `update()`, so the URL is revoked once; it clears the file (state and ref) and increases
 *   `session`, at which the upload bar returns to the default settings. It sends nothing.
 * - `chooseFile()` also decides on refs and refuses while the bar is locked; the caller
 *   announces only an accepted file. After a file or Temporary failure (`clearsOnNewFile`)
 *   every accepted file, also the same one, leaves the error for `ready` (S2); it starts nothing.
 *   After a Hard-stop or Reload-required failure the file is taken but the error stays.
 * - Every failure gets a new `errorId`, so the results area can move focus once per error.
 * - The file is the browser's reference, in memory. It is never read here and goes only into
 *   the one request. The settings are a snapshot taken at the press.
 * - An outcome is applied only while mounted and only for the current request. The effect
 *   cleanup aborts and makes the request stale; if it was loading, the state becomes `error`,
 *   so a later setup (React `<Activity>`) never waits for a request that is gone.
 * - This provider alone owns the PDF's object URL. It is created when a success is applied, for
 *   the file captured at the press, and is part of the `success` state. `update()` is the only
 *   place it is revoked: whenever a state is left for one without the same URL, so every way
 *   out of S4 must go through it (Story 2.10: `Ny fil`; it must also clear the file and the
 *   settings). The cleanup cannot tell hiding from unmounting, so it revokes; a later setup
 *   makes a new URL. Nothing is revoked on `pagehide`, which would break back navigation.
 */
const SUCCESS_TEXT = "Resultatene er klare";

export type RealState =
  | { phase: "ready" }
  | { phase: "loading"; settings: SubmittedSettings }
  | {
      phase: "success";
      settings: SubmittedSettings;
      response: GenerationResponse;
      /** The submitted file. */
      file: File;
      /** The live object URL of a PDF; `null` without links. */
      pdfUrl: string | null;
    }
  | { phase: "error"; failure: RealFailure; errorId: number };

export interface RealFlow {
  file: File | null;
  state: RealState;
  /** Takes the file unless the bar is locked; whether it did. */
  chooseFile: (file: File) => boolean;
  /** Starts one generation if allowed; whether it did. Call it only from the click handler. */
  start: (settings: SubmittedSettings) => boolean;
  /** Leaves S4 for S1 (Story 2.10); whether it did. Only in `success`. */
  reset: () => boolean;
  /** Grows with every `reset()`; the upload bar returns to the default settings when it changes. */
  session: number;
}

const RealContext = createContext<RealFlow | null>(null);

export function RealProvider({ children }: { children: ReactNode }) {
  const { phase: startup, status } = useAppStatus();
  const [file, setFile] = useState<File | null>(null);
  const [state, setState] = useState<RealState>({ phase: "ready" });
  const [session, setSession] = useState(0);
  const fileRef = useRef<File | null>(null);
  const stateRef = useRef<RealState>(state);
  const mounted = useRef(false);
  const requestId = useRef(0);
  const controller = useRef<AbortController | null>(null);
  const errors = useRef(0);
  // The upload limit, only while startup is ready in real mode; `start()` reads the latest one.
  const limit = useRef<number | null>(null);
  const maxBytes = startup === "ready" && status?.mode === "real" ? status.limits.max_upload_bytes : null;

  useLayoutEffect(() => {
    limit.current = maxBytes;
  }, [maxBytes]);

  // Every state change goes through here; it revokes the URL of the state that is left.
  const update = useCallback((next: RealState) => {
    const before = stateRef.current;
    const kept = next.phase === "success" ? next.pdfUrl : null;
    if (before.phase === "success" && before.pdfUrl !== null && before.pdfUrl !== kept) {
      URL.revokeObjectURL(before.pdfUrl);
    }
    stateRef.current = next;
    setState(next);
  }, []);

  useEffect(() => {
    mounted.current = true;
    const restored = stateRef.current;
    if (restored.phase === "success" && restored.pdfUrl === null) {
      const pdfUrl = createPdfUrl(restored.file);
      if (pdfUrl !== null) update({ ...restored, pdfUrl });
    }
    return () => {
      mounted.current = false;
      requestId.current += 1;
      controller.current?.abort();
      controller.current = null;
      if (stateRef.current.phase === "loading") {
        errors.current += 1;
        update({ phase: "error", failure: { kind: "interrupted" }, errorId: errors.current });
        announce("");
      } else if (stateRef.current.phase === "success") {
        update({ ...stateRef.current, pdfUrl: null });
      }
    };
  }, [update]);

  const chooseFile = useCallback((next: File) => {
    const before = stateRef.current;
    if (before.phase === "loading" || before.phase === "success") return false;
    fileRef.current = next;
    setFile(next);
    if (before.phase === "error" && clearsOnNewFile(before.failure)) update({ phase: "ready" });
    return true;
  }, [update]);

  const start = useCallback(
    (settings: SubmittedSettings) => {
      const chosen = fileRef.current;
      const max = limit.current;
      const current = stateRef.current;
      const allowed = current.phase === "ready" || (current.phase === "error" && canRetry(current.failure));
      if (!mounted.current || max === null || !allowed) return false;
      if (chosen === null || fileProblemText(chosen, max) !== null) return false;
      const abort = new AbortController();
      controller.current = abort;
      requestId.current += 1;
      const id = requestId.current;
      // Before the request: from here on nothing else can start.
      update({ phase: "loading", settings });
      announce(GENERATE_LOADING_TEXT);
      void requestGenerate(chosen, settings, abort.signal).then((outcome) => {
        if (!mounted.current || id !== requestId.current) return;
        controller.current = null;
        if (outcome.kind === "success") {
          update({
            phase: "success",
            settings,
            response: outcome.response,
            file: chosen,
            pdfUrl: createPdfUrl(chosen),
          });
          announce(SUCCESS_TEXT);
        } else {
          errors.current += 1;
          update({ phase: "error", failure: outcome, errorId: errors.current });
          announce("");
        }
      });
      return true;
    },
    [update],
  );

  const reset = useCallback(() => {
    if (stateRef.current.phase !== "success") return false;
    update({ phase: "ready" });
    fileRef.current = null;
    setFile(null);
    setSession((current) => current + 1);
    return true;
  }, [update]);

  const value = useMemo<RealFlow>(
    () => ({ file, state, chooseFile, start, reset, session }),
    [file, state, chooseFile, start, reset, session],
  );
  return <RealContext.Provider value={value}>{children}</RealContext.Provider>;
}

export function useRealFlow(): RealFlow {
  const value = useContext(RealContext);
  if (value === null) {
    throw new Error("useRealFlow must be used inside <RealProvider>.");
  }
  return value;
}
