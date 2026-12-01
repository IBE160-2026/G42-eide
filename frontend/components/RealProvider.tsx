"use client";

import { createContext, useContext, useMemo, useState } from "react";
import type { ReactNode } from "react";

/*
 * The real-mode flow state (Story 2.5, D2): the chosen file, valid or not, or none (S1).
 * Only the browser's reference to the file is kept, in memory, until another file replaces it
 * or the page is closed. It is never read, stored or sent here.
 */
export interface RealFlow {
  file: File | null;
  chooseFile: (file: File) => void;
}

const RealContext = createContext<RealFlow | null>(null);

export function RealProvider({ children }: { children: ReactNode }) {
  const [file, setFile] = useState<File | null>(null);
  const value = useMemo<RealFlow>(() => ({ file, chooseFile: setFile }), [file]);
  return <RealContext.Provider value={value}>{children}</RealContext.Provider>;
}

export function useRealFlow(): RealFlow {
  const value = useContext(RealContext);
  if (value === null) {
    throw new Error("useRealFlow must be used inside <RealProvider>.");
  }
  return value;
}
