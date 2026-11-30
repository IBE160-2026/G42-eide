"use client";

import { useAppStatus } from "./AppStatusProvider";
import InfoIcon from "./InfoIcon";

/*
 * The external-AI notice (Story 2.4, D1, D2; UX-DR-8, AD-7): shown in every real-mode state
 * once `/api/status` reports `mode: "real"`, never in S0, S0x or demo mode. Not dismissible
 * and not announced. The icon is decorative; the text carries the meaning.
 *
 * The link opens Anthropic's page on how long commercial and API data is kept, in a new tab,
 * so results are never lost (D-6). Its name is the visible text plus the hidden suffix, as for
 * page links; the arrow is decorative. Nothing is requested before the link is used.
 */
const PRIVACY_URL =
  "https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data";

export default function ExternalAiNotice() {
  const { phase, status } = useAppStatus();
  if (phase !== "ready" || status?.mode !== "real") return null;
  return (
    <div className="notice-info" role="note">
      <InfoIcon className="notice-info__icon" />
      <p>
        Teksten i dokumentet ditt sendes til Anthropic, en ekstern KI-tjeneste, for å lage studiemateriell. AI Study
        Buddy lagrer ikke dokumentet eller resultatene.{" "}
        <a className="notice-link" href={PRIVACY_URL} target="_blank" rel="noopener">
          Les mer om hvordan Anthropic behandler data
          <span aria-hidden="true"> ↗</span>
          <span className="sr-only">, åpnes i ny fane</span>
        </a>
        .
      </p>
    </div>
  );
}
