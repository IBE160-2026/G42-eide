"use client";

import { formatUploadLimitMb } from "../lib/format";
import { useAppStatus } from "./AppStatusProvider";
import { useRealFlow } from "./RealProvider";

/*
 * The real-mode results area (Story 2.4, D5; Story 2.5, D9), inside the `Resultater` section;
 * real mode only. S1 (no file): the guidance, with the upload limit from `/api/status`. Its id
 * is the description of `Generer` (`RealControls`). Not announced. S2 (a file): nothing.
 */
export default function RealOutcome() {
  const { phase, status } = useAppStatus();
  const { file } = useRealFlow();
  if (phase !== "ready" || status?.mode !== "real" || file !== null) return null;
  const limit = formatUploadLimitMb(status.limits.max_upload_bytes);
  return (
    <p id="real-guidance" className="real-guidance">
      {`Last opp en PDF- eller TXT-fil (maks ${limit} MB) for å få sammendrag, nøkkelbegreper, flashkort og quizspørsmål. PDF-filer får også sidehenvisninger.`}
    </p>
  );
}
