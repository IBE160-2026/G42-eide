"use client";

import { createContext, useCallback, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import type { GenerationResponse } from "../lib/contracts";
import { fileProblemText } from "../lib/file-check";
import { GENERATE_LOADING_TEXT, requestGenerate } from "../lib/generate";
import type { SubmittedSettings } from "../lib/generate";
import { useAppStatus } from "./AppStatusProvider";
import { announce } from "./StatusRegion";

/*
 * The real-mode flow state (Story 2.5, D2; Story 2.6, D1, D6, D11): the chosen file and the
 * generation: S1/S2 `ready` → S3 `loading` → S4 `success` or S5 `error`.
 *
 * - `start()` is the only place a request begins, and only `Generer`'s click handler calls it.
 *   It decides on refs, so several activations before a re-render send one request. There is
 *   no retry, no timer and no way out of `success` or `error` yet (Stories 2.8–2.10).
 * - `chooseFile()` also decides on refs and refuses while the bar is locked; the caller
 *   announces only an accepted file.
 * - The file is the browser's reference, in memory. It is never read here and goes only into
 *   the one request. The settings are a snapshot taken at the press.
 * - An outcome is applied only while mounted and only for the current request. The effect
 *   cleanup aborts and makes the request stale; if it was loading, the state becomes `error`,
 *   so a later setup (React `<Activity>`) never waits for a request that is gone.
 */
const SUCCESS_TEXT = "Resultatene er klare";

export type RealState =
  | { phase: "ready" }
  | { phase: "loading"; settings: SubmittedSettings }
  | { phase: "success"; settings: SubmittedSettings; response: GenerationResponse }
  | { phase: "error"; message: string | null };

export interface RealFlow {
  file: File | null;
  state: RealState;
  /** Takes the file unless the bar is locked; whether it did. */
  chooseFile: (file: File) => boolean;
  /** Starts one generation if allowed; whether it did. Call it only from the click handler. */
  start: (settings: SubmittedSettings) => boolean;
}

const RealContext = createContext<RealFlow | null>(null);

export function RealProvider({ children }: { children: ReactNode }) {
  const { phase: startup, status } = useAppStatus();
  const [file, setFile] = useState<File | null>(null);
  const [state, setState] = useState<RealState>({ phase: "ready" });
  const fileRef = useRef<File | null>(null);
  const stateRef = useRef<RealState>(state);
  const mounted = useRef(false);
  const requestId = useRef(0);
  const controller = useRef<AbortController | null>(null);
  // The upload limit, only while startup is ready in real mode; `start()` reads the latest one.
  const limit = useRef<number | null>(null);
  const maxBytes = startup === "ready" && status?.mode === "real" ? status.limits.max_upload_bytes : null;

  useLayoutEffect(() => {
    limit.current = maxBytes;
  }, [maxBytes]);

  const update = useCallback((next: RealState) => {
    stateRef.current = next;
    setState(next);
  }, []);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      requestId.current += 1;
      controller.current?.abort();
      controller.current = null;
      if (stateRef.current.phase === "loading") {
        update({ phase: "error", message: null });
        announce("");
      }
    };
  }, [update]);

  const chooseFile = useCallback((next: File) => {
    const { phase } = stateRef.current;
    if (phase === "loading" || phase === "success") return false;
    fileRef.current = next;
    setFile(next);
    return true;
  }, []);

  const start = useCallback(
    (settings: SubmittedSettings) => {
      const chosen = fileRef.current;
      const max = limit.current;
      if (!mounted.current || max === null || stateRef.current.phase !== "ready") return false;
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
          update({ phase: "success", settings, response: outcome.response });
          announce(SUCCESS_TEXT);
        } else {
          update({ phase: "error", message: outcome.message });
          announce("");
        }
      });
      return true;
    },
    [update],
  );

  const value = useMemo<RealFlow>(() => ({ file, state, chooseFile, start }), [file, state, chooseFile, start]);
  return <RealContext.Provider value={value}>{children}</RealContext.Provider>;
}

export function useRealFlow(): RealFlow {
  const value = useContext(RealContext);
  if (value === null) {
    throw new Error("useRealFlow must be used inside <RealProvider>.");
  }
  return value;
}
